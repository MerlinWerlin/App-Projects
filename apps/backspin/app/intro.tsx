// First-launch how-to: three cards, then a plain-words microphone screen before iOS asks.
// App Review 5.1.1(iv): the microphone screen has one button, Continue, which always goes straight to the iOS
// prompt. No skip or close before the request. Only after a refusal does it offer Open Settings and a way on.
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';
import { Platform, Settings, View } from 'react-native';
import { micPermission, requestMic } from '../src/native/audio.ts';
import { openSettings } from '../src/native/device.ts';
import { useApp } from '../src/state/app.tsx';
import { Button, Disc, Enter, Icon, Mirrored, Screen, T } from '../src/ui/kit.tsx';
import { SP } from '../src/ui/theme.ts';

export default function Intro() {
  const { t, theme, setPref } = useApp();
  const router = useRouter();
  // Simulator captures only (launch argument, app/_layout.tsx): ?step=mic opens on the microphone screen.
  const { step } = useLocalSearchParams<{ step?: string }>();
  const capture = Platform.OS === 'ios' && typeof Settings.get('backspinCaptureRoute') === 'string';
  const [i, setI] = useState(capture && step === 'mic' ? 3 : 0);
  const [denied, setDenied] = useState(false);
  const cards = [
    { k: 'intro.1', spin: 1 as const },
    { k: 'intro.2', spin: -1 as const },
    { k: 'intro.3', spin: 1 as const },
  ];
  const done = () => {
    setPref('introSeen', true);
    router.back();
  };
  const askMic = async () => {
    const r = await requestMic();
    if (r === 'granted') done();
    else setDenied(true);
  };
  // Leaving the cards: skip the microphone screen if iOS already has an answer (replaying the how-to later).
  const toMic = async () => {
    const now = await micPermission();
    if (now === 'granted') return done();
    if (now === 'denied') setDenied(true);
    setI(cards.length);
  };

  if (i >= cards.length) {
    return (
      <Screen scroll={false}>
        <View style={{ flex: 1, justifyContent: 'center' }}>
          {/* The app's own record button, so the permission screen shows the thing it is asking for. */}
          <View style={{ width: 120, height: 120, borderRadius: 60, backgroundColor: theme.rec, alignSelf: 'center', alignItems: 'center', justifyContent: 'center' }}>
            <Icon name="mic" size={44} color={theme.recInk} stroke={2.4} />
          </View>
          <T kind="hero" center style={{ marginTop: SP(8) }}>
            {t('mic.title')}
          </T>
          <T color={theme.sub} center style={{ marginTop: SP(3) }}>
            {denied ? t('mic.denied') : t('mic.body')}
          </T>
          <Button title={denied ? t('mic.openSettings') : t('mic.allow')} style={{ marginTop: SP(8) }} onPress={denied ? openSettings : askMic} />
          {/* After a refusal only: carry on into the app (iOS has already asked; nothing re-prompts). */}
          {denied ? <Button kind="ghost" small title={t('mic.allow')} style={{ marginTop: SP(3) }} onPress={done} /> : null}
        </View>
      </Screen>
    );
  }
  const c = cards[i];
  return (
    <Screen scroll={false}>
      <View style={{ flex: 1, justifyContent: 'center' }}>
        <Disc size={200} spin={c.spin} />
        <Enter key={i}>
        <T kind="hero" center style={{ marginTop: SP(10) }}>
          {t(`${c.k}.title` as 'intro.1.title')}
        </T>
        {/* The backwards card says its own title backwards, in the backwards ink. */}
        {c.spin < 0 ? (
          <View accessibilityElementsHidden importantForAccessibility="no-hide-descendants">
            <Mirrored kind="hero" style={{ textAlign: 'center' }}>
              {t(`${c.k}.title` as 'intro.1.title')}
            </Mirrored>
          </View>
        ) : null}
        </Enter>
        <T color={theme.sub} center style={{ marginTop: SP(3), fontSize: 18, lineHeight: 26 }}>
          {t(`${c.k}.body` as 'intro.1.body')}
        </T>
        {/* Page dots under the copy, where iOS puts them (not a counter above the title). */}
        <View style={{ flexDirection: 'row', justifyContent: 'center', gap: SP(2), marginTop: SP(8) }} accessible accessibilityLabel={`${i + 1} / 3`}>
          {cards.map((_, k) => (
            <View key={k} style={{ width: k === i ? 20 : 8, height: 8, borderRadius: 4, backgroundColor: k === i ? theme.ink : theme.line }} />
          ))}
        </View>
      </View>
      <Button title={i === 2 ? t('intro.start') : t('intro.next')} onPress={() => (i === 2 ? toMic() : setI(i + 1))} />
      <Button kind="ghost" small title={t('intro.skip')} style={{ marginTop: SP(3) }} onPress={toMic} />
    </Screen>
  );
}
