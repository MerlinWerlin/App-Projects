// Google Play overlay for Satchel, the same shape Linework and Cue ship (apps/linework/ops/play-variant.cjs,
// apps/cue/ops/play-variant.cjs). Self-contained so a build page can import it without monorepo files.
// Only the explicit Play profiles in eas.json (PLAY_VARIANT=preview|production) turn it on; with no PLAY_VARIANT the
// config comes back unchanged, so the iOS / TestFlight / App Store builds are exactly as before.
//
// - preview: a side-by-side test install ("Satchel Play Test", package .playtest, its own URL scheme).
// - production: package com.jared797.satchel, versionCode from SATCHEL_VERSION_CODE or android.versionCode.
// - Maps: react-native-maps on Android draws with the Google Maps SDK, which needs an API key. Pass it as the EAS
//   environment variable SATCHEL_ANDROID_MAPS_KEY (never in git). Without it the build still works: extra.androidMaps
//   stays false and every map screen shows its plain list of places instead (src/native/maps.tsx).
// - Permissions: the photo picker, document picker and contact typing need no broad storage, media or contacts
//   access, and nothing records audio or runs in the background, so those permissions are blocked outright.
module.exports = function withPlayVariant(config, env = process.env) {
  const variant = env.PLAY_VARIANT;
  if (!variant) return config;
  if (!['preview', 'production'].includes(variant)) throw new Error('Unknown PLAY_VARIANT: ' + variant);
  if (env.EAS_BUILD_PLATFORM && env.EAS_BUILD_PLATFORM !== 'android') {
    throw new Error('Play profiles are Android-only. Use the existing iOS profile.');
  }
  if (!config.android || !config.android.package) throw new Error('An explicit Android package is required.');
  const preview = variant === 'preview';
  const versionCode = !preview && env.SATCHEL_VERSION_CODE ? Number(env.SATCHEL_VERSION_CODE) : config.android.versionCode || 1;
  if (!Number.isSafeInteger(versionCode) || versionCode < 1 || versionCode > 2100000000) {
    throw new Error('Invalid Play versionCode');
  }
  const mapsKey = typeof env.SATCHEL_ANDROID_MAPS_KEY === 'string' ? env.SATCHEL_ANDROID_MAPS_KEY.trim() : '';
  const androidConfig = { ...(config.android.config || {}) };
  if (mapsKey) androidConfig.googleMaps = { ...(androidConfig.googleMaps || {}), apiKey: mapsKey };
  return {
    ...config,
    name: config.name + (preview ? ' Play Test' : ''),
    scheme: preview ? String(config.scheme || config.slug) + '-play-test' : config.scheme,
    platforms: ['android'],
    android: {
      ...config.android,
      package: config.android.package + (preview ? '.playtest' : ''),
      versionCode,
      config: androidConfig,
      blockedPermissions: [...new Set([
        ...(config.android.blockedPermissions || []),
        'android.permission.ACCESS_BACKGROUND_LOCATION',
        'android.permission.READ_EXTERNAL_STORAGE',
        'android.permission.WRITE_EXTERNAL_STORAGE',
        'android.permission.READ_MEDIA_IMAGES',
        'android.permission.READ_MEDIA_VIDEO',
        'android.permission.READ_MEDIA_AUDIO',
        'android.permission.READ_MEDIA_VISUAL_USER_SELECTED',
        'android.permission.ACCESS_MEDIA_LOCATION',
        'android.permission.READ_CONTACTS',
        'android.permission.WRITE_CONTACTS',
        'android.permission.RECORD_AUDIO',
        'android.permission.SYSTEM_ALERT_WINDOW',
        // expo-brightness asks for this to change the system brightness; Satchel only brightens its own window.
        'android.permission.WRITE_SETTINGS',
      ])],
    },
    extra: { ...(config.extra || {}), playVariant: variant, androidMaps: !!mapsKey },
  };
};
