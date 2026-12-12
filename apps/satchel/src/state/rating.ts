// App wiring for the rating ask (src/core/ratingPolicy.ts): counts opens (the launch, and returns to the foreground
// after 30 min away) and, a moment after a good moment (a document or booking saved, an import finished), asks the
// OS for its review sheet when the policy allows. Kept on the phone in AsyncStorage. Never throws.
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import { useEffect } from 'react';
import { AppState } from 'react-native';
import { MOMENT_DELAY_MS, RatingController } from '../core/ratingPolicy.ts';
import { requestStoreReview } from '../native/storeReview.ts';

let controller: RatingController | null = null;

function rating(): RatingController {
  if (!controller) {
    controller = new RatingController({
      kv: { getItem: (k) => AsyncStorage.getItem(k), setItem: (k, v) => AsyncStorage.setItem(k, v) },
      now: () => Date.now(),
      appVersion: Constants.expoConfig?.version ?? 'unknown',
      requestReview: requestStoreReview,
      isActive: () => AppState.currentState === 'active',
    });
  }
  return controller;
}

/** In the root layout: counts this launch and later returns to the app as opens. */
export function useRatingOpens(): void {
  useEffect(() => {
    void rating().start();
    const sub = AppState.addEventListener('change', (s) => {
      if (s === 'background') rating().onBackground();
      else if (s === 'active') void rating().onForeground();
    });
    return () => sub.remove();
  }, []);
}

/** Call right after something went well (a save or an import finished). Asks a moment later, if the rules allow. */
export function ratingGoodMoment(): void {
  setTimeout(() => {
    void rating().goodMoment();
  }, MOMENT_DELAY_MS);
}
