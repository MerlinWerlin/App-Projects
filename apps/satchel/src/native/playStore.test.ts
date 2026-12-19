// The Android (Google Play) store backend with a fake expo-iap and in-memory storage: unlock purchase, pending,
// cancel, acknowledgement, refund (empty Play answer), offline fallback, the phone-local 7-day trial, and that the
// results read the same way as StoreKit's through src/core/access.ts.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ACCESS_CACHE_KEY, TRIAL_SKU, UNLOCK_SKU, accessOf, fromTransactions } from '../core/access.ts';
import { TRIAL_LOCAL_KEY, createPlayBackend, parseTrialStart, type KeyValue } from './playStore.ts';

const NOW = Date.UTC(2026, 11, 19, 9, 0, 0);
const DAY = 24 * 60 * 60 * 1000;

function mem(init: Record<string, string> = {}): KeyValue & { data: Record<string, string> } {
  const data = { ...init };
  return { data, getItem: async (k) => (k in data ? data[k]! : null), setItem: async (k, v) => void (data[k] = v) };
}

type P = Record<string, unknown>;
function fakeIap(opts: { owned?: P[]; online?: boolean; onBuy?: (emit: (p: P) => void, fail: (e: unknown) => void) => void } = {}) {
  const updated = new Set<(p: P) => void>();
  const errors = new Set<(e: unknown) => void>();
  const finished: P[] = [];
  let owned = opts.owned ?? [];
  const online = () => opts.online !== false;
  return {
    finished,
    setOwned: (o: P[]) => (owned = o),
    emit: (p: P) => updated.forEach((f) => f(p)),
    module: {
      initConnection: async () => {
        if (!online()) throw new Error('offline');
        return true;
      },
      fetchProducts: async () => [{ id: UNLOCK_SKU, displayPrice: 'A$2.99', displayName: 'Satchel Full Unlock' }],
      getAvailablePurchases: async () => {
        if (!online()) throw new Error('offline');
        return owned;
      },
      finishTransaction: async ({ purchase }: { purchase: P }) => void finished.push(purchase),
      purchaseUpdatedListener: (f: (p: P) => void) => {
        updated.add(f);
        return { remove: () => updated.delete(f) };
      },
      purchaseErrorListener: (f: (e: unknown) => void) => {
        errors.add(f);
        return { remove: () => errors.delete(f) };
      },
      requestPurchase: async () => {
        opts.onBuy?.(
          (p) => updated.forEach((f) => f(p)),
          (e) => errors.forEach((f) => f(e)),
        );
        return null;
      },
    },
  };
}

const unlockPurchase = (extra: P = {}): P => ({ productId: UNLOCK_SKU, purchaseState: 'purchased', transactionDate: NOW - DAY, purchaseToken: 'tok-1', isAcknowledgedAndroid: false, ...extra });

test('the Play price comes from Google Play; no price for the trial (it is not a Play product)', async () => {
  const b = createPlayBackend(fakeIap().module, mem(), () => NOW);
  assert.deepEqual(await b.getProducts([TRIAL_SKU, UNLOCK_SKU]), [{ id: UNLOCK_SKU, displayPrice: 'A$2.99', displayName: 'Satchel Full Unlock' }]);
});

test('a new person is "new"; starting the trial saves its date on the phone and opens editing for 7 days', async () => {
  const store = mem();
  let now = NOW;
  const b = createPlayBackend(fakeIap().module, store, () => now);
  assert.equal(accessOf('store', fromTransactions(await b.entitlements([])), now).state, 'new');
  assert.deepEqual(await b.purchase(TRIAL_SKU), { status: 'purchased' });
  assert.equal(store.data[TRIAL_LOCAL_KEY], String(NOW));
  const a = accessOf('store', fromTransactions(await b.entitlements([])), now);
  assert.equal(a.state, 'trial');
  assert.equal(a.daysLeft, 7);
  // A second start never restarts the trial.
  now = NOW + 3 * DAY;
  await b.purchase(TRIAL_SKU);
  assert.equal(store.data[TRIAL_LOCAL_KEY], String(NOW));
  now = NOW + 7 * DAY;
  assert.equal(accessOf('store', fromTransactions(await b.entitlements([])), now).state, 'expired');
});

test('the trial starts offline too (no Play connection needed)', async () => {
  const b = createPlayBackend(fakeIap({ online: false }).module, mem(), () => NOW);
  assert.deepEqual(await b.purchase(TRIAL_SKU), { status: 'purchased' });
  assert.equal(accessOf('store', fromTransactions(await b.entitlements([])), NOW).state, 'trial');
});

test('a trial that could not be saved is not granted', async () => {
  const broken: KeyValue = { getItem: async () => null, setItem: async () => {} };
  const b = createPlayBackend(fakeIap().module, broken, () => NOW);
  assert.deepEqual(await b.purchase(TRIAL_SKU), { status: 'failed', code: 'E_TRIAL_STORAGE' });
});

test('buying the unlock: PURCHASED grants and is acknowledged (not consumed)', async () => {
  const fake = fakeIap({ onBuy: (emit) => setTimeout(() => emit(unlockPurchase()), 5) });
  const b = createPlayBackend(fake.module, mem(), () => NOW);
  assert.deepEqual(await b.purchase(UNLOCK_SKU), { status: 'purchased' });
  assert.equal(fake.finished.length, 1);
  fake.setOwned([unlockPurchase({ isAcknowledgedAndroid: true })]);
  assert.equal(accessOf('store', fromTransactions(await b.entitlements([])), NOW).state, 'unlocked');
  assert.equal(fake.finished.length, 1, 'an acknowledged purchase is not acknowledged again');
});

test('a PENDING payment does not unlock; cancelling does not unlock', async () => {
  const pending = createPlayBackend(fakeIap({ onBuy: (emit) => emit(unlockPurchase({ purchaseState: 'pending' })) }).module, mem(), () => NOW);
  assert.equal((await pending.purchase(UNLOCK_SKU)).status, 'pending');
  const cancel = createPlayBackend(fakeIap({ onBuy: (_e, fail) => fail({ code: 'user-cancelled' }) }).module, mem(), () => NOW);
  assert.equal((await cancel.purchase(UNLOCK_SKU)).status, 'cancelled');
  const failing = createPlayBackend(fakeIap({ onBuy: (_e, fail) => fail({ code: 'network-error' }) }).module, mem(), () => NOW);
  assert.deepEqual(await failing.purchase(UNLOCK_SKU), { status: 'failed', code: 'network-error' });
});

test('"already owned" recovers the unlock from Play instead of failing', async () => {
  const fake = fakeIap({ owned: [unlockPurchase()], onBuy: (_e, fail) => fail({ code: 'already-owned' }) });
  const b = createPlayBackend(fake.module, mem(), () => NOW);
  assert.equal((await b.purchase(UNLOCK_SKU)).status, 'purchased');
});

test('a pending payment approved later is acknowledged and tells the app', async () => {
  const fake = fakeIap();
  const b = createPlayBackend(fake.module, mem(), () => NOW);
  const seen: (string | undefined)[] = [];
  b.addListener('onEntitlementChange', (e) => seen.push(e.productId));
  fake.emit(unlockPurchase());
  await new Promise((r) => setTimeout(r, 5));
  assert.deepEqual(seen, [UNLOCK_SKU]);
  assert.equal(fake.finished.length, 1);
});

test('an unacknowledged purchase found on refresh is acknowledged (recovery)', async () => {
  const fake = fakeIap({ owned: [unlockPurchase()] });
  const b = createPlayBackend(fake.module, mem(), () => NOW);
  await b.entitlements([]);
  assert.equal(fake.finished.length, 1);
});

test('a refund (Play answers with nothing owned) locks again; offline keeps the last saved answer', async () => {
  const fake = fakeIap({ owned: [] });
  const cached = mem({ [ACCESS_CACHE_KEY]: JSON.stringify({ unlocked: true, trialStart: null, checkedAt: NOW - DAY }) });
  const b = createPlayBackend(fake.module, cached, () => NOW);
  assert.equal(fromTransactions(await b.entitlements([])).unlocked, false);
  const offline = createPlayBackend(fakeIap({ online: false }).module, cached, () => NOW);
  assert.equal(fromTransactions(await offline.entitlements([])).unlocked, true);
});

test('restore: finds the unlock; rejects when Play is unreachable and the phone has nothing', async () => {
  const b = createPlayBackend(fakeIap({ owned: [unlockPurchase()] }).module, mem(), () => NOW);
  assert.equal(fromTransactions(await b.restore([])).unlocked, true);
  const off = createPlayBackend(fakeIap({ online: false }).module, mem(), () => NOW);
  await assert.rejects(() => off.restore([]));
  const offWithTrial = createPlayBackend(fakeIap({ online: false }).module, mem({ [TRIAL_LOCAL_KEY]: String(NOW) }), () => NOW);
  assert.equal(fromTransactions(await offWithTrial.restore([])).trialStart, NOW);
});

test('a saved trial date must look real (no far-future or junk dates)', () => {
  assert.equal(parseTrialStart(String(NOW), NOW), NOW);
  assert.equal(parseTrialStart('', NOW), null);
  assert.equal(parseTrialStart('abc', NOW), null);
  assert.equal(parseTrialStart(String(NOW + 30 * DAY), NOW), null);
  assert.equal(parseTrialStart('1000', NOW), null);
});
