import {
  MIN_DAYS_BETWEEN_ASKS,
  MIN_OPENS,
  OPEN_GAP_MS,
  RATING_KEY,
  RatingController,
  emptyRatingState,
  markAsked,
  parseRatingState,
  ratingVerdict,
  recordOpen,
  serializeRatingState,
  type RatingState,
} from './ratingPolicy';
import { MemoryKv, type KvStore } from './library';

const DAY = 24 * 60 * 60 * 1000;
const T0 = 1_760_000_000_000;
const opened = (n: number): RatingState => ({ ...emptyRatingState(), opens: n });
const at = (days: number, appVersion = '1.0.4') => ({ now: T0 + days * DAY, appVersion });

describe('ratingVerdict', () => {
  it('waits for 10 opens', () => {
    expect(MIN_OPENS).toBe(10);
    expect(ratingVerdict(opened(0), at(0))).toBe('few_opens');
    expect(ratingVerdict(opened(9), at(0))).toBe('few_opens');
    expect(ratingVerdict(opened(10), at(0))).toBe('ask');
    expect(ratingVerdict(opened(50), at(0))).toBe('ask');
  });

  it('asks at most once per app version', () => {
    const s = markAsked(opened(12), '1.0.4', T0 - 400 * DAY);
    expect(ratingVerdict(s, at(0, '1.0.4'))).toBe('asked_this_version');
    expect(ratingVerdict(s, at(0, '1.0.5'))).toBe('ask');
  });

  it('keeps at least 90 days between asks, even across versions', () => {
    const s = markAsked(opened(12), '1.0.4', T0);
    expect(ratingVerdict(s, at(MIN_DAYS_BETWEEN_ASKS - 1, '1.0.5'))).toBe('asked_recently');
    expect(ratingVerdict(s, at(MIN_DAYS_BETWEEN_ASKS, '1.0.5'))).toBe('ask');
  });
});

describe('stored state', () => {
  it('round-trips and survives junk', () => {
    const s = markAsked(recordOpen(opened(4)), '1.0.4', T0);
    expect(parseRatingState(serializeRatingState(s))).toEqual(s);
    expect(parseRatingState(null)).toEqual(emptyRatingState());
    expect(parseRatingState('{not json')).toEqual(emptyRatingState());
    expect(parseRatingState(JSON.stringify({ version: 99, opens: 50 }))).toEqual(emptyRatingState());
    expect(parseRatingState(JSON.stringify({ version: 1, opens: -3, askedVersions: [1, 'x'], lastAskedAt: 'no' }))).toEqual({
      ...emptyRatingState(),
      askedVersions: ['x'],
    });
  });
});

function controller(opts: { opens?: number; review?: () => Promise<boolean>; kv?: KvStore; version?: string } = {}) {
  const kv = opts.kv ?? new MemoryKv();
  let now = T0;
  const review = jest.fn(opts.review ?? (async () => true));
  const make = () => new RatingController({ kv, now: () => now, appVersion: opts.version ?? '1.0.4', requestReview: review });
  return { kv, review, make, advance: (ms: number) => { now += ms; } };
}

describe('RatingController', () => {
  it('counts each launch, and a return only after a long absence', async () => {
    const c = controller();
    const a = c.make();
    await a.start();
    await a.start(); // idempotent
    expect(a.getState().opens).toBe(1);
    a.onBackground();
    c.advance(OPEN_GAP_MS - 1);
    expect(await a.onForeground()).toBe(false);
    a.onBackground();
    c.advance(OPEN_GAP_MS);
    expect(await a.onForeground()).toBe(true);
    expect(a.getState().opens).toBe(2);
    const b = c.make(); // next cold launch reads the stored count
    await b.start();
    expect(b.getState().opens).toBe(3);
  });

  it('does not ask before the 10th open, then shows the OS sheet once', async () => {
    const c = controller();
    for (let i = 1; i < MIN_OPENS; i++) {
      const x = c.make();
      expect(await x.maybeAsk()).toBe('few_opens');
    }
    expect(c.review).not.toHaveBeenCalled();
    const tenth = c.make();
    expect(await tenth.maybeAsk()).toBe('ask');
    expect(c.review).toHaveBeenCalledTimes(1);
    expect(await tenth.maybeAsk()).toBe('asked_this_version');
    const later = c.make();
    expect(await later.maybeAsk()).toBe('asked_this_version');
    expect(c.review).toHaveBeenCalledTimes(1);
  });

  it('records the ask before requesting the sheet', async () => {
    const kv = new MemoryKv();
    let storedDuringSheet: string | null | undefined;
    const c = controller({ kv, review: async () => { storedDuringSheet = await kv.getItem(RATING_KEY); return true; } });
    await kv.setItem(RATING_KEY, serializeRatingState(opened(20)));
    await c.make().maybeAsk();
    expect(parseRatingState(storedDuringSheet ?? null).askedVersions).toEqual(['1.0.4']);
  });

  it('fails silently when the sheet is unavailable, and keeps the ask for later', async () => {
    const kv = new MemoryKv();
    await kv.setItem(RATING_KEY, serializeRatingState(opened(20)));
    const c = controller({ kv, review: async () => false });
    const x = c.make();
    expect(await x.maybeAsk()).toBe('unavailable');
    expect(x.getState().askedVersions).toEqual([]);
    expect(x.getState().lastAskedAt).toBeNull();
  });

  it('treats a throwing sheet as asked, and never throws itself', async () => {
    const kv = new MemoryKv();
    await kv.setItem(RATING_KEY, serializeRatingState(opened(20)));
    const c = controller({ kv, review: async () => { throw new Error('boom'); } });
    const x = c.make();
    await expect(x.maybeAsk()).resolves.toBe('ask');
    expect(x.getState().askedVersions).toEqual(['1.0.4']);
  });

  it('keeps working when storage fails', async () => {
    const broken: KvStore = { getItem: async () => { throw new Error('read'); }, setItem: async () => { throw new Error('write'); } };
    const c = controller({ kv: broken });
    const x = c.make();
    await expect(x.start()).resolves.toBeUndefined();
    await expect(x.maybeAsk()).resolves.toBe('few_opens');
  });
});
