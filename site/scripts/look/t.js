// test helper: a pretend song, frames by hand, sheets of pictures. Not part of the site
(() => {
  const r = window.__room; r.R.setAnimationLoop(null); const { port1, port2 } = new MessageChannel(); let wake; port1.onmessage = () => { const w = wake; wake = null; w?.(); }; window.pause_ = () => new Promise(q => { wake = q; port2.postMessage(0); });   // a hidden window slows its timers down, but not this
  window.T = { t: 0, bpm: 120, ear: { low: 0, mid: 0, high: 0, full: .8, kick: 0, drop: false }, on: 0, play: false, beats: 0 };
  const mine = { note: i => i >= 0 && (i % 4 === 0) ? [9, 0, 2, 4, 7][((i >> 1) * 3 + (i >> 5)) % 5] : -1, root: b => [9, 5, 0, 7][((b % 4) + 4) % 4] };
  r.fake = dt => { const T = window.T, was = T.beats; T.on += ((T.play ? 1 : 0) - T.on) * Math.min(1, dt * 2.5); if (T.play) T.beats += dt * T.bpm / 60; const e = T.ear; e.kick = 0; e.drop = false;
    if (T.play && Math.floor(T.beats) !== Math.floor(was)) { e.kick = .9; if (T.dropNext) { e.drop = true; T.dropNext = false; } } const ph = T.beats % 1; e.low = T.play ? Math.exp(-ph * 2.2) : 0; e.mid = T.play ? .55 + .35 * Math.sin(T.beats * .8) : 0; e.high = .3; return { on: T.on, level: e.low, playing: T.play, ear: e, bpm: T.bpm, swing: T.beats / 2, beats: T.beats, ...mine }; };
  window.run = async s => { const n = Math.round(s * 60); for (let i = 0; i < n; i++) { r.frame(1 / 60); if (i % 12 === 0) await pause_(); } return [r.k, r.show.down, r.show.night]; };
  window.sheet = async (cols, rows, gap, W = 1240) => { let c = document.getElementById('sheet'); if (!c) { c = document.createElement('canvas'); c.id = 'sheet'; c.style.cssText = 'position:fixed;inset:0;z-index:9999;width:100vw;height:100vh;object-fit:contain;background:#000'; document.body.append(c); } c.style.display = ''; const a = innerWidth / innerHeight, w = Math.floor(W / cols), h = Math.floor(w / a); c.width = w * cols; c.height = h * rows; const g = c.getContext('2d');
    for (let i = 0; i < cols * rows; i++) { const n = Math.round(gap * 60); for (let j = 0; j < n; j++) { r.frame(1 / 60); if (j === n - 1) g.drawImage(r.R.domElement, (i % cols) * w, Math.floor(i / cols) * h, w, h); if (j % 12 === 0) await pause_(); } } return [c.width, c.height]; };
  window.hide = () => { const c = document.getElementById('sheet'); if (c) c.style.display = 'none'; };
  window.ready_ = true;
})();
