import type { KvStore } from './library';

/**
 * A polite App Store rating request, modelled on Couch's (apps/couch/src/core/ratingPolicy.ts).
 * Pure TS policy plus a small controller, unit-tested in Node.
 *
 * Cue only ever hands over to the OS's own review sheet (src/native/storeReview.ts): no pre-prompt,
 * no dialog and no buttons of its own. The OS may still decide not to show the sheet (Apple limits it).
 *
 * Ask only when ALL hold:
 * - the app has been opened at least MIN_OPENS times. An open is a cold launch, or a return to the
 *   foreground after at least OPEN_GAP_MS in the background (a quick app switch is not a new open);
 * - not already asked for this app version (at most once per version);
 * - at least MIN_DAYS_BETWEEN_ASKS since the last ask on any version.
 * Callers ask only right after a good moment (a finished read, leaving Record after saving a take),
 * never while reading or recording.
 */

export const RATING_KEY = 'cue.rating.v1';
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

export type AskVerdict = 'ask' | 'few_opens' | 'asked_this_version' | 'asked_recently';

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

/** The decision, with the first failing rule (for tests and diagnostics). */
export function ratingVerdict(s: RatingState, ctx: { now: number; appVersion: string }): AskVerdict {
  if (s.askedVersions.includes(ctx.appVersion)) return 'asked_this_version';
  if (s.lastAskedAt !== null && ctx.now - s.lastAskedAt < MIN_DAYS_BETWEEN_ASKS * DAY_MS) return 'asked_recently';
  if (s.opens < MIN_OPENS) return 'few_opens';
  return 'ask';
}

export interface RatingDeps {
  kv: KvStore;
  now: () => number;
  appVersion: string;
  /** Shows the OS review sheet. Resolves true if requested, false when unavailable. Must not throw. */
  requestReview: () => Promise<boolean>;
}

/** Stateful glue for src/state/rating.ts. Persistence is best-effort; nothing here throws. */
export class RatingController {
  private state: RatingState = emptyRatingState();
  private ready: Promise<void> | null = null;
  private asking = false;
  private backgroundAt: number | null = null;

  constructor(private readonly deps: RatingDeps) {}

  /** Loads state and counts this launch as an open. Idempotent. */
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

  /** Back in the foreground: a long absence counts as a new open. Resolves true when counted. */
  async onForeground(): Promise<boolean> {
    await this.start();
    const away = this.backgroundAt;
    this.backgroundAt = null;
    if (away === null || this.deps.now() - away < OPEN_GAP_MS) return false;
    this.state = recordOpen(this.state);
    await this.save();
    return true;
  }

  /** Call right after a good moment. Records the ask before requesting the sheet. Never throws. */
  async maybeAsk(): Promise<AskVerdict | 'unavailable'> {
    try {
      await this.start();
      if (this.asking) return 'asked_this_version';
      const now = this.deps.now();
      const verdict = ratingVerdict(this.state, { now, appVersion: this.deps.appVersion });
      if (verdict !== 'ask') return verdict;
      this.asking = true;
      try {
        const before = this.state;
        // Persist the ask first, so a kill while the sheet is up can never lead to a re-ask.
        this.state = markAsked(this.state, this.deps.appVersion, now);
        await this.save();
        let shown: boolean;
        try {
          shown = await this.deps.requestReview();
        } catch {
          shown = true; // unknown outcome: stay on the polite side and treat it as asked
        }
        if (!shown) {
          // Unavailable (no store, Expo Go): nothing was shown, so keep this version's ask.
          this.state = { ...this.state, askedVersions: before.askedVersions, lastAskedAt: before.lastAskedAt };
          await this.save();
          return 'unavailable';
        }
        return 'ask';
      } finally {
        this.asking = false;
      }
    } catch {
      return 'unavailable';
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
