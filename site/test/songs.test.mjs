import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { match } from '../scripts/songs.mjs';
const { songs } = JSON.parse(readFileSync(new URL('../src/album.json', import.meta.url))), only = f => +(Object.keys(match([f], songs))[0] ?? 0);

test('every title is found, however the file is named', () => {
  for (const s of songs) {
    const n = String(s.n).padStart(2, '0'), bare = s.t.normalize('NFD').replace(/[\u0300-\u036f]/g, '');
    for (const f of [`${n} ${s.t}.mp3`, `${s.t}.wav`, `1-${n} ${s.t}.m4a`, `Don Toliver - ${s.t} (feat. Someone).flac`, `NITROUS/${n}. ${bare.toUpperCase().replace(/[?$]/g, '_')}.M4A`, `DT_NITROUS_${n}_${bare.replace(/\W/g, '')}_MASTER_24b.wav`])
      assert.equal(only(f), s.n, f);
  }
});
test('a number is enough, and a number in a title is not a track number', () => {
  assert.equal(only('07.mp3'), 7); assert.equal(only('7 - donchela.mp3'), 7); assert.equal(only('1-16 last one.m4a'), 16); assert.equal(only('2 MUCH $.mp3'), 11); assert.equal(only('13 Company.mp3'), 13);
});
test('other files are left alone', () => {
  for (const f of ['README.txt', '._05 MSG.mp3', '.DS_Store', '05 MSG.m4p', '100 Million.mp3', '2026 demo.mp3', '17 bonus.mp3', 'cover.jpg']) assert.equal(only(f), 0, f);
});
test('the song itself wins over its other versions', () => {
  assert.deepEqual(match(['05 MSG (Clean).wav', '05 MSG (Instrumental).wav', '05 MSG.wav'], songs), { 5: '05 MSG.wav' });
});
