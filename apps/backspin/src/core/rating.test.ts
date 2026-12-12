import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  emptyRatingState,
  GOOD_SCORE,
  isGoodMoment,
  MIN_OPENS,
  OPEN_GAP_MS,
  parseRatingState,
  RATING_KEY,
  RatingController,
  ratingVerdict,
  type RatingState,
} from './rating.ts';

const DAY = 24 * 60 * 60 * 1000;
const T0 = Date.UTC(2026, 11, 12);
const opened = (n: number, extra: Partial<RatingState> = {}): RatingState => ({ ...emptyRatingState(), opens: n, ...extra });
const ctx = (o: Partial<{ now: number; appVersion: string; screen: 'home' | 'other'; goodMoment: boolean }> = {}) => ({
  now: T0, appVersion: '1.0.3', screen: 'home' as const, goodMoment: true, ...o,
});

test('asks on Home after a good moment once the app has been opened 10 times', () => {
  assert.equal(ratingVerdict(opened(MIN_OPENS), ctx()), 'ask');
  assert.equal(ratingVerdict(opened(MIN_OPENS + 5), ctx()), 'ask');
});

test('never before 10 opens', () => {
  assert.equal(ratingVerdict(opened(MIN_OPENS - 1), ctx()), 'few_opens');
  assert.equal(ratingVerdict(opened(0), ctx()), 'few_opens');
});

test('never away from Home (round, recording, Party, settings)', () => {
  assert.equal(ratingVerdict(opened(20), ctx({ screen: 'other' })), 'wrong_screen');
});

test('only right after a good moment', () => {
  assert.equal(ratingVerdict(opened(20), ctx({ goodMoment: false })), 'no_good_moment');
  assert.equal(isGoodMoment(GOOD_SCORE, false), true);
  assert.equal(isGoodMoment(GOOD_SCORE - 1, false), false);
  assert.equal(isGoodMoment(99, true), false, 'Party rounds never count');
});

test('at most once per version and 90 days apart', () => {
  assert.equal(ratingVerdict(opened(20, { askedVersions: ['1.0.3'], lastAskedAt: T0 - 200 * DAY }), ctx()), 'asked_this_version');
  assert.equal(ratingVerdict(opened(20, { askedVersions: ['1.0.2'], lastAskedAt: T0 - 89 * DAY }), ctx()), 'asked_recently');
  assert.equal(ratingVerdict(opened(20, { askedVersions: ['1.0.2'], lastAskedAt: T0 - 91 * DAY }), ctx()), 'ask');
});

test('bad stored state never throws', () => {
  for (const raw of [null, '', 'nope', '[]', '{"opens":"x","askedVersions":5}', 'null']) {
    const s = parseRatingState(raw);
    assert.equal(s.opens, 0);
    assert.deepEqual(s.askedVersions, []);
  }
  assert.equal(parseRatingState('{"opens":12.7,"askedVersions":["1.0.2",3],"lastAskedAt":5}').opens, 12);
});

function rig(stored: RatingState | null, review: () => Promise<boolean> = async () => true) {
  const m = new Map<string, string>();
  if (stored) m.set(RATING_KEY, JSON.stringify(stored));
  let now = T0;
  const calls = { review: 0 };
  const c = new RatingController({
    kv: { get: async (k) => m.get(k) ?? null, set: async (k, v) => void m.set(k, v) },
    now: () => now,
    appVersion: '1.0.3',
    requestReview: async () => {
      calls.review++;
      return review();
    },
  });
  return { c, m, calls, tick: (ms: number) => (now += ms) };
}

test('each launch counts as an open; a long absence counts as another, a short one does not', async () => {
  const r = rig(opened(3));
  await r.c.start();
  await r.c.start();
  assert.equal(r.c.getState().opens, 4);
  r.c.onBackground();
  r.tick(OPEN_GAP_MS - 1);
  await r.c.onForeground();
  assert.equal(r.c.getState().opens, 4);
  r.c.onBackground();
  r.tick(OPEN_GAP_MS);
  await r.c.onForeground();
  assert.equal(r.c.getState().opens, 5);
  assert.equal(JSON.parse(r.m.get(RATING_KEY) ?? '{}').opens, 5);
});

test('controller asks once after a good solo round, then not again this version', async () => {
  const r = rig(opened(MIN_OPENS - 1)); // this launch makes 10
  await r.c.start();
  assert.equal(await r.c.maybeAsk('home'), 'no_good_moment');
  r.c.onRoundScored(95, true); // Party: never
  assert.equal(await r.c.maybeAsk('home'), 'no_good_moment');
  r.c.onRoundScored(40, false); // weak score: no
  assert.equal(await r.c.maybeAsk('home'), 'no_good_moment');
  r.c.onRoundScored(82, false);
  assert.equal(await r.c.maybeAsk('other'), 'wrong_screen');
  assert.equal(await r.c.maybeAsk('home'), 'ask');
  assert.equal(r.calls.review, 1);
  r.c.onRoundScored(90, false);
  assert.equal(await r.c.maybeAsk('home'), 'asked_this_version');
  assert.equal(r.calls.review, 1);
  assert.deepEqual(JSON.parse(r.m.get(RATING_KEY) ?? '{}').askedVersions, ['1.0.3']);
});

test('unavailable or failing review sheet fails silently and does not use up the ask', async () => {
  const r = rig(opened(20), async () => false);
  await r.c.start();
  r.c.onRoundScored(80, false);
  assert.equal(await r.c.maybeAsk('home'), 'unavailable');
  assert.deepEqual(r.c.getState().askedVersions, []);
  const bad = rig(opened(20), async () => {
    throw new Error('boom');
  });
  await bad.c.start();
  bad.c.onRoundScored(80, false);
  assert.equal(await bad.c.maybeAsk('home'), 'ask'); // unknown outcome: counted as asked, never re-asked
});

test('storage failures never throw', async () => {
  const c = new RatingController({
    kv: { get: async () => { throw new Error('x'); }, set: async () => { throw new Error('y'); } },
    now: () => T0,
    appVersion: '1.0.3',
    requestReview: async () => true,
  });
  await c.start();
  assert.equal(c.getState().opens, 1);
});
