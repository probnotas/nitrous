// What moves behind the start page: clips from the album's own videos. They are Apple's 30-second clips, streamed from Apple like the songs ("films" in album.json), with Apple's line and a link to the whole video under them. Nothing of them is kept here.
// They have no sound and they are never in the way: whoever saves data, or whose browser or network won't play them, gets a black page
export function clips(door, films) {
  const page = door.ownerDocument, v = door.querySelector('video'), line = door.querySelector('#courtesy'), name = line.querySelector('span'), link = line.querySelector('a'), left = [...films ?? []]; let i = 0, over = false;
  if (!left.length || navigator.connection?.saveData) return () => {};
  const play = () => { v.classList.remove('on'); v.src = left[i].url ?? left[i].clip; v.play().catch(() => {}); };
  v.onplaying = () => { if (over) return; name.textContent = left[i].t; link.href = left[i].link; line.hidden = false; v.classList.add('on'); };
  v.onended = () => { if (over) return; i = (i + 1) % left.length; play(); };
  // an address can change: ask Apple for the new one, once. If that doesn't help, do without this clip
  v.onerror = async () => {
    const f = left[i]; if (over || !f) return; v.classList.remove('on');
    if (!f.asked) { f.asked = true; try { const r = (await (await fetch('https://itunes.apple.com/lookup?id=' + f.id)).json()).results[0]; if (over) return; if (r?.previewUrl) { f.url = r.previewUrl; return play(); } } catch { /* no network */ } }
    left.splice(i, 1); if (left.length && !over) { i %= left.length; play(); } else line.hidden = true;
  };
  // nobody is looking: nothing has to run
  const look = () => { if (page.hidden) v.pause(); else v.play().catch(() => {}); }; page.addEventListener('visibilitychange', look);
  play();
  return () => { if (over) return; over = true; page.removeEventListener('visibilitychange', look); setTimeout(() => { v.pause(); v.removeAttribute('src'); v.load(); }, 900); };   // the page fades out first
}
