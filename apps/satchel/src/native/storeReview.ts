// The OS's own review sheet via expo-store-review (Jared, 12 Dec 2026: ask for a rating after about 10 opens; policy
// in src/core/ratingPolicy.ts). Loaded by a guarded require inside a function, so a build or test without the
// native module gets false and nothing happens. Inside Expo Go it does nothing, so no one is asked to rate Expo Go.
// Satchel never shows a pre-prompt of its own. Never throws.
type StoreReviewLike = { isAvailableAsync?: () => Promise<boolean>; requestReview?: () => Promise<void> };

function loadStoreReview(): StoreReviewLike | null {
  try {
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const constants = require('expo-constants') as { default?: { executionEnvironment?: string }; executionEnvironment?: string } | null;
    const env = constants?.default?.executionEnvironment ?? constants?.executionEnvironment;
    if (env === 'storeClient') return null;
    // eslint-disable-next-line @typescript-eslint/no-require-imports
    const mod = require('expo-store-review') as (StoreReviewLike & { default?: StoreReviewLike }) | null;
    if (!mod) return null;
    if (typeof mod.requestReview === 'function') return mod;
    return mod.default && typeof mod.default.requestReview === 'function' ? mod.default : null;
  } catch {
    return null;
  }
}

/** Requests the OS review sheet. True when requested (the OS may still not show it), false when unavailable. */
export async function requestStoreReview(): Promise<boolean> {
  try {
    const m = loadStoreReview();
    if (!m || typeof m.requestReview !== 'function' || typeof m.isAvailableAsync !== 'function') return false;
    if (!(await m.isAvailableAsync())) return false;
    await m.requestReview();
    return true;
  } catch {
    return false;
  }
}
