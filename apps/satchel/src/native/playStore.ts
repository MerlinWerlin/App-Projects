// Android (Google Play) backend for the same store contract the iOS StoreKit module answers
// (modules/satchel-store/index.ts SatchelStoreNative), so src/native/store.ts, src/state/access.ts, the paywall and
// src/core/access.ts stay one code path on both platforms.
//
// It follows the pattern Linework and Cue already ship on Play (apps/linework/src/plus/iapStore.ts,
// apps/cue/src/plus/androidTrial.ts):
// - The one-time unlock (com.jared797.satchel.unlock) is a Play one-time product bought through expo-iap
//   (Play Billing). Only a PURCHASED purchase counts (never PENDING); it is acknowledged (never consumed), and an
//   unacknowledged one is acknowledged again on the next refresh, so Google never auto-refunds it.
// - The 7-day trial is NOT a Play product. Play has no free one-time trial, so on Android the person starts it
//   themselves and the start date is saved on this phone (TRIAL_LOCAL_KEY). It never charges and never renews.
//   Reinstalling or clearing the app's data can clear it: it is not tied to the Google account.
// - A successful Play query is authoritative (a refund or revocation locks again). When Play can't be asked
//   (offline, no Play services), entitlements() keeps the last answer saved on this phone instead of locking, and
//   restore() rejects so the paywall says the store couldn't be reached.
// Pure TypeScript with the expo-iap module and storage passed in, so Node tests can drive it with fakes
// (playStore.test.ts). Never imported on iOS at runtime.
import { ACCESS_CACHE_KEY, TRIAL_SKU, UNLOCK_SKU, parseAccessCache } from '../core/access.ts';

/** Where the Android trial's start (ms since 1970) is kept on this phone. */
export const TRIAL_LOCAL_KEY = 'satchel.android.trialStart.v1';

export type PlayProduct = { id: string; displayPrice: string; displayName: string };
export type PlayPurchaseStatus = { status: 'purchased' | 'cancelled' | 'pending' | 'failed'; code?: string };
export type PlayEntitlement = { productId: string; purchaseDate: number; revoked: boolean };

export type KeyValue = { getItem(k: string): Promise<string | null>; setItem(k: string, v: string): Promise<void> };

type Purchase = Record<string, unknown> & { productId?: unknown; id?: unknown; purchaseState?: unknown; transactionDate?: unknown; isAcknowledgedAndroid?: unknown };
type Sub = { remove?: () => void } | null | undefined;
// eslint-disable-next-line @typescript-eslint/no-explicit-any
export type IapModule = Record<string, any>;

export type PlayBackend = {
  isAvailable(): Promise<boolean>;
  getProducts(ids: string[]): Promise<PlayProduct[]>;
  purchase(id: string): Promise<PlayPurchaseStatus>;
  entitlements(ids: string[]): Promise<PlayEntitlement[]>;
  restore(ids: string[]): Promise<PlayEntitlement[]>;
  addListener(event: 'onEntitlementChange', cb: (e: { productId?: string }) => void): { remove(): void };
};

const idOf = (p: Purchase | null | undefined): string | null =>
  p && typeof p.productId === 'string' ? p.productId : p && typeof p.id === 'string' ? p.id : null;
const isUnlock = (p: Purchase | null | undefined) => idOf(p) === UNLOCK_SKU;
/** Only a completed payment counts. A missing state (older expo-iap) is read as purchased, like Cue does. */
const completed = (p: Purchase) => p.purchaseState === undefined || p.purchaseState === 'purchased';
const isPending = (p: Purchase) => p.purchaseState === 'pending';
const cancelled = (e: unknown) => /cancel/i.test(`${(e as { code?: unknown })?.code ?? ''} ${(e as { message?: unknown })?.message ?? ''}`);
const codeOf = (e: unknown) => String((e as { code?: unknown })?.code ?? 'E_PLAY').slice(0, 80);

/** A saved trial start, or null when there is none or it doesn't read as a real date. */
export function parseTrialStart(raw: string | null | undefined, nowMs: number): number | null {
  if (raw == null || raw.trim() === '') return null;
  const n = Number(raw);
  // Not before 2026 and not more than a day in the future (a wrong clock can't hand out a longer trial).
  if (!Number.isFinite(n) || n < Date.UTC(2026, 0, 1) || n > nowMs + 24 * 60 * 60 * 1000) return null;
  return Math.floor(n);
}

export function createPlayBackend(iap: IapModule, storage: KeyValue, now: () => number = Date.now, purchaseTimeoutMs = 180_000): PlayBackend {
  const changeListeners = new Set<(e: { productId?: string }) => void>();
  const notify = (productId?: string) => changeListeners.forEach((cb) => cb({ productId }));

  let connection: Promise<boolean> | null = null;
  const connect = (): Promise<boolean> => {
    connection ??= Promise.resolve()
      .then(() => iap.initConnection())
      .then(() => true)
      .catch(() => {
        connection = null;
        return false;
      });
    return connection;
  };

  // One acknowledgement per purchase token, even when the purchase listener and the purchase call both see it.
  const acknowledging = new Map<string, Promise<boolean>>();
  const acknowledge = async (p: Purchase): Promise<void> => {
    if (!completed(p) || p.isAcknowledgedAndroid === true) return;
    const token = String(p.purchaseToken ?? p.purchaseTokenAndroid ?? p.transactionId ?? '');
    const run = (): Promise<boolean> =>
      Promise.resolve()
        .then(() => iap.finishTransaction({ purchase: p, isConsumable: false }))
        .then(() => true)
        // The purchase still counts; the next refresh tries the acknowledgement again.
        .catch(() => false);
    if (!token) {
      await run();
      return;
    }
    const inFlight = acknowledging.get(token);
    if (inFlight) {
      await inFlight;
      return;
    }
    const job = run().then((ok) => {
      if (!ok) acknowledging.delete(token);
      return ok;
    });
    acknowledging.set(token, job);
    await job;
  };

  // Purchases that land outside a purchase() call (a pending payment approved later): acknowledge, then tell the app.
  let globalSubs: Sub[] | null = null;
  const watch = () => {
    if (globalSubs) return;
    globalSubs = [];
    try {
      if (typeof iap.purchaseUpdatedListener === 'function') {
        globalSubs.push(
          iap.purchaseUpdatedListener((p: Purchase) => {
            if (!isUnlock(p) || !completed(p)) return;
            void acknowledge(p).then(() => notify(UNLOCK_SKU));
          }),
        );
      }
    } catch {
      // listeners are optional; Restore still finds the purchase
    }
  };

  const trialStart = async (): Promise<number | null> => {
    try {
      return parseTrialStart(await storage.getItem(TRIAL_LOCAL_KEY), now());
    } catch {
      return null;
    }
  };
  const trialEntitlement = async (): Promise<PlayEntitlement[]> => {
    const start = await trialStart();
    return start == null ? [] : [{ productId: TRIAL_SKU, purchaseDate: start, revoked: false }];
  };
  const unlockEntitlement = (p: Purchase): PlayEntitlement => {
    const d = Number(p.transactionDate);
    return { productId: UNLOCK_SKU, purchaseDate: Number.isFinite(d) && d > 0 ? d : now(), revoked: false };
  };

  /** Play's answer for the unlock: an entitlement list (empty when not owned), or null when Play couldn't be asked. */
  const playUnlock = async (): Promise<PlayEntitlement[] | null> => {
    if (!(await connect())) return null;
    let list: unknown;
    try {
      list = await iap.getAvailablePurchases();
    } catch {
      return null;
    }
    if (!Array.isArray(list)) return null;
    const owned = (list as Purchase[]).find((p) => isUnlock(p) && completed(p));
    if (!owned) return [];
    await acknowledge(owned);
    return [unlockEntitlement(owned)];
  };

  /** The last unlock answer this phone saved (src/state/access.ts writes it after every successful check). */
  const savedUnlock = async (): Promise<PlayEntitlement[]> => {
    try {
      const cache = parseAccessCache(await storage.getItem(ACCESS_CACHE_KEY));
      return cache?.unlocked ? [{ productId: UNLOCK_SKU, purchaseDate: cache.checkedAt || now(), revoked: false }] : [];
    } catch {
      return [];
    }
  };

  const buyUnlock = async (): Promise<PlayPurchaseStatus> => {
    if (!(await connect())) return { status: 'failed', code: 'E_PLAY_UNAVAILABLE' };
    try {
      // Play Billing needs the product loaded before it can show the purchase sheet.
      await iap.fetchProducts({ skus: [UNLOCK_SKU], type: 'in-app' });
    } catch {
      // requestPurchase reports the real error
    }
    return new Promise<PlayPurchaseStatus>((resolve) => {
      let done = false;
      const subs: Sub[] = [];
      let timer: ReturnType<typeof setTimeout> | null = null;
      const finish = (r: PlayPurchaseStatus) => {
        if (done) return;
        done = true;
        for (const s of subs) {
          try {
            s?.remove?.();
          } catch {
            // already gone
          }
        }
        if (timer) clearTimeout(timer);
        resolve(r);
      };
      const onPurchase = async (p: Purchase) => {
        if (done || !isUnlock(p)) return;
        if (isPending(p)) return finish({ status: 'pending' });
        if (!completed(p)) return;
        await acknowledge(p);
        finish({ status: 'purchased' });
      };
      try {
        if (typeof iap.purchaseUpdatedListener === 'function') subs.push(iap.purchaseUpdatedListener((p: Purchase) => void onPurchase(p)));
        if (typeof iap.purchaseErrorListener === 'function') {
          subs.push(
            iap.purchaseErrorListener((e: unknown) => {
              if (cancelled(e)) return finish({ status: 'cancelled' });
              // Already owned (bought before, or on another phone with this Google account): Restore-style recovery.
              if (/already.?owned/i.test(codeOf(e) + String((e as { message?: unknown })?.message ?? ''))) {
                void playUnlock().then((u) => finish(u && u.length ? { status: 'purchased' } : { status: 'failed', code: codeOf(e) }));
                return;
              }
              finish({ status: 'failed', code: codeOf(e) });
            }),
          );
        }
      } catch {
        // listeners optional: the requestPurchase result below still settles the purchase
      }
      Promise.resolve()
        .then(() => iap.requestPurchase({ request: { google: { skus: [UNLOCK_SKU] } }, type: 'in-app' }))
        .then((r: Purchase | Purchase[] | null | undefined) => {
          const got = Array.isArray(r) ? r.find(isUnlock) : r;
          if (got && isUnlock(got)) void onPurchase(got);
        })
        .catch((e: unknown) => {
          if (cancelled(e)) return finish({ status: 'cancelled' });
          finish({ status: 'failed', code: codeOf(e) });
        });
      // Never hang the button. A late purchase is still found by Restore and by the listener above.
      timer = setTimeout(() => finish({ status: 'failed', code: 'E_PLAY_TIMEOUT' }), purchaseTimeoutMs);
    });
  };

  const startTrial = async (): Promise<PlayPurchaseStatus> => {
    try {
      const existing = await trialStart();
      // Started before on this phone: keep the original date, never restart it.
      if (existing != null) return { status: 'purchased' };
      const start = now();
      await storage.setItem(TRIAL_LOCAL_KEY, String(start));
      // Saved before access is granted: a write that didn't stick never starts an unrecorded trial.
      if ((await trialStart()) !== start) return { status: 'failed', code: 'E_TRIAL_STORAGE' };
      notify(TRIAL_SKU);
      return { status: 'purchased' };
    } catch {
      return { status: 'failed', code: 'E_TRIAL_STORAGE' };
    }
  };

  return {
    async isAvailable() {
      return connect();
    },
    async getProducts(ids) {
      if (!ids.includes(UNLOCK_SKU) || !(await connect())) return [];
      try {
        const list = (await iap.fetchProducts({ skus: [UNLOCK_SKU], type: 'in-app' })) as unknown;
        if (!Array.isArray(list)) return [];
        const out: PlayProduct[] = [];
        for (const p of list as Record<string, unknown>[]) {
          const id = typeof p?.id === 'string' ? p.id : typeof p?.productId === 'string' ? p.productId : null;
          const price = typeof p?.displayPrice === 'string' ? p.displayPrice : typeof p?.localizedPrice === 'string' ? p.localizedPrice : null;
          if (id === UNLOCK_SKU && price) out.push({ id, displayPrice: price, displayName: String(p.displayName ?? p.title ?? '') });
        }
        return out;
      } catch {
        return [];
      }
    },
    async purchase(id) {
      watch();
      if (id === TRIAL_SKU) return startTrial();
      if (id === UNLOCK_SKU) return buyUnlock();
      return { status: 'failed', code: 'E_UNKNOWN_PRODUCT' };
    },
    async entitlements() {
      watch();
      const unlock = (await playUnlock()) ?? (await savedUnlock());
      return [...unlock, ...(await trialEntitlement())];
    },
    async restore() {
      watch();
      const unlock = await playUnlock();
      if (unlock == null) {
        // Play unreachable: say so, unless this phone already has something to show.
        const trial = await trialEntitlement();
        const saved = await savedUnlock();
        if (!trial.length && !saved.length) throw Object.assign(new Error('Google Play could not be reached'), { code: 'E_PLAY_UNAVAILABLE' });
        return [...saved, ...trial];
      }
      return [...unlock, ...(await trialEntitlement())];
    },
    addListener(_event, cb) {
      watch();
      changeListeners.add(cb);
      return { remove: () => void changeListeners.delete(cb) };
    },
  };
}
