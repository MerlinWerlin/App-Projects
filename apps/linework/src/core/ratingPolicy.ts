/**
 * A polite App Store rating ask, after the app has been opened about 10 times (pattern from
 * apps/couch/src/core/ratingPolicy.ts). Pure TS policy + a small controller, unit-tested in Node.
 *
 * We only ever hand over to the OS's own review sheet (src/native/storeReview.ts). No pre-prompt of
 * our own: no dialog, no buttons, never "do you like Linework?". The OS may still decide not to show
 * the sheet (Apple rate-limits it); we cannot know, so an ask is recorded before the sheet is requested.
 *
 * Ask only when ALL hold:
 * - the app has been opened at least MIN_OPENS times on this device. An open is a cold launch, or a
 *   return to the foreground after OPEN_GAP_MS in the background (short hops, such as the camera
 *   permission trip to Settings, are not new opens);
 * - it is right after a good moment: a drawing was saved, and the user has left the trace screen
 *   (never mid-trace; the caller only calls maybeAsk() then);
 * - not already asked for this app version, and at least MIN_DAYS_BETWEEN_ASKS since the last ask on
 *   any version (frequent releases must not re-ask).
 */

/** Minimal async key-value store (AsyncStorage in the app, a Map in tests). */
export interface KvStore {
  getItem(key: string): Promise<string | null>;
  setItem(key: string, value: string): Promise<void>;
}

export class MemoryKv implements KvStore {
  readonly map = new Map<string, string>();
  async getItem(key: string): Promise<string | null> {
    return this.map.has(key) ? (this.map.get(key) as string) : null;
  }
  async setItem(key: string, value: string): Promise<void> {
    this.map.set(key, value);
  }
}

export const RATING_KEY = 'linework.rating.v1';
export const RATING_VERSION = 1;
const DAY_MS = 24 * 60 * 60 * 1000;
export const MIN_OPENS = 10;
export const MIN_DAYS_BETWEEN_ASKS = 90;
/** Background time after which a return to the foreground counts as a new open. */
export const OPEN_GAP_MS = 30 * 60 * 1000;
/** Kept so the stored list cannot grow without bound. */
const MAX_ASKED_VERSIONS = 20;

export interface RatingState {
  version: typeof RATING_VERSION;
  opens: number;
  askedVersions: string[];
  lastAskedAt: number | null;
}

export type AskVerdict = 'ask' | 'no_good_moment' | 'few_opens' | 'asked_this_version' | 'asked_recently';

export function emptyRatingState(): RatingState {
  return { version: RATING_VERSION, opens: 0, askedVersions: [], lastAskedAt: null };
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** Parses the stored JSON; anything malformed yields a fresh state (never throws). */
export function parseRatingState(raw: string | null): RatingState {
  if (!raw) return emptyRatingState();
  try {
    const v = JSON.parse(raw) as Record<string, unknown> | null;
    if (!v || typeof v !== 'object' || v['version'] !== RATING_VERSION) return emptyRatingState();
    const asked = Array.isArray(v['askedVersions']) ? v['askedVersions'].filter((x): x is string => typeof x === 'string') : [];
    return {
      version: RATING_VERSION,
      opens: isNum(v['opens']) && v['opens'] >= 0 ? Math.floor(v['opens']) : 0,
      askedVersions: asked.slice(-MAX_ASKED_VERSIONS),
      lastAskedAt: isNum(v['lastAskedAt']) ? v['lastAskedAt'] : null,
    };
  } catch {
    return emptyRatingState();
  }
}

export function serializeRatingState(s: RatingState): string {
  return JSON.stringify(s);
}

export function recordOpen(s: RatingState): RatingState {
  return { ...s, opens: s.opens + 1 };
}

export function markAsked(s: RatingState, appVersion: string, now: number): RatingState {
  const asked = s.askedVersions.includes(appVersion) ? s.askedVersions : [...s.askedVersions, appVersion];
  return { ...s, askedVersions: asked.slice(-MAX_ASKED_VERSIONS), lastAskedAt: now };
}

export interface AskContext {
  now: number;
  appVersion: string;
  /** A drawing was saved (or a trace finished) and the user is no longer tracing. */
  goodMoment: boolean;
}

/** The decision, with the first failing rule (for tests and diagnostics). */
export function ratingVerdict(s: RatingState, ctx: AskContext): AskVerdict {
  if (!ctx.goodMoment) return 'no_good_moment';
  if (s.askedVersions.includes(ctx.appVersion)) return 'asked_this_version';
  if (s.lastAskedAt !== null && ctx.now - s.lastAskedAt < MIN_DAYS_BETWEEN_ASKS * DAY_MS) return 'asked_recently';
  if (s.opens < MIN_OPENS) return 'few_opens';
  return 'ask';
}

export function shouldAskForRating(s: RatingState, ctx: AskContext): boolean {
  return ratingVerdict(s, ctx) === 'ask';
}

export interface RatingDeps {
  kv: KvStore;
  now: () => number;
  appVersion: string;
  /**
   * Shows the OS review sheet. Resolves true if the sheet was requested, false when unavailable
   * (no module, Expo Go, no store). Must not throw; a throw is treated as shown.
   */
  requestReview: () => Promise<boolean>;
}

/**
 * Stateful glue used by src/native/rating.ts. All persistence is best-effort: a failing KV never
 * throws out of here, and the worst case is that we do not ask.
 */
export class RatingController {
  private state: RatingState = emptyRatingState();
  private ready: Promise<void> | null = null;
  private asking = false;
  private backgroundAt: number | null = null;
  private goodMoment = false;
  private readonly deps: RatingDeps;

  constructor(deps: RatingDeps) {
    this.deps = deps;
  }

  /** Loads state and counts the launch as an open. Idempotent. */
  start(): Promise<void> {
    if (!this.ready) {
      this.ready = (async () => {
        let raw: string | null = null;
        try {
          raw = await this.deps.kv.getItem(RATING_KEY);
        } catch {
          raw = null;
        }
        this.state = recordOpen(parseRatingState(raw));
        await this.save();
      })();
    }
    return this.ready;
  }

  getState(): RatingState {
    return this.state;
  }

  onBackground(): void {
    this.backgroundAt = this.deps.now();
  }

  /** Back in the foreground. Resolves true when it counted as a new open. */
  async onForeground(): Promise<boolean> {
    await this.start();
    const away = this.backgroundAt;
    this.backgroundAt = null;
    if (away === null || this.deps.now() - away < OPEN_GAP_MS) return false;
    this.state = recordOpen(this.state);
    await this.save();
    return true;
  }

  /** A drawing was saved. The ask itself waits for maybeAsk(), once the user has left the trace. */
  onGoodMoment(): void {
    this.goodMoment = true;
  }

  hasGoodMoment(): boolean {
    return this.goodMoment;
  }

  /** Asks if every rule holds. Uses up the good moment. Records the ask before requesting the sheet. Never throws. */
  async maybeAsk(): Promise<AskVerdict | 'unavailable'> {
    await this.start();
    const goodMoment = this.goodMoment;
    this.goodMoment = false;
    if (this.asking) return 'asked_this_version';
    const now = this.deps.now();
    const verdict = ratingVerdict(this.state, { now, appVersion: this.deps.appVersion, goodMoment });
    if (verdict !== 'ask') return verdict;
    this.asking = true;
    try {
      const before = this.state;
      // Persist the ask first, so a crash or kill while the sheet is up can never lead to a re-ask.
      this.state = markAsked(this.state, this.deps.appVersion, now);
      await this.save();
      let shown: boolean;
      try {
        shown = await this.deps.requestReview();
      } catch {
        shown = true; // unknown outcome: stay on the polite side and treat it as asked
      }
      if (!shown) {
        // Unavailable (no store / Expo Go): nothing was shown, so do not use up this version's ask.
        this.state = { ...this.state, askedVersions: before.askedVersions, lastAskedAt: before.lastAskedAt };
        await this.save();
        return 'unavailable';
      }
      return 'ask';
    } finally {
      this.asking = false;
    }
  }

  private async save(): Promise<void> {
    try {
      await this.deps.kv.setItem(RATING_KEY, serializeRatingState(this.state));
    } catch {
      // best-effort
    }
  }
}
