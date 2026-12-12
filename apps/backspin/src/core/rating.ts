// When Backspin may ask for an App Store rating (Jared, 12 Dec 2026: "should ask them if the app is opened 10
// times or something"). Pattern from Couch (apps/couch/src/core/ratingPolicy.ts). Pure TS, unit-tested in Node.
//
// We only ever hand over to the OS's own review sheet (src/native/storeReview.ts): no pre-prompt of our own, no
// dialog, no buttons. Apple may still decide not to show the sheet; we cannot know, so an ask is recorded first.
//
// Ask only when ALL hold:
// - the app has been opened at least MIN_OPENS times (a cold launch, or a return to the foreground after at
//   least OPEN_GAP_MS in the background);
// - a good moment just happened in this session: a solo round scored GOOD_SCORE or more (never Party);
// - the person is back on the Home tab (never while recording, during a round or in Party mode);
// - not already asked for this app version, and at least MIN_DAYS_BETWEEN_ASKS since the last ask.

export const RATING_KEY = 'backspin.rating.v1';
export const MIN_OPENS = 10;
export const GOOD_SCORE = 70;
export const MIN_DAYS_BETWEEN_ASKS = 90;
export const OPEN_GAP_MS = 30 * 60 * 1000;
const DAY_MS = 24 * 60 * 60 * 1000;
const MAX_ASKED_VERSIONS = 20;

export type RatingState = { opens: number; askedVersions: string[]; lastAskedAt: number | null };
export type RatingScreen = 'home' | 'other';
export type AskVerdict = 'ask' | 'wrong_screen' | 'no_good_moment' | 'few_opens' | 'asked_this_version' | 'asked_recently';

export const emptyRatingState = (): RatingState => ({ opens: 0, askedVersions: [], lastAskedAt: null });

const isNum = (v: unknown): v is number => typeof v === 'number' && Number.isFinite(v);

/** Parses the stored JSON; anything malformed gives a fresh state (never throws). */
export function parseRatingState(raw: string | null): RatingState {
  if (!raw) return emptyRatingState();
  try {
    const v = JSON.parse(raw) as Record<string, unknown> | null;
    if (!v || typeof v !== 'object') return emptyRatingState();
    const asked = Array.isArray(v.askedVersions) ? v.askedVersions.filter((x): x is string => typeof x === 'string') : [];
    return {
      opens: isNum(v.opens) && v.opens > 0 ? Math.floor(v.opens) : 0,
      askedVersions: asked.slice(-MAX_ASKED_VERSIONS),
      lastAskedAt: isNum(v.lastAskedAt) ? v.lastAskedAt : null,
    };
  } catch {
    return emptyRatingState();
  }
}

export const countOpen = (s: RatingState): RatingState => ({ ...s, opens: s.opens + 1 });

export function markAsked(s: RatingState, appVersion: string, now: number): RatingState {
  const asked = s.askedVersions.includes(appVersion) ? s.askedVersions : [...s.askedVersions, appVersion];
  return { ...s, askedVersions: asked.slice(-MAX_ASKED_VERSIONS), lastAskedAt: now };
}

/** A solo round's score is a good moment to ask after. Party rounds never are. */
export const isGoodMoment = (score: number, party: boolean) => !party && score >= GOOD_SCORE;

export type AskContext = { now: number; appVersion: string; screen: RatingScreen; goodMoment: boolean };

/** The decision, with the first failing rule (for tests). */
export function ratingVerdict(s: RatingState, ctx: AskContext): AskVerdict {
  if (ctx.screen !== 'home') return 'wrong_screen';
  if (!ctx.goodMoment) return 'no_good_moment';
  if (s.opens < MIN_OPENS) return 'few_opens';
  if (s.askedVersions.includes(ctx.appVersion)) return 'asked_this_version';
  if (s.lastAskedAt !== null && ctx.now - s.lastAskedAt < MIN_DAYS_BETWEEN_ASKS * DAY_MS) return 'asked_recently';
  return 'ask';
}

export type Kv = { get(k: string): Promise<string | null>; set(k: string, v: string): Promise<void> };

export type RatingDeps = {
  kv: Kv;
  now: () => number;
  appVersion: string;
  /** Requests the OS review sheet: true if requested, false if unavailable. Must not throw. */
  requestReview: () => Promise<boolean>;
};

/** Stateful glue for the app (src/state/rating.ts). Persistence is best-effort and nothing here throws. */
export class RatingController {
  private state = emptyRatingState();
  private ready: Promise<void> | null = null;
  private backgroundAt: number | null = null;
  private goodMoment = false;
  private asking = false;

  private readonly deps: RatingDeps;

  constructor(deps: RatingDeps) {
    this.deps = deps;
  }

  /** Loads state and counts this launch as an open. Idempotent. */
  start(): Promise<void> {
    this.ready ??= (async () => {
      let raw: string | null = null;
      try {
        raw = await this.deps.kv.get(RATING_KEY);
      } catch {
        raw = null;
      }
      this.state = countOpen(parseRatingState(raw));
      await this.save();
    })();
    return this.ready;
  }

  getState(): RatingState {
    return this.state;
  }

  onBackground(): void {
    this.backgroundAt = this.deps.now();
  }

  /** Back in the foreground: a long absence counts as another open. */
  async onForeground(): Promise<void> {
    await this.start();
    const away = this.backgroundAt;
    this.backgroundAt = null;
    if (away === null || this.deps.now() - away < OPEN_GAP_MS) return;
    this.state = countOpen(this.state);
    this.goodMoment = false; // a new open starts fresh
    await this.save();
  }

  /** A round finished. Only a good solo score sets up an ask. */
  onRoundScored(score: number, party: boolean): void {
    if (isGoodMoment(score, party)) this.goodMoment = true;
  }

  /** Called when Home comes into view. Asks if every rule holds; records the ask before the sheet. */
  async maybeAsk(screen: RatingScreen): Promise<AskVerdict | 'unavailable'> {
    await this.start();
    if (this.asking) return 'asked_this_version';
    const now = this.deps.now();
    const verdict = ratingVerdict(this.state, { now, appVersion: this.deps.appVersion, screen, goodMoment: this.goodMoment });
    if (verdict !== 'ask') return verdict;
    this.asking = true;
    this.goodMoment = false;
    try {
      const before = this.state;
      this.state = markAsked(this.state, this.deps.appVersion, now);
      await this.save();
      let shown: boolean;
      try {
        shown = await this.deps.requestReview();
      } catch {
        shown = true; // unknown: treat as asked, the polite side
      }
      if (!shown) {
        // Nothing was shown (no store, Expo Go): do not use up this version's ask.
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
      await this.deps.kv.set(RATING_KEY, JSON.stringify(this.state));
    } catch {
      // best-effort
    }
  }
}
