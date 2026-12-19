import { test } from 'node:test';
import assert from 'node:assert/strict';
import { setMapsOs } from './mapLinks.ts';
import { appleMapsPinUrl } from './safecheck.ts';
import { appleMapsAddressUrl } from './staydetails.ts';
import { appleMapsWalkUrl } from './toilets.ts';

test('iOS keeps Apple Maps links; Android gets Google Maps URLs', () => {
  setMapsOs('ios');
  assert.match(appleMapsWalkUrl(35.6, 139.7, 'Shrine'), /^http:\/\/maps\.apple\.com\/\?daddr=/);
  assert.match(appleMapsPinUrl(35.6, 139.7), /^https:\/\/maps\.apple\.com\//);
  setMapsOs('android');
  assert.equal(appleMapsWalkUrl(35.6, 139.7, 'Shrine', { lat: 35.5, lon: 139.6 }), 'https://www.google.com/maps/dir/?api=1&origin=35.500000,139.600000&destination=35.600000,139.700000&travelmode=walking');
  assert.equal(appleMapsPinUrl(35.6, 139.7), 'https://www.google.com/maps/search/?api=1&query=35.600000,139.700000');
  assert.equal(appleMapsAddressUrl({ name: 'Hotel', address: '1-2 Ginza, Tokyo' } as never), 'https://www.google.com/maps/search/?api=1&query=Hotel%2C%201-2%20Ginza%2C%20Tokyo');
  setMapsOs('ios');
});
