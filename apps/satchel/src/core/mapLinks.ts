// Which maps app the "directions" and "show on map" links open. iOS keeps Apple Maps links exactly as before.
// Android has no Apple Maps, so the same builders return Google Maps URLs (https, so they open the phone's maps app
// when it handles them, or the browser otherwise, and work for a friend on any phone).
// Set once at startup from React Native's Platform (src/state/app.tsx); pure TypeScript otherwise, so Node tests can
// flip it. Defaults to 'ios' so every existing caller and test keeps its old answer.
export type MapsOs = 'ios' | 'android';

let os: MapsOs = 'ios';
export function setMapsOs(next: string): void {
  os = next === 'android' ? 'android' : 'ios';
}
export const mapsOs = (): MapsOs => os;

const six = (n: number) => n.toFixed(6);

/** Google Maps walking directions (Maps URLs API), from `from` when given, otherwise from where the phone is. */
export function googleWalkUrl(lat: number, lon: number, from?: { lat: number; lon: number }): string {
  const origin = from ? `&origin=${six(from.lat)},${six(from.lon)}` : '';
  return `https://www.google.com/maps/dir/?api=1${origin}&destination=${six(lat)},${six(lon)}&travelmode=walking`;
}

/** Google Maps pin at a position. */
export function googlePinUrl(lat: number, lon: number): string {
  return `https://www.google.com/maps/search/?api=1&query=${six(lat)},${six(lon)}`;
}

/** Google Maps search for an address (by text: works without coordinates), with the place name in front when given. */
export function googleAddressUrl(address: string, name?: string | null): string {
  const q = name?.trim() ? `${name.trim()}, ${address}` : address;
  return `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(q)}`;
}
