// The album and what plays it. A song plays its own file if there is one in public/songs, else Apple's 30-second clip of it, streamed from Apple.
// One clip goes over into the next like in a DJ's set, see mix.js: before one is over the next has long been fetched and laid on the beat.
import album from './album.json';
import own from 'own-songs';   // { track number: file name }, see scripts/songs.mjs
import { Ear } from './ear.js';
import { Beat, SCREEN } from './beat.js';
import { FULL, Nods, levels, plan } from './nods.js';
import { Sound } from './sound.js';
import { Reel } from './reel.js';
import { Strip, bars, hall, leave, nextBeat } from './mix.js';
export { album };
const LATE = .04, REEL = .006;   // seconds. Measured in Chromium: how far what you hear is behind the clock of the audio element, and of a reel, besides the speaker's own delay
const CLIP = 29.95, LEAD = 3.3, RUN = .045, KEEP = 4;   // how long a clip is at least; how long before a change everything has to be ready, seconds; how much of a song is heard before its first beat; how many songs stay unpacked
export const songs = album.songs.map(s => ({ ...s, whole: s.n in own, url: s.n in own ? import.meta.env.BASE_URL + 'songs/' + own[s.n] : s.clip }));
const known = s => !s.whole && s.url === s.clip;   // a clip that was measured

export class Deck {
  // el: the page's audio element. changed: called whenever something about what plays has changed
  constructor(el, changed) {
    this.el = el; this.changed = changed; this.cur = 0; this.playing = this.failed = this.turning = this.stale = false; this.beat = new Beat(); this.ear = new Ear(); this.nods = new Nods(); this.reel = this.due = this.next = null; this.box = new Map(); this.turns = 0; el.onended = () => { if (!this.reel?.on && !this.turning) this.go(1); }; el.onloadedmetadata = () => changed();
    el.onerror = () => { if (el.getAttribute('src')) this.trouble(); };
  }
  get song() { return songs[this.cur]; }
  // what the music comes from right now, and what that goes through
  get from() { return this.reel?.on ? this.reel : this.el; }
  get strip() { return this.reel?.on ? this.reel.strip : this.own; }
  // browsers only allow sound after a click, so the wiring waits for the first one
  wire() { if (this.sound) return; const cx = new (window.AudioContext || window.webkitAudioContext)(), bus = this.bus = cx.createGain(); const s = this.sound = new Sound(cx, bus); this.cx = cx; this.hall = hall(cx, bus); this.own = new Strip(cx, bus, this.hall); cx.createMediaElementSource(this.el).connect(this.own.in); this.an = s.an; this.vol = s.vol; this.data = new Uint8Array(s.an.frequencyBinCount); this.ahead = this.late; setInterval(() => this.tick(), 200); }
  // how far the picture has to stay behind the song's clock, so that both arrive together
  get late() { return Math.min(.5, (this.from === this.el ? LATE : REEL) - SCREEN + (this.cx.outputLatency || 0)); }
  // after the click that starts the opening: gets the first song ready, silently, so that it is there the moment it is wanted. The element too: the click allows it to play later on, and it steps in if the reel doesn't get here in time
  prime() { this.wire(); this.cx.resume(); this.cur = 0; const { el } = this, s = this.song; this.own.shut(); this.vol.gain.value = 1; el.src = s.url; el.play().then(() => { if (!this.playing) { el.pause(); el.currentTime = this.hitAt; } }, () => {}); this.ready = s.url; this.spool(); }
  // the start page is up and waits for its click: the first song can be fetched meanwhile
  fetch() { const { url } = this.song, file = Reel.fetch(url); file.catch(() => {}); this.file = { url, file }; }
  // puts it on a reel
  spool() { const s = this.song, { url } = s, had = this.file?.url === url ? this.file.file : null; this.file = null; this.unpack(s, had?.catch(() => Reel.fetch(url))).then(b => { if (this.playing || this.cur || s.url !== url) return; const r = this.reel = this.load(b, s); r.hit; if (this.due !== null) r.lay(this.due); }, () => {}); }
  // a song, unpacked. The last few are kept, no more, they are big
  unpack(s, file) { const { box } = this, { url } = s, had = box.get(url); if (had) { box.delete(url); box.set(url, had); return had; } const b = (file ?? Reel.fetch(url)).then(f => this.cx.decodeAudioData(f)); b.catch(() => box.delete(url)); box.set(url, b); while (box.size > KEEP) box.delete(box.keys().next().value); return b; }
  load(b, s) { const strip = new Strip(this.cx, this.bus, this.hall), r = new Reel(this.cx, strip.in, b, !s.whole); r.strip = strip; r.ended = () => { if (this.reel === r && r.on && !this.turning) this.go(1); }; return r; }
  // the bang comes at `when`, on the audio clock. The song's first big hit comes with it
  meet(when) { if (this.playing) return; this.due = when; this.reel?.lay(when); }
  // how long before the bang hit() has to be called: the element takes a moment
  get lead() { return this.reel?.node ? 0 : LATE; }
  get hitAt() { return this.reel?.hit ?? (this.song.whole ? 0 : this.song.hit ?? 0); }
  // now. The element runs along without a sound: the keys for music on a keyboard only work for a page that has one playing
  hit() {
    const r = this.reel, s = this.song; this.due = null; if (!r?.node) { this.reel = null; return this.start(true, this.hitAt); }
    r.on = this.playing = true; this.failed = false; this.ahead = this.late; this.tune(s); this.ready = null; this.el.play().catch(() => {}); }
  // from now on it is this song's beat that counts
  tune(s) { const k = known(s); this.beat.fresh(s.bpm, k ? s.beat : null); this.nods.fresh(k && s.feel ? plan(s.feel, s.bpm, bars(s, CLIP)) : null); this.ear.fresh(); this.since = this.cx.currentTime; this.skew = null; }
  // from here on the element plays the song, from the same spot
  over() { const r = this.reel; if (!r) return; this.reel = null; if (r.on && r.node) this.el.currentTime = r.currentTime; r.drop(); r.strip.end(); this.own.open(); if (this.bad) { this.bad = false; this.trouble(); } }
  start(fresh, at) {
    this.wire(); this.cx.resume(); this.speed(1); this.unlay(); this.turns++; this.turning = false; fresh ||= this.stale; this.stale = false; const s = this.song; at ??= known(s) ? Math.max(0, s.beat - .02) : 0; if (fresh) { this.over(); this.own.open(); } if (fresh || !this.el.getAttribute('src')) { if (this.ready !== s.url) this.el.src = s.url; if (Math.abs(this.el.currentTime - at) > .02) this.el.currentTime = at; this.ready = null; this.tune(s); this.speed(1); }
    this.playing = true; this.failed = false; this.vol.gain.cancelScheduledValues(0); this.vol.gain.setTargetAtTime(1, this.cx.currentTime, .02); this.el.play().catch(e => { if (e.name === 'NotAllowedError') { this.playing = false; this.changed(); } });
  }
  // stopping works like the tape machine behind him: it runs down, and the music sinks with it
  stop() { if (!this.playing) return; this.playing = false; this.unlay(); if (this.turning) { this.turning = false; this.turns++; this.stale = true; } const from = performance.now(), LONG = 480; this.vol.gain.cancelScheduledValues(0); this.vol.gain.setTargetAtTime(0, this.cx.currentTime + .20, .085); clearInterval(this.rest); this.rest = setInterval(() => { const x = (performance.now() - from) / LONG; if (x < 1) this.speed((1 - x) ** 1.5); else { this.over(); this.el.pause(); this.speed(1); } }, 16); }
  speed(v) { const el = this.from; if (v === 1) { clearInterval(this.rest); if (el.playbackRate !== 1) el.playbackRate = 1; el.preservesPitch = el.webkitPreservesPitch = true; return; } el.preservesPitch = el.webkitPreservesPitch = false; try { el.playbackRate = Math.max(.0625, v); } catch { /* a browser that can't go this slow just fades */ } }
  toggle() { this.playing ? this.stop() : this.start(this.failed); this.changed(); }
  pick(i) { i = (i + songs.length) % songs.length; if (this.playing && !this.from.paused && !songs[i].whole) return this.turn(i); this.cur = i; this.start(true); this.changed(); }
  go(d) { this.pick(this.cur + d); }

  // Looks after what comes next. A timer calls it, so that it also goes on while nobody looks at the page and no pictures are drawn
  tick() {
    const { cx, el } = this; if (this.next?.when && cx.currentTime >= this.next.when) this.land(); if (this.from === el && !el.paused) { const off = cx.currentTime - el.currentTime; this.skew = this.skew === null || Math.abs(off - this.skew) > .08 ? off : this.skew + (off - this.skew) * .1; }
    const s = this.song; if (!this.playing || this.turning || s.whole || this.next?.when || this.from.paused || cx.currentTime < this.since + 2) return;
    if (!this.next) { const i = (this.cur + 1) % songs.length, to = songs[i], n = this.next = { i }; if (!to.whole) this.unpack(to).then(b => { if (this.next === n) n.reel = this.load(b, to); }, () => {}); }
    const { reel: r, i } = this.next, long = this.from.duration; if (!r || !isFinite(long) || this.skew === null && this.from === el) return;
    const out = leave(s, long), when = this.meets(out), left = when - cx.currentTime; if (left > LEAD || left < .15) return;
    const to = songs[i], way = Math.min(240 / s.bpm, left - .04), strong = known(to) && levels(to.feel ?? '9')[0] === FULL; this.next.strong = strong; this.next.when = when; r.lay(when, known(to) ? to.beat : 0, RUN); this.strip.go(when, way); this.next.quiet = this.sound.rise(when, way, strong ? .05 : .028); }
  // when, on the audio clock, does the song that plays get to a certain spot?
  meets(spot) { return this.from === this.el ? this.skew + spot + LATE - REEL : this.reel.meets(spot); }
  // it is there
  land() { const { i, reel, strong } = this.next, was = this.reel?.on ? this.reel : null; this.next = null; this.turning = false; if (was) { was.drop(); was.strip.end(); } this.own.shut(); this.cur = i; this.reel = reel; reel.on = true; this.failed = false; this.tune(this.song); this.struck = strong; this.el.src = this.song.url; this.el.play().catch(() => {}); this.changed(); }
  // takes back what was planned
  unlay() { const n = this.next; this.next = null; if (!n) return; n.reel?.drop(); n.reel?.strip.end(); n.quiet?.(); if (n.when) this.strip.open(); }
  // somebody picks another song while one is playing. That one goes behind a wall at once, and as soon as the new one is there it takes over on the next beat
  turn(i) {
    this.unlay(); const me = ++this.turns, s = songs[i], { cx } = this, was = this.beat; this.cur = i; this.turning = true; this.failed = false; this.strip.under(); this.changed();
    const on = b => { clearTimeout(late); if (me !== this.turns || !this.playing) return; if (!b) return this.start(true); const r = this.load(b, s), now = this.from.currentTime, known_ = was.first !== null && (this.from !== this.el || this.skew !== null), when = known_ ? Math.max(cx.currentTime + .05, this.meets(nextBeat(now, was.first, was.every / 2, .10))) : cx.currentTime + .08;
      this.next = { i, reel: r, when, strong: known(s) && levels(s.feel ?? '9')[0] === FULL }; r.lay(when, known(s) ? s.beat : 0, RUN); this.strip.go(when, when - cx.currentTime, .6); }, late = setTimeout(() => on(null), 2600); this.unpack(s).then(on, () => on(null)); }

  // a file the browser can't read: back to the clip. And a clip's address can change: ask Apple for the new one, once
  async trouble() {
    if (this.reel?.on) { this.bad = true; return; } const s = this.song, again = () => { if (this.playing) this.start(true); else if (this.due !== null) this.prime(); }; if (s.whole) { s.whole = false; s.url = s.clip; again(); this.changed(); return; }
    if (!s.asked) { s.asked = true; try { const r = (await (await fetch('https://itunes.apple.com/lookup?id=' + s.id)).json()).results[0]; if (r?.previewUrl) { s.url = r.previewUrl; if (this.song === s) again(); return; } } catch { /* no network */ } }
    s.asked = false; if (this.song === s) { this.playing = false; this.failed = true; this.changed(); }
  }
  // seconds played, and seconds in all
  get clock() { const { from } = this, d = from.duration, all = this.song.whole ? this.song.s : 30; return this.el.getAttribute('src') && !this.turning && !this.stale ? [from.currentTime, isFinite(d) ? d : all] : [0, all]; }
  wind(f) { const d = this.from.duration; if (isFinite(d) && !this.turning) { this.unlay(); this.over(); this.el.currentTime = f * d; this.skew = null; this.beat.lost(); } }
  // once per picture: what does it sound like right now? The beat comes from the song's own clock, and that runs ahead of what you hear: a little on the way through the browser, and a lot with wireless headphones.
  // His nod, his knees and the smoke wait for the sound
  listen(dt) {
    if (this.cx) { this.tick(); this.ahead += (this.late - this.ahead) * Math.min(1, dt * 2); } const { ear, from } = this; ear.kick = 0; ear.drop = false;
    if (this.playing && this.an && !from.paused) { this.an.getByteFrequencyData(this.data); this.beat.hear(this.data, dt, from.currentTime - this.ahead); ear.hear(this.an, dt); if (this.struck) { this.struck = false; ear.drop = true; ear.kick = 1; } this.nods.go(dt, this.beat.count, this.beat.every / 2, ear); } return this.beat; }
}
