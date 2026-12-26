// Tiny translation core: t(key, vars) with {placeholder} filling, English fallback, locale matching.
import { en, type Key } from './en.ts';

export type Catalog = Partial<Record<Key, string>>;
export const SUPPORTED = ['en', 'es', 'fr', 'de', 'ja'] as const;
export type Lang = (typeof SUPPORTED)[number];
export const LANG_NAMES: Record<Lang, string> = { en: 'English', es: 'Español', fr: 'Français', de: 'Deutsch', ja: '日本語' };

/** Picks our language for the phone's preferred languages (BCP-47 tags), falling back to English. */
export function matchLang(tags: string[]): Lang {
  for (const t of tags) {
    const base = t.toLowerCase().split(/[-_]/)[0] as Lang;
    if ((SUPPORTED as readonly string[]).includes(base)) return base;
  }
  return 'en';
}

export function fill(s: string, vars?: Record<string, string | number>): string {
  if (!vars) return s;
  return s.replace(/\{(\w+)\}/g, (m, k: string) => (k in vars ? String(vars[k]) : m));
}

export type T = (key: Key, vars?: Record<string, string | number>) => string;

/**
 * `platform` holds the few English lines that differ on Android (src/i18n/android.ts: Google Play instead of the
 * App Store, the phone's maps app instead of Apple Maps, fingerprint / face / screen lock instead of Face ID).
 * A translated catalogue still wins; null on iOS, so iOS text is unchanged.
 */
export function makeT(catalog: Catalog | null, platform: Catalog | null = null): T {
  return (key, vars) => fill(catalog?.[key] ?? platform?.[key] ?? en[key] ?? key, vars);
}

/** Placeholder names in a string, sorted (tests compare translations against English). */
export const placeholders = (s: string) => (s.match(/\{(\w+)\}/g) ?? []).sort();
