// A round from anywhere: quick play, a pack line, freestyle, the daily, or challenge-a-friend.
import { Stack, useLocalSearchParams, useRouter } from 'expo-router';
import { useEffect, useMemo, useState } from 'react';
import { Platform, Settings } from 'react-native';
import { canSaveMore, dailyShareText, dayKey, FREE_SAVES, findLine, liveStreak, randomLine } from '../src/core/game.ts';
import { PACKS } from '../src/content/index.ts';
import type { Key } from '../src/i18n/en.ts';
import { shareText } from '../src/native/device.ts';
import { clearScratch, saveTakeFiles } from '../src/native/files.ts';
import { useApp } from '../src/state/app.tsx';
import { rating } from '../src/state/rating.ts';
import { Button, Screen } from '../src/ui/kit.tsx';
import { OutOfGoes } from '../src/ui/OutOfGoes.tsx';
import { RoundEngine, type RoundResult } from '../src/ui/RoundEngine.tsx';
import { SP } from '../src/ui/theme.ts';

export default function Round() {
  const { mode = 'quick', line: lineId, seed: seedParam, preview: previewParam } = useLocalSearchParams<{ mode?: string; line?: string; seed?: string; preview?: string }>();
  // Design captures may open a round on a later step with sample takes, but only when launched with the capture
  // argument (app/_layout.tsx); a normal link with ?preview= is ignored.
  const capture = Platform.OS === 'ios' && typeof Settings.get('backspinCaptureRoute') === 'string';
  const preview = capture && (previewParam === 'listen' || previewParam === 'copy' || previewParam === 'reveal') ? previewParam : undefined;
  const { t, plus, takes, addTake, recordRound, stats } = useApp();
  const router = useRouter();
  const [seed, setSeed] = useState(Number(seedParam) || Date.now());
  const [key, setKey] = useState(0);
  const [saved, setSaved] = useState<string | null>(null);
  const [result, setResult] = useState<RoundResult | null>(null);
  const today = dayKey(new Date());

  useEffect(() => () => void clearScratch(), []);

  const pick = useMemo(() => {
    if (mode === 'free') return null;
    if (lineId) {
      const f = findLine(PACKS, lineId);
      if (f) return { pack: f.pack.id, line: f.line, locked: !plus && f.pack.free !== true && !(typeof f.pack.free === 'number' && f.index < f.pack.free) && mode !== 'daily' };
    }
    const r = randomLine(PACKS, plus, seed);
    return r ? { ...r, locked: false } : null;
  }, [mode, lineId, seed, plus]);

  // Out of free goes (and not bought): the round can't start; a finished round's reveal stays on screen.
  if ((!plus && !result) || pick?.locked) {
    return (
      <Screen header>
        <OutOfGoes />
      </Screen>
    );
  }

  const heading =
    mode === 'daily' ? t('round.daily') : mode === 'free' ? t('round.freestyle') : mode === 'friend' ? t('home.friend') : pick ? t(`pack.${pick.pack}` as Key) : '';

  const onScored = (r: RoundResult) => {
    setResult(r);
    setSaved(null);
    const { newBest } = recordRound(r.score.score, mode === 'daily' ? today : undefined);
    if (newBest) setSaved(t('round.newBest'));
    // A good solo score sets up the rating ask, which only happens later, back on Home (src/core/rating.ts).
    rating.onRoundScored(r.score.score, false);
  };

  const onSave = async (r: RoundResult) => {
    if (!canSaveMore(takes.length, plus)) return setSaved(t('round.saveLimit', { n: FREE_SAVES }));
    const id = `${Date.now().toString(36)}`;
    try {
      const files = await saveTakeFiles(id, r.originalUri, r.copyUri);
      addTake({ id, at: Date.now(), line: pick?.line.t ?? t('round.freestyle'), pack: pick?.pack ?? null, score: r.score.score, ...files });
      setSaved(t('round.saved'));
    } catch (e) {
      setSaved(t('share.error', { detail: e instanceof Error ? e.message : String(e) }));
    }
  };

  return (
    <Screen header>
      {/* Where this line came from (pack, daily, freestyle) is the navigation title, not a label over the step. */}
      <Stack.Screen options={{ title: heading }} />
      <RoundEngine
        key={key}
        preview={preview}
        line={pick?.line.t ?? null}
        note={pick?.pack === 'songs' || pick?.pack === 'aussie' ? pick.line.n : undefined}
        heading=""
        friend={mode === 'friend'}
        onScored={onScored}
        onSave={onSave}
        saveDisabled={!result}
        savedNote={saved}
        onNext={
          mode === 'daily'
            ? undefined
            : () => {
                setSeed((s) => s + 1);
                setResult(null);
                setSaved(null);
                setKey((k) => k + 1);
              }
        }
        nextLabel={mode === 'free' ? t('round.again') : t('round.next')}
        onShareResult={mode === 'daily' ? (score) => shareText(dailyShareText(today, score, Math.max(1, liveStreak(stats.streak, today)))) : undefined}
      />
      {mode === 'daily' ? <Button kind="ghost" small title={t('common.done')} style={{ marginTop: SP(4) }} onPress={() => router.back()} /> : null}
    </Screen>
  );
}
