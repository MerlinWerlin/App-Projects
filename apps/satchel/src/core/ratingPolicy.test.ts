import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  emptyRatingState,
  markAsked,
  MIN_DAYS_BETWEEN_ASKS,
  MIN_OPENS,
  OPEN_GAP_MS,
  parseRatingState,
  RATING_KEY,
  RatingController,
  ratingVerdict,
  recordOpen,
  serializeRatingState,
  type RatingDeps,
} from './ratingPolicy.ts';

const DAY = 24 * 60 * 60 * 1000;
const opened = (n: number) => ({ ...emptyRatingState(), opens: n });

test('verdict: asks from the 10th open, not before', () => {
  assert.equal(MIN_OPENS, 10);
  assert.equal(ratingVerdict(opened(9), { now: 0, appVersion: '1.0.1' }), 'few_opens');
  assert.equal(ratingVerdict(opened(10), { now: 0, appVersion: '1.0.1' }), 'ask');
  assert.equal(ratingVerdict(opened(57), { now: 0, appVersion: '1.0.1' }), 'ask');
});

test('verdict: once per app version, and at least 90 days between asks on any version', () => {
  const t0 = 1_800_000_000_000;
  const asked = markAsked(opened(20), '1.0.1', t0);
  assert.equal(ratingVerdict(asked, { now: t0 + 400 * DAY, appVersion: '1.0.1' }), 'asked_this_version');
  assert.equal(ratingVerdict(asked, { now: t0 + (MIN_DAYS_BETWEEN_ASKS - 1) * DAY, appVersion: '1.1.0' }), 'asked_recently');
  assert.equal(ratingVerdict(asked, { now: t0 + MIN_DAYS_BETWEEN_ASKS * DAY, appVersion: '1.1.0' }), 'ask');
});

test('state: round-trips, and junk or an unknown version reads as fresh (never throws)', () => {
  const s = markAsked(recordOpen(recordOpen(emptyRatingState())), '1.0.1', 5);
  assert.deepEqual(parseRatingState(serializeRatingState(s)), s);
  for (const raw of [null, '', 'nope', '[]', '{"version":2,"opens":50}', 'null']) assert.deepEqual(parseRatingState(raw), emptyRatingState());
  assert.equal(parseRatingState('{"version":1,"opens":-3,"askedVersions":["1.0.0",7],"lastAskedAt":"x"}').opens, 0);
  assert.deepEqual(parseRatingState('{"version":1,"opens":3.7,"askedVersions":["1.0.0",7]}').askedVersions, ['1.0.0']);
});

function harness(over: Partial<RatingDeps> = {}, stored: string | null = null) {
  const kv = new Map<string, string>();
  if (stored) kv.set(RATING_KEY, stored);
  let now = 1_800_000_000_000;
  let reviews = 0;
  const deps: RatingDeps = {
    kv: { getItem: async (k) => kv.get(k) ?? null, setItem: async (k, v) => void kv.set(k, v) },
    now: () => now,
    appVersion: '1.0.1',
    requestReview: async () => {
      reviews++;
      return true;
    },
    isActive: () => true,
    ...over,
  };
  const c = new RatingController(deps);
  return { c, kv, advance: (ms: number) => (now += ms), reviews: () => reviews };
}

test('controller: a launch counts one open; a return after 30 min counts another, a quick switch does not', async () => {
  const h = harness();
  await h.c.start();
  await h.c.start();
  assert.equal(h.c.getState().opens, 1);
  h.c.onBackground();
  h.advance(OPEN_GAP_MS - 1000);
  assert.equal(await h.c.onForeground(), false);
  h.c.onBackground();
  h.advance(OPEN_GAP_MS);
  assert.equal(await h.c.onForeground(), true);
  assert.equal(h.c.getState().opens, 2);
  assert.equal(parseRatingState(h.kv.get(RATING_KEY) ?? null).opens, 2, 'saved on the phone');
});

test('controller: the 10th open plus a good moment shows the OS sheet once for this version', async () => {
  const h = harness({}, serializeRatingState(opened(8)));
  await h.c.start(); // 9th open
  assert.equal(await h.c.goodMoment(), 'few_opens');
  h.c.onBackground();
  h.advance(OPEN_GAP_MS);
  await h.c.onForeground(); // 10th open
  assert.equal(await h.c.goodMoment(), 'ask');
  assert.equal(h.reviews(), 1);
  assert.equal(await h.c.goodMoment(), 'asked_this_version');
  assert.equal(h.reviews(), 1);
  assert.deepEqual(parseRatingState(h.kv.get(RATING_KEY) ?? null).askedVersions, ['1.0.1']);
});

test('controller: no sheet available (simulator, no store) keeps the ask for later; a throw counts as asked', async () => {
  const none = harness({ requestReview: async () => false }, serializeRatingState(opened(15)));
  assert.equal(await none.c.goodMoment(), 'unavailable');
  assert.deepEqual(none.c.getState().askedVersions, []);
  const boom = harness({ requestReview: async () => { throw new Error('x'); } }, serializeRatingState(opened(15)));
  assert.equal(await boom.c.goodMoment(), 'ask');
  assert.deepEqual(boom.c.getState().askedVersions, ['1.0.1']);
});

test('controller: never asks from the background, and a broken store never throws', async () => {
  const bg = harness({ isActive: () => false }, serializeRatingState(opened(15)));
  assert.equal(await bg.c.goodMoment(), 'inactive');
  const broken = harness({ kv: { getItem: async () => { throw new Error('x'); }, setItem: async () => { throw new Error('y'); } } });
  await broken.c.start();
  assert.equal(broken.c.getState().opens, 1);
  assert.equal(await broken.c.goodMoment(), 'few_opens');
});

test('controller: two good moments at once request the sheet only once', async () => {
  let release: () => void = () => {};
  let calls = 0;
  const h = harness({ requestReview: () => { calls++; return new Promise<boolean>((r) => { release = () => r(true); }); } }, serializeRatingState(opened(15)));
  await h.c.start();
  const first = h.c.goodMoment();
  await new Promise((r) => setTimeout(r, 10));
  assert.equal(await h.c.goodMoment(), 'asked_this_version');
  release();
  assert.equal(await first, 'ask');
  assert.equal(calls, 1);
});
