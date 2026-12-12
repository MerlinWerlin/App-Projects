// The app's one rating controller (policy: src/core/rating.ts). Only the OS review sheet, never our own prompt.
import Constants, { ExecutionEnvironment } from 'expo-constants';
import { RatingController } from '../core/rating.ts';
import { storage } from '../native/device.ts';

/** Requests Apple's review sheet. False when unavailable (Expo Go, no module, no store). Never throws. */
async function requestReview(): Promise<boolean> {
  try {
    if (Constants.executionEnvironment === ExecutionEnvironment.StoreClient) return false; // never rate Expo Go
    const m = require('expo-store-review') as { isAvailableAsync?: () => Promise<boolean>; requestReview?: () => Promise<void> };
    if (typeof m?.isAvailableAsync !== 'function' || typeof m.requestReview !== 'function') return false;
    if (!(await m.isAvailableAsync())) return false;
    await m.requestReview();
    return true;
  } catch {
    return false;
  }
}

export const rating = new RatingController({
  kv: storage,
  now: () => Date.now(),
  appVersion: Constants.expoConfig?.version ?? 'unknown',
  requestReview,
});
