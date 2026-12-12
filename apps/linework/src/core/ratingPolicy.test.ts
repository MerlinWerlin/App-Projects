import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  MIN_DAYS_BETWEEN_ASKS,
  MIN_OPENS,
  MemoryKv,
  OPEN_GAP_MS,
  RATING_KEY,
  RatingController,
  emptyRatingState,
  markAsked,
  parseRatingState,
  ratingVerdict,
  recordOpen,
  serializeRatingState,
  shouldAskForRating,
  type KvStore,
  type RatingState,
} from './ratingPolicy.ts';

const DAY = 24 * 60 * 60 * 1000;
const T0 = 1_760_000_000_000;

const withOpens = (opens: number, over: Partial<RatingState> = {}): RatingState => ({ ...emptyRatingState(), opens, ...over });
const ctx = (over: Partial<{ now: number; appVersion: string; goodMoment: boolean }> = {}) => ({
  now: T0,
  appVersion: '1.0.5',
  goodMoment: true,
  ...over,
});

test('asks only from the 10th open on', () => {
  assert.equal(MIN_OPENS, 10);
  assert.equal(ratingVerdict(withOpens(0), ctx()), 'few_opens');
  assert.equal(ratingVerdict(withOpens(9), ctx()), 'few_opens');
  assert.equal(ratingVerdict(withOpens(10), ctx()), 'ask');
  assert.equal(ratingVerdict(withOpens(57), ctx()), 'ask');
});

test('never without a good moment (a saved drawing, off the trace screen)', () => {
  assert.equal(ratingVerdict(withOpens(20), ctx({ goodMoment: false })), 'no_good_moment');
  assert.equal(shouldAskForRating(withOpens(20), ctx({ goodMoment: false })), false);
});

test('at most once per app version', () => {
  const s = markAsked(withOpens(20), '1.0.5', T0 - 200 * DAY);
  assert.equal(ratingVerdict(s, ctx()), 'asked_this_version');
  assert.equal(ratingVerdict(s, ctx({ appVersion: '1.0.6' })), 'ask');
});

test('at least 90 days between asks, across versions', () => {
  assert.equal(MIN_DAYS_BETWEEN_ASKS, 90);
  const s = markAsked(withOpens(20), '1.0.4', T0);
  assert.equal(ratingVerdict(s, ctx({ now: T0 + 89 * DAY })), 'asked_recently');
  assert.equal(ratingVerdict(s, ctx({ now: T0 + 90 * DAY })), 'ask');
});

test('parse never throws and drops junk', () => {
  assert.deepEqual(parseRatingState(null), emptyRatingState());
  assert.deepEqual(parseRatingState('{oops'), emptyRatingState());
  assert.deepEqual(parseRatingState('{"version":2,"opens":50}'), emptyRatingState());
  assert.deepEqual(parseRatingState('null'), emptyRatingState());
  const s = parseRatingState('{"version":1,"opens":-3,"askedVersions":["1.0.4",7],"lastAskedAt":"x"}');
  assert.deepEqual(s, { version: 1, opens: 0, askedVersions: ['1.0.4'], lastAskedAt: null });
  const round = markAsked(recordOpen(withOpens(11)), '1.0.5', T0);
  assert.deepEqual(parseRatingState(serializeRatingState(round)), round);
});

test('asked list is bounded', () => {
  let s = withOpens(10);
  for (let i = 0; i < 40; i++) s = markAsked(s, `1.0.${i}`, T0);
  assert.equal(s.askedVersions.length, 20);
  assert.equal(s.askedVersions.at(-1), '1.0.39');
  assert.equal(markAsked(s, '1.0.39', T0).askedVersions.length, 20);
});

function rig(opts: { stored?: RatingState; requestReview?: () => Promise<boolean>; kv?: KvStore; version?: string } = {}) {
  const kv = opts.kv ?? new MemoryKv();
  if (opts.stored && kv instanceof MemoryKv) kv.map.set(RATING_KEY, serializeRatingState(opts.stored));
  let now = T0;
  let calls = 0;
  const c = new RatingController({
    kv,
    now: () => now,
    appVersion: opts.version ?? '1.0.5',
    requestReview: async () => {
      calls++;
      return opts.requestReview ? opts.requestReview() : true;
    },
  });
  return { c, kv, advance: (ms: number) => (now += ms), calls: () => calls };
}

test('a cold launch counts as an open and is stored', async () => {
  const { c, kv } = rig({ stored: withOpens(4) });
  await c.start();
  await c.start(); // idempotent
  assert.equal(c.getState().opens, 5);
  assert.equal(parseRatingState(await kv.getItem(RATING_KEY)).opens, 5);
});

test('a return to the foreground counts only after a real absence', async () => {
  const { c, advance } = rig();
  await c.start();
  c.onBackground();
  advance(60 * 1000); // camera permission hop to Settings
  assert.equal(await c.onForeground(), false);
  assert.equal(c.getState().opens, 1);
  c.onBackground();
  advance(OPEN_GAP_MS);
  assert.equal(await c.onForeground(), true);
  assert.equal(c.getState().opens, 2);
  assert.equal(await c.onForeground(), false); // no background in between
});

test('the 10th launch plus a saved drawing asks once, then not again this version', async () => {
  const { c, calls, kv } = rig({ stored: withOpens(9) });
  await c.start();
  assert.equal(await c.maybeAsk(), 'no_good_moment');
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'ask');
  assert.equal(calls(), 1);
  const stored = parseRatingState(await kv.getItem(RATING_KEY));
  assert.deepEqual(stored.askedVersions, ['1.0.5']);
  assert.equal(stored.lastAskedAt, T0);
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'asked_this_version');
  assert.equal(calls(), 1);
});

test('the good moment is used up by maybeAsk', async () => {
  const { c } = rig({ stored: withOpens(3) });
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'few_opens');
  assert.equal(c.hasGoodMoment(), false);
  assert.equal(await c.maybeAsk(), 'no_good_moment');
});

test('unavailable sheet does not use up the ask', async () => {
  const { c, kv } = rig({ stored: withOpens(12), requestReview: async () => false });
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'unavailable');
  const stored = parseRatingState(await kv.getItem(RATING_KEY));
  assert.deepEqual(stored.askedVersions, []);
  assert.equal(stored.lastAskedAt, null);
});

test('a throwing sheet fails silently and counts as asked', async () => {
  const { c } = rig({
    stored: withOpens(12),
    requestReview: async () => {
      throw new Error('boom');
    },
  });
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'ask');
  assert.deepEqual(c.getState().askedVersions, ['1.0.5']);
});

test('a broken store never throws; nothing is asked before 10 opens', async () => {
  const bad: KvStore = {
    getItem: async () => {
      throw new Error('no disk');
    },
    setItem: async () => {
      throw new Error('no disk');
    },
  };
  const { c, calls } = rig({ kv: bad });
  await c.start();
  c.onGoodMoment();
  assert.equal(await c.maybeAsk(), 'few_opens');
  assert.equal(calls(), 0);
});

test('a new version may ask again only after 90 days', async () => {
  const asked = markAsked(withOpens(30), '1.0.5', T0);
  const early = rig({ stored: asked, version: '1.0.6' });
  early.advance(30 * DAY);
  early.c.onGoodMoment();
  assert.equal(await early.c.maybeAsk(), 'asked_recently');
  const later = rig({ stored: asked, version: '1.0.6' });
  later.advance(91 * DAY);
  later.c.onGoodMoment();
  assert.equal(await later.c.maybeAsk(), 'ask');
});
