// test helper: somebody's walk in single pictures, on an empty floor with a line every 25 cm. Not part of the site
(() => {
  const r = __room, C = r.cam.constructor, S = r.scene;
  // who: 'him' or 'crew'. name: which recording. from: second in it. n pictures, gap seconds apart. off: from where to look, 0 is right in front, 1.57 from the side. at: the second whose direction counts (null: every moment its own)
  window.gait = async (who, name, { from = 3, n = 16, gap = 1 / 12, off = 1.57, cols = 8, W = 200, H = 380, f = 27, d = 4, y = 1, ty = .93, at = null, sc = 1, bare = true } = {}) => {
    const P = r.people, him = who === 'him', body = him ? P.him.body : P.crew.bodies[0], clip = him ? P.him.clips[name] : P.crew.clips[name], hidden = [r.set.group, r.synth.group, r.gas.mesh, P.group.getObjectByName('things'), him ? P.crew.group : P.him.group].filter(Boolean).map(o => [o, o.visible]); hide(); big(1.5);
    const way = t => { const e = clip.sample(Math.min(t + .5, clip.long)), p = [e[88], e[90]], b = clip.sample(Math.max(t - .5, 0)); return Math.atan2(p[0] - b[88], p[1] - b[90]); };
    const c = document.createElement('canvas'); c.width = W * cols * sc; c.height = H * Math.ceil(n / cols) * sc; const g = c.getContext('2d'), out = [];
    for (let i = 0; i < n; i++) {
      const t = from + i * gap;
      if (him) { P.him.trip = { clip, t, pace: 1, hum: 0 }; r.frame(1e-5); }
      else { P.crew.acts.forEach(a => { a.body.busy = false; a.body.fade(0); a.held.forEach(([o]) => { o.visible = false; }); }); P.crew.acts = []; P.crew.next = 99; const s = clip.sample(t); body.put(s); for (const [k, q] of clip.fingers) { const x = s[q], z = s[q + 1]; body.curl(k, f => f === 'index' ? x : z); } body.fade(1); body.root.updateMatrixWorld(true); }
      const s = clip.sample(t), hx = s[88], hz = s[90], A = way(at ?? t), k = new C(f, innerWidth / innerHeight, .05, 60);
      k.position.set(hx + Math.sin(A + off) * d, y, hz + Math.cos(A + off) * d); k.lookAt(hx, ty, hz); k.updateMatrixWorld(true); if (bare) hidden.forEach(([o]) => { o.visible = false; }); r.R.render(S, k); if (bare) hidden.forEach(([o, v]) => { o.visible = v; });
      const el = r.R.domElement, sh = el.height, sw = sh * W / H, X = (i % cols) * W * sc, Y = Math.floor(i / cols) * H * sc; g.drawImage(el, (el.width - sw) / 2, 0, sw, sh, X, Y, W * sc, H * sc);
      // the lines on the floor
      const p = r.cam.position.clone(), dot = (x, z) => { p.set(x, 0, z).project(k); return [X + (.5 + p.x * innerWidth / innerHeight * H / W / 2) * W * sc, Y + (.5 - p.y / 2) * H * sc]; }; g.save(); g.beginPath(); g.rect(X, Y, W * sc, H * sc); g.clip(); g.strokeStyle = 'rgba(0,90,200,.35)'; g.lineWidth = 1; for (let a = -8; a <= 8; a++) { const q = Math.round(hx * 4) / 4 + a * .25, w = Math.round(hz * 4) / 4 + a * .25; for (const [u, v] of [[[q, hz - 1.5], [q, hz + 1.5]], [[hx - 1.5, w], [hx + 1.5, w]]]) { g.beginPath(); g.moveTo(...dot(...u)); g.lineTo(...dot(...v)); g.stroke(); } } g.fillStyle = '#c00'; g.font = '11px sans-serif'; g.fillText(t.toFixed(2), X + 4, Y + 13); g.restore(); out.push(+t.toFixed(2)); if (i % 4 === 3) await pause_();
    }
    if (him) P.him.trip = null; else body.fade(0); return Object.assign(c, { times: out });
  };
})();
