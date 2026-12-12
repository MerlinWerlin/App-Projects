/**
 * App glue for the rating ask (rules in src/core/ratingPolicy.ts). One controller per app run:
 * - useRatingOpens() in app/_layout.tsx counts the launch and returns to the foreground;
 * - ratingGoodMoment() runs after a drawing is saved (app/trace.tsx);
 * - ratingAfterTrace() runs when the trace screen closes, so the OS sheet never lands mid-trace.
 * Everything is best-effort and silent: no dialog of our own, nothing thrown.
 */
import { useEffect } from 'react';
import { AppState } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import { RatingController } from '../core/ratingPolicy';
import { requestStoreReview } from './storeReview';

/** Wait after leaving the trace, so the sheet lands once the screen has settled, not over a tap. */
const CALM_DELAY_MS = 900;

let controller: RatingController | null = null;

function rating(): RatingController {
  if (!controller) {
    controller = new RatingController({
      kv: AsyncStorage,
      now: () => Date.now(),
      appVersion: String(Constants.expoConfig?.version ?? 'unknown'),
      requestReview: requestStoreReview,
    });
  }
  return controller;
}

/** Counts app opens. Mount once at the root. */
export function useRatingOpens(): void {
  useEffect(() => {
    let c: RatingController;
    try {
      c = rating();
      c.start().catch(() => {});
    } catch {
      return;
    }
    let last = AppState.currentState;
    const sub = AppState.addEventListener('change', (next) => {
      if (next === last) return;
      const prev = last;
      last = next;
      if (next === 'background') c.onBackground();
      else if (next === 'active' && prev === 'background') c.onForeground().catch(() => {});
    });
    return () => sub.remove();
  }, []);
}

/** A drawing was just saved: remember it for when the trace screen closes. */
export function ratingGoodMoment(): void {
  try {
    rating().onGoodMoment();
  } catch {
    // ignore
  }
}

/** The trace screen closed. If a drawing was saved there, maybe show the OS review sheet. */
export function ratingAfterTrace(): void {
  try {
    const c = rating();
    if (!c.hasGoodMoment()) return;
    setTimeout(() => {
      if (AppState.currentState !== 'active') return;
      c.maybeAsk().catch(() => {});
    }, CALM_DELAY_MS);
  } catch {
    // ignore
  }
}
