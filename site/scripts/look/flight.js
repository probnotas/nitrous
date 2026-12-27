// test helper: the camera's flight. Not part of the site
(() => {
  const r = window.__room, paper = (w, h) => { let c = document.getElementById('sheet'); if (!c) { c = document.createElement('canvas'); c.id = 'sheet'; c.style.cssText = 'position:fixed;inset:0;z-index:9999;width:100vw;height:100vh;object-fit:contain;background:#000'; document.body.append(c); } c.style.display = ''; c.width = w; c.height = h; return c; };
  window.ES = [.02, .1, .18, .26, .32, .36, .4, .44, .48, .52, .56, .6, .64, .68, .72, .76, .8, .85, .9, 1];
  // the room at these moments of the flight (0 to 1). room: without anybody in it. sharp: without the motion blur
  window.shots = async (es = ES, { W = 800, cols = 4, room = false, sharp = false } = {}) => { const P = r.people, all = [P.him.group, P.crew.group, P.group.getObjectByName('things'), r.synth.group].filter(Boolean), was = all.map(o => o.visible); if (room) all.forEach(o => { o.visible = false; }); big(1.25);
    const H = Math.round(W * innerHeight / innerWidth), c = document.createElement('canvas'), g = c.getContext('2d', { willReadFrequently: true }); c.width = W * cols; c.height = H * Math.ceil(es.length / cols);
    for (let i = 0; i < es.length; i++) { for (let k = 0; k < 2; k++) { r.now = 5; r.freeze(es[i]); r.frame(1e-4); if (room) all.forEach(o => { o.visible = false; }); } if (sharp) r.R.render(r.scene, r.cam); g.drawImage(r.R.domElement, (i % cols) * W, Math.floor(i / cols) * H, W, H); await pause_(); } r.freeze(null); all.forEach((o, i) => { o.visible = was[i]; }); return c; };
  // shows (a part of) such a sheet: from x, y with width and height, all 0 to 1
  window.see = (c, x = 0, y = 0, w = 1, h = 1) => { const W = Math.min(2560, c.width * w), s = paper(W, W * c.height * h / (c.width * w)); s.getContext('2d').drawImage(c, c.width * x, c.height * y, c.width * w, c.height * h, 0, 0, s.width, s.height); };
  // colours every spot that no picture of the room really shows: floor pink, walls orange, machines blue, speakers green, table red
  window.pink = on => { for (const [n, m] of Object.entries(r.set.parts)) { const M = m.material; M.userData.f ??= M.fragmentShader; M.fragmentShader = on ? M.userData.f.replace('vec3 col=sum.rgb/sum.a;', `vec3 col=sum.a<.06?${{ floor: 'vec3(1.,0.,1.)', shell: 'vec3(1.,.5,0.)', gear: 'vec3(0.,.6,1.)', speakers: 'vec3(0.,.8,0.)', desk: 'vec3(1.,0.,0.)' }[n]}:sum.rgb/sum.a;`) : M.userData.f; M.needsUpdate = true; } };
})();
