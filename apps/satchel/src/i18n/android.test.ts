// The Android English lines (src/i18n/android.ts) only replace real keys, keep their placeholders, and leave no
// Apple product names behind on Android. iOS text is unchanged (makeT without the platform catalogue).
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ANDROID_EN } from './android.ts';
import { makeT, placeholders } from './core.ts';
import { en, type Key } from './en.ts';

test('every Android line replaces an English key with the same placeholders', () => {
  for (const [k, v] of Object.entries(ANDROID_EN)) {
    assert.ok(k in en, `unknown key ${k}`);
    assert.deepEqual(placeholders(v as string), placeholders(en[k as Key]), k);
  }
});

test('no Apple product names in the Android lines that replace them', () => {
  const apple = /App Store|Apple|iCloud|AirDrop|Face ID|Touch ID|iPhone|(from|in|to) Files\b/;
  for (const [k, v] of Object.entries(ANDROID_EN)) assert.doesNotMatch(v as string, apple, k);
  // And every English line that names one has an Android line (or is a code comment-only key).
  for (const [k, v] of Object.entries(en)) {
    if (apple.test(v) && !(k in ANDROID_EN)) assert.fail(`${k} names an Apple product but has no Android line: ${v}`);
  }
});

test('iOS (no platform catalogue) reads exactly the shared English', () => {
  const ios = makeT(null);
  const android = makeT(null, ANDROID_EN);
  assert.equal(ios('access.working'), en['access.working']);
  assert.match(android('access.working'), /Google Play/);
  assert.equal(android('access.title'), en['access.title']);
});
