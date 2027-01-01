import { AtkinsonHyperlegible_400Regular, AtkinsonHyperlegible_700Bold } from '@expo-google-fonts/atkinson-hyperlegible';
import { useFonts } from 'expo-font';
import { Stack } from 'expo-router';
import * as ScreenOrientation from 'expo-screen-orientation';
import * as SplashScreen from 'expo-splash-screen';
import { useEffect, useState } from 'react';
import { GestureHandlerRootView } from 'react-native-gesture-handler';
import { useReducedMotion } from 'react-native-reanimated';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { t } from '../src/i18n';
import { AppStateProvider, useApp } from '../src/state/AppState';
import { startRatingTracking } from '../src/state/rating';
import { FONT, PROMPTER } from '../src/theme/theme';
import { LaunchIntro } from '../src/ui/LaunchIntro';

SplashScreen.preventAutoHideAsync().catch(() => undefined);
try {
  SplashScreen.setOptions?.({ duration: 300, fade: true });
} catch {
  /* older splash module */
}

export default function RootLayout() {
  // Counts app opens for the polite rating request (src/core/ratingPolicy.ts). Never shows anything itself.
  useEffect(() => startRatingTracking(), []);
  const [fontsLoaded, fontError] = useFonts({
    AtkinsonHyperlegible_400Regular,
    AtkinsonHyperlegible_700Bold,
  });
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <SafeAreaProvider>
        <AppStateProvider>
          <Shell fontsReady={fontsLoaded || !!fontError} />
        </AppStateProvider>
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}

/**
 * Starter-standard "no index flash": the splash stays until scripts, prefs and fonts are loaded and
 * nothing renders behind it until then (2.5 s safety net: never an endless splash; system fonts until loaded).
 */
function Shell({ fontsReady }: { fontsReady: boolean }) {
  const { loaded, theme, reduceMotion, prefs, can } = useApp();
  const [timedOut, setTimedOut] = useState(false);
  const [introDone, setIntroDone] = useState(false);
  // Read synchronously at startup, so the intro never flashes before the async Reduce Motion check lands.
  const sysReducedNow = useReducedMotion();
  const skipIntro = reduceMotion || (prefs.reduceMotion === 'system' && sysReducedNow);
  const ready = loaded && (fontsReady || timedOut);
  useEffect(() => {
    if (ready) SplashScreen.hideAsync().catch(() => undefined);
  }, [ready]);
  // Portrait app; only the prompter unlocks landscape.
  useEffect(() => {
    ScreenOrientation.lockAsync(ScreenOrientation.OrientationLock.PORTRAIT_UP).catch(() => undefined);
  }, []);
  useEffect(() => {
    const id = setTimeout(() => {
      setTimedOut(true);
      SplashScreen.hideAsync().catch(() => undefined);
    }, 2500);
    return () => clearTimeout(id);
  }, []);
  if (!ready) return null;
  const header = {
    headerShown: true,
    headerStyle: { backgroundColor: theme.ground },
    headerTintColor: theme.ink,
    headerTitleStyle: { color: theme.ink, fontSize: 17, fontFamily: FONT.scriptBold },
    headerShadowVisible: false,
    headerBackButtonDisplayMode: 'minimal',
  } as const;
  return (
    <>
      <Stack
        screenOptions={{
          headerShown: false,
          contentStyle: { backgroundColor: theme.ground },
          // Per-screen status bar (Info.plist opts into view-controller-based appearance), so the in-app
          // theme override and the always-dark stage screens each get readable content.
          statusBarStyle: theme.dark ? 'light' : 'dark',
          animation: reduceMotion ? 'fade' : 'default',
        }}
      >
        <Stack.Screen
          name="index"
          options={{ ...header, title: t('library.title'), headerLargeTitle: true, headerLargeTitleShadowVisible: false, headerLargeTitleStyle: { fontFamily: FONT.scriptBold, color: theme.ink } }}
        />
        <Stack.Screen name="edit/[id]" options={{ ...header, title: '' }} />
        <Stack.Screen
          name="prompt/[id]"
          options={{ presentation: 'fullScreenModal', animation: reduceMotion ? 'fade' : 'fade_from_bottom', statusBarHidden: true, statusBarStyle: can('colors') && PROMPTER[prefs.colors] === PROMPTER.paper ? 'dark' : 'light' }}
        />
        <Stack.Screen name="record/[id]" options={{ presentation: 'fullScreenModal', animation: reduceMotion ? 'fade' : 'fade_from_bottom', statusBarHidden: true, statusBarStyle: 'light' }} />
        <Stack.Screen name="settings" options={{ ...header, title: t('settings.title') }} />
        <Stack.Screen name="access-code" options={{ ...header, title: t('access.title') }} />
        {/* The paywall opens on a full-bleed sign band with its own close button. */}
        <Stack.Screen name="plus" options={{ presentation: 'modal', title: t('plus.title') }} />
      </Stack>
      {!introDone && !skipIntro ? <LaunchIntro onDone={() => setIntroDone(true)} /> : null}
    </>
  );
}
