// Jared (12 Dec 2026, via marketing): ask happy users for an App Store rating once the app has been opened about 10
// times. Pure policy + a small controller, unit-tested in Node; the same shape as Couch's (apps/couch/src/core/
// ratingPolicy.ts).
//
// Satchel only ever hands over to the OS's own review sheet (src/native/storeReview.ts): no pre-prompt of its own,
// no "do you like Satchel?". The OS may still decide not to show the sheet (Apple limits it to a few times a year);
// we can't know, so an ask is recorded before the sheet is requested.
//
// Ask only when ALL hold:
// - the app has been opened at least MIN_OPENS times. An open is a cold launch, or a return to the foreground after
//   at least OPEN_GAP_MS in the background (quick app switching doesn't count);
// - right after a good moment: a document or booking saved, an import finished (src/state/rating.ts goodMoment).
//   Never on launch, never mid-task;
// - not already asked for this app version (at most once per version), and at least MIN_DAYS_BETWEEN_ASKS since the
//   last ask on any version.
// Everything is best effort: a storage failure or a missing native module never throws, the worst case is no ask.

export const RATING_KEY = 'satchel.rating.v1';
export const RATING_VERSION = 1;
const DAY_MS = 24 * 60 * 60 * 1000;
export const MIN_OPENS = 10;
export const MIN_DAYS_BETWEEN_ASKS = 90;
/** Time in the background after which coming back counts as a new open. */
export const OPEN_GAP_MS = 30 * 60 * 1000;
/** Wait after a good moment before asking, so the screen has settled (the save's sheet closed, the list shown). */
export const MOMENT_DELAY_MS = 1200;
const MAX_ASKED_VERSIONS = 20;
const MAX_OPENS = 1_000_000;

export type RatingState = {
  version: typeof RATING_VERSION;
  opens: number;
  askedVersions: string[];
  lastAskedAt: number | null;
};

export type AskVerdict = 'ask' | 'few_opens' | 'asked_this_version' | 'asked_recently';

export function emptyRatingState(): RatingState {
  return { version: RATING_VERSION, opens: 0, askedVersions: [], lastAskedAt: null };
}

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** The stored JSON; anything malformed is a fresh state (never throws). */
export function parseRatingState(raw: string | null): RatingState {
  if (!raw) return emptyRatingState();
  try {
    const v = JSON.parse(raw) as Record<string, unknown> | null;
    if (!v || typeof v !== 'object' || v.version !== RATING_VERSION) return emptyRatingState();
    const asked = Array.isArray(v.askedVersions) ? v.askedVersions.filter((x): x is string => typeof x === 'string') : [];
    return {
      version: RATING_VERSION,
      opens: isNum(v.opens) && v.opens >= 0 ? Math.min(MAX_OPENS, Math.floor(v.opens)) : 0,
      askedVersions: asked.slice(-MAX_ASKED_VERSIONS),
      lastAskedAt: isNum(v.lastAskedAt) ? v.lastAskedAt : null,
    };
  } catch {
    return emptyRatingState();
  }
}

export function serializeRatingState(s: RatingState): string {
  return JSON.stringify(s);
}

export function recordOpen(s: RatingState): RatingState {
  return { ...s, opens: Math.min(MAX_OPENS, s.opens + 1) };
}

export function markAsked(s: RatingState, appVersion: string, now: number): RatingState {
  const asked = s.askedVersions.includes(appVersion) ? s.askedVersions : [...s.askedVersions, appVersion];
  return { ...s, askedVersions: asked.slice(-MAX_ASKED_VERSIONS), lastAskedAt: now };
}

/** The decision, with the first rule that fails (for tests). */
export function ratingVerdict(s: RatingState, ctx: { now: number; appVersion: string }): AskVerdict {
  if (s.askedVersions.includes(ctx.appVersion)) return 'asked_this_version';
  if (s.lastAskedAt !== null && ctx.now - s.lastAskedAt < MIN_DAYS_BETWEEN_ASKS * DAY_MS) return 'asked_recently';
  if (s.opens < MIN_OPENS) return 'few_opens';
  return 'ask';
}

export type KvStore = { getItem: (k: string) => Promise<string | null>; setItem: (k: string, v: string) => Promise<void> };

export type RatingDeps = {
  kv: KvStore;
  now: () => number;
  appVersion: string;
  /** Shows the OS review sheet. True if it was requested, false when unavailable. Must not throw (a throw counts as asked). */
  requestReview: () => Promise<boolean>;
  /** True while the app is in the foreground (no ask from the background). */
  isActive: () => boolean;
};

/** Stateful glue used by src/state/rating.ts. */
export class RatingController {
  private state: RatingState = emptyRatingState();
  private ready: Promise<void> | null = null;
  private asking = false;
  private backgroundAt: number | null = null;

  private readonly deps: RatingDeps;

  constructor(deps: RatingDeps) {
    this.deps = deps;
  }

  /** Loads the state and counts the launch as one open. Idempotent. */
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

  /** Back in the foreground: a long absence counts as a new open. Resolves true when it did. */
  async onForeground(): Promise<boolean> {
    await this.start();
    const away = this.backgroundAt;
    this.backgroundAt = null;
    if (away === null || this.deps.now() - away < OPEN_GAP_MS) return false;
    this.state = recordOpen(this.state);
    await this.save();
    return true;
  }

  /** A good moment just happened: ask if every rule holds. Records the ask before the sheet. Never throws. */
  async goodMoment(): Promise<AskVerdict | 'unavailable' | 'inactive'> {
    // One ask at a time: a second good moment while the sheet is being requested is a no-op.
    if (this.asking) return 'asked_this_version';
    this.asking = true;
    try {
      await this.start();
      if (!this.deps.isActive()) return 'inactive';
      const now = this.deps.now();
      const verdict = ratingVerdict(this.state, { now, appVersion: this.deps.appVersion });
      if (verdict !== 'ask') return verdict;
      const before = this.state;
      // Persist the ask first, so a crash or kill while the sheet is up can never lead to a re-ask.
      this.state = markAsked(this.state, this.deps.appVersion, now);
      await this.save();
      let shown: boolean;
      try {
        shown = await this.deps.requestReview();
      } catch {
        shown = true; // unknown outcome: stay on the polite side
      }
      if (!shown) {
        // Nothing was shown (no store, simulator, Expo Go): don't use up this version's ask.
        this.state = { ...this.state, askedVersions: before.askedVersions, lastAskedAt: before.lastAskedAt };
        await this.save();
        return 'unavailable';
      }
      return 'ask';
    } catch {
      return 'unavailable';
    } finally {
      this.asking = false;
    }
  }

  private async save(): Promise<void> {
    try {
      await this.deps.kv.setItem(RATING_KEY, serializeRatingState(this.state));
    } catch {
      // best effort
    }
  }
}
