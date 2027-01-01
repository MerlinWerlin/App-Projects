/**
 * App-wide rating controller (policy in src/core/ratingPolicy.ts). startRatingTracking() runs once
 * from the root layout and counts opens; screens call askForRatingAfterGoodMoment() right after a
 * finished read or after leaving Record with a saved take. Everything here fails silently.
 */
import { AppState as RNAppState } from 'react-native';
import { RatingController } from '../core/ratingPolicy';
import { loadKv } from '../native/kv';
import { requestStoreReview } from '../native/storeReview';

declare const require: (id: string) => unknown;

function appVersion(): string {
  try {
     
    const mod = require('expo-constants') as { default?: { expoConfig?: { version?: string } }; expoConfig?: { version?: string } };
    return (mod.default ?? mod).expoConfig?.version ?? '0';
  } catch {
    return '0';
  }
}

let controller: RatingController | null = null;

function rating(): RatingController {
  controller ??= new RatingController({ kv: loadKv(), now: Date.now, appVersion: appVersion(), requestReview: requestStoreReview });
  return controller;
}

/** Counts this launch and later long returns to the foreground. Returns an unsubscribe. */
export function startRatingTracking(): () => void {
  try {
    void rating().start();
    const sub = RNAppState.addEventListener('change', (s) => {
      if (s === 'background') rating().onBackground();
      else if (s === 'active') void rating().onForeground();
    });
    return () => sub.remove();
  } catch {
    return () => undefined;
  }
}

/**
 * Shows the OS review sheet if the policy allows it. Call only after a good moment. `stillCalm` is
 * checked when the delay ends, so a read or recording started in the meantime is never interrupted.
 */
export function askForRatingAfterGoodMoment(stillCalm: () => boolean = () => true, delayMs = 1200): void {
  try {
    setTimeout(() => {
      try {
        if (stillCalm()) void rating().maybeAsk();
      } catch {
        /* never surfaces */
      }
    }, delayMs);
  } catch {
    /* never surfaces */
  }
}
