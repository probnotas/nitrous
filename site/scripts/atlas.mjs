// Turns ../room.png into public/room.spz with World Labs Atlas. Server-side only.
//
//   node scripts/atlas.mjs status              what has run so far (free, no key needed)
//   node scripts/atlas.mjs upload              store room.png in your Atlas project
//   node scripts/atlas.mjs pose    --paid-ok   camera + depth for room.png
//   node scripts/atlas.mjs views   --paid-ok   new angles, from atlas/cameras.json
//   node scripts/atlas.mjs draft   --paid-ok   draft splat, $0.50
//   node scripts/atlas.mjs refined --paid-ok   final splat, $5.00 -> public/room.spz
//   node scripts/atlas.mjs image mf-doom --paid-ok   two still images from atlas/mf-doom.txt
//
// Paying twice is prevented like this: the exact request and its idempotency key are saved
// before anything is sent. Running a command again resumes the saved job. Only
// --new-attempt starts a second job, and only after the first one has failed.
import { readFile, writeFile, rename, mkdir, stat } from 'node:fs/promises';
import { createHash, randomUUID } from 'node:crypto';
import { gunzipSync } from 'node:zlib';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const SITE = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIR = process.env.ATLAS_DIR || path.join(SITE, 'atlas');
const PUBLIC = process.env.ATLAS_PUBLIC || path.join(SITE, 'public');
const IMAGE = path.resolve(SITE, '..', 'room.png');
const STATE = path.join(DIR, 'state.json');
const POLL_MS = +process.env.ATLAS_POLL_MS || 5000;
const PROMPT = 'Bright white music laboratory, static empty room, realistic materials, no people.';

// The key is only ever sent to these hosts (127.0.0.1 is the fake server used by the tests).
const BASE = process.env.ATLAS_BASE || 'https://api.atlas.worldlabs.ai/api/v2';
const host = new URL(BASE);
if (!((host.protocol === 'https:' && ['api.atlas.worldlabs.ai', 'api.atlas-beta.worldlabs.ai'].includes(host.hostname)) || host.hostname === '127.0.0.1')) {
  console.error('ATLAS_BASE is not an Atlas address.'); process.exit(1);
}

class Stop extends Error {}
let key = '';
const hide = s => (key ? String(s).split(key).join('[key hidden]') : String(s));
const say = s => console.log(hide(s));
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function loadKey() {
  let v = process.env.WLT_API_KEY;
  if (!v) {
    const text = await readFile(path.resolve(SITE, '..', '.env'), 'utf8').catch(() => '');
    v = text.match(/^\s*(?:export\s+)?WLT_API_KEY\s*=\s*(.*?)\s*$/m)?.[1]?.replace(/^(['"])(.*)\1$/, '$2');
  }
  if (!v) throw new Stop('No WLT_API_KEY found. Add it to music-room/.env first.');
  key = v;
}

/* ---------- saved state ---------- */
const load = async () => JSON.parse(await readFile(STATE, 'utf8').catch(e => { if (e.code === 'ENOENT') return '{"assets":{},"jobs":{},"history":[]}'; throw e; }));
async function save(state) {
  await mkdir(DIR, { recursive: true });
  await writeFile(STATE + '.tmp', JSON.stringify(state, null, 2) + '\n', { flush: true });
  await rename(STATE + '.tmp', STATE);
}

/* ---------- HTTP ---------- */
async function send(method, route, body, headers = {}) {
  const res = await fetch(BASE + route, {
    method, signal: AbortSignal.timeout(60_000),
    headers: { 'WLT-Api-Key': key, ...(body ? { 'Content-Type': 'application/json' } : {}), ...headers },
    body: body ? JSON.stringify(body) : undefined,
  });
  const text = await res.text();
  let json; try { json = JSON.parse(text); } catch { json = null; }
  return { status: res.status, ok: res.ok, json, text, retryAfter: +res.headers.get('retry-after') || 0 };
}
const why = r => `HTTP ${r.status}${r.json?.code ? ' ' + r.json.code : ''}: ${JSON.stringify(r.json?.detail ?? r.text).slice(0, 600)}`;

// For free requests only (reads, download links). Never used to submit a task.
async function free(method, route, body) {
  for (let i = 0; ; i++) {
    let r, err;
    try { r = await send(method, route, body); } catch (e) { err = e; }
    if (r?.ok) return r.json;
    if (r && r.status !== 429 && r.status < 500) throw new Stop(why(r));
    if (i >= 5) throw new Stop(`Atlas is not answering (${r ? why(r) : err.message}). Nothing is lost: run the same command again.`);
    await sleep(Math.max((r?.retryAfter || 0) * 1000, Math.min(POLL_MS * 2 ** i, 30_000)) * (1 + Math.random() * .2));
  }
}

async function download(assetId, file) {
  if (await stat(file).catch(() => null)) return file;
  const { readUrl } = await free('POST', `/assets/${assetId}:createReadUrl`);
  const res = await fetch(readUrl); // signed link: the key is not sent
  if (!res.ok) throw new Stop(`Download failed with HTTP ${res.status}. Run the same command again; the job is not re-run.`);
  await mkdir(path.dirname(file), { recursive: true });
  await writeFile(file + '.part', Buffer.from(await res.arrayBuffer()));
  await rename(file + '.part', file);
  return file;
}

/* ---------- one paid job ---------- */
async function job(name, task, makeRequest, flags) {
  const state = await load();
  let j = state.jobs[name];

  if (j?.status === 'failed') {
    if (!flags.has('--new-attempt')) throw new Stop(`${name} failed earlier: ${j.error}\nIt will not be sent again unless you add --new-attempt --paid-ok.`);
    state.history.push({ name, ...j }); delete state.jobs[name]; j = undefined;
  }
  if (!j?.operationId) {
    const request = await makeRequest(state);
    const hash = createHash('sha256').update(JSON.stringify(request)).digest('hex');
    if (j?.status === 'sending' && j.hash !== hash) throw new Stop(`${name} may already have been accepted with a different request. Check your Atlas operations page before changing it.`);
    if (!flags.has('--paid-ok')) throw new Stop(`${name} is a paid call (${task}). Nothing was sent. Add --paid-ok once it has been approved.`);
    if (!j || j.hash !== hash) j = { task, idempotencyKey: `music-room-${name}-${randomUUID()}`, hash, request };
    j.status = 'sending'; state.jobs[name] = j; await save(state);

    let r;
    try { r = await send('POST', `/tasks:${task}`, j.request, { 'Idempotency-Key': j.idempotencyKey }); }
    catch (e) { throw new Stop(`No answer to the ${name} request (${e.message}). It may have been accepted. Running the same command again asks for that same job, not a second one.`); }
    if (r.status >= 500) throw new Stop(`${why(r)}\nThe ${name} request may have been accepted. Running the same command again asks for that same job, not a second one.`);
    if (!r.ok || !r.json?.id) { j.status = 'rejected'; await save(state); throw new Stop(`Atlas refused ${name}, so no job started. ${why(r)}`); }
    j.operationId = r.json.id; j.status = 'running'; j.startedAt = new Date().toISOString(); await save(state);
    say(`${name}: started, operation ${j.operationId}`);
  } else say(`${name}: using the saved operation ${j.operationId}`);

  if (j.status === 'running') {
    const until = Date.now() + 50 * 60_000;
    for (let i = 0; ; i++) {
      const op = await free('GET', `/operations/${j.operationId}`);
      if (op.done) {
        j.finishedAt = new Date().toISOString();
        if (op.error) {
          j.status = 'failed'; j.error = `${op.error.message} (${op.error.details?.find(d => d.reason)?.reason ?? op.error.code})`;
          await save(state); throw new Stop(`${name} failed: ${j.error}`);
        }
        j.status = 'done'; j.response = clean(op.response); await save(state); break;
      }
      if (Date.now() > until) throw new Stop(`${name} is still running. Run the same command later to pick it up.`);
      await sleep(Math.min(POLL_MS * 1.3 ** Math.min(i, 5), 20_000));
    }
    say(`${name}: done`);
  }
  return j.response;
}
// Signed links expire and count as secrets, so only IDs, cameras and text are kept.
const clean = v => Array.isArray(v) ? v.map(clean) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).filter(([k]) => k !== 'url' && k !== 'base64').map(([k, x]) => [k, clean(x)])) : v;
const posed = f => ({ imageAsset: { assetId: f.imageAsset.assetId }, depth: { depthAsset: { assetId: f.depth.depthAsset.assetId } }, camera: f.camera });
const need = (state, name) => { const r = state.jobs[name]?.response; if (!r) throw new Stop(`Run "${name}" first.`); return r; };

async function fetchFrames(name, frames) {
  for (const [i, f] of frames.entries()) {
    const base = path.join(DIR, 'downloads', `${name}-${String(i).padStart(2, '0')}`);
    await download(f.imageAsset.assetId, base + (name === 'pose' ? '.png' : '.jpg'));
    if (f.depth?.depthAsset) await download(f.depth.depthAsset.assetId, base + '.exr');
  }
  say(`${name}: ${frames.length} view(s) saved in atlas/downloads`);
}
function spzVersion(b) {
  if (b[0] === 0x1f && b[1] === 0x8b) b = gunzipSync(b);
  return b.toString('latin1', 0, 4) === 'NGSP' ? b.readUInt32LE(4) : null;
}

async function store(name, file) {
  const state = await load(), bytes = await readFile(file), sha256 = createHash('sha256').update(bytes).digest('hex');
  if (state.assets[name]?.sha256 === sha256) return say(`upload: ${name} already stored as ${state.assets[name].id}`);
  const r = await send('POST', '/assets', { asset: { displayName: path.basename(file), base64: bytes.toString('base64') } });
  if (!r.ok || !r.json?.id) throw new Stop(`Upload refused. ${why(r)}`);
  state.assets[name] = { id: r.json.id, sha256 }; await save(state);
  say(`upload: ${name} stored as ${r.json.id}`);
}

/* ---------- commands ---------- */
const commands = {
  async status() {
    const s = await load();
    say(`room.png upload: ${s.assets.room?.id ?? 'not done'}`);
    for (const n of new Set(['pose', 'views', 'draft', 'refined', ...Object.keys(s.jobs)])) say(`${n}: ${s.jobs[n] ? `${s.jobs[n].status} ${s.jobs[n].operationId ?? ''}` : 'not run'}`);
  },
  upload: () => store('room', IMAGE),
  // Repaints only the masked parts of a picture. See scripts/restore.mjs for the crop and mask.
  async restore(flags) {
    const dir = path.join(DIR, 'restore');
    if (!(await load()).jobs.restore && flags.has('--paid-ok')) for (const n of ['crop', 'mask']) await store(`restore-${n}`, path.join(dir, `${n}.png`));
    const r = await job('restore', 'atlasChisel', async s => {
      const [image, mask] = [s.assets['restore-crop'], s.assets['restore-mask']];
      const camera = { extrinsics: { position: [0, 1.2, 0], quaternion: [0, 0, 0, 1], coordinateSystem: 'rub' }, intrinsics: { width: 1280, height: 720, fx: 1100, fy: 1100, cx: 640, cy: 360 } };
      return { targetFrames: [{ imageAsset: { assetId: image?.id }, maskAsset: { assetId: mask?.id }, camera }], prompt: (await readFile(path.join(dir, 'prompt.txt'), 'utf8')).trim(), enhancePrompt: false, returnDepth: false };
    }, flags);
    say(`restore: saved ${path.relative(SITE, await download(r.frames[0].imageAsset.assetId, path.join(DIR, 'downloads', 'restore.png')))}`);
  },
  async pose(flags) {
    const r = await job('pose', 'images2PosedRGBD', s => {
      if (!s.assets.room) throw new Stop('Run "upload" first.');
      return { frames: [{ imageAsset: { assetId: s.assets.room.id } }], targetResolution: [1280, 720] };
    }, flags);
    await fetchFrames('pose', r.frames);
  },
  async views(flags) {
    const r = await job('views', 'atlasGenerate', async s => {
      const pose = need(s, 'pose');
      const text = await readFile(path.join(DIR, 'cameras.json'), 'utf8').catch(() => { throw new Stop('atlas/cameras.json is missing. The camera positions are planned from the pose depth.'); });
      return { contextFrames: pose.frames.map(posed), targetCameras: JSON.parse(text), prompt: PROMPT, returnDepth: true };
    }, flags);
    await fetchFrames('views', r.frames);
  },
  // Two still images from atlas/<name>.txt. The wording is sent unchanged. Each name is its own job.
  async image(flags) {
    const name = [...flags].find(f => !f.startsWith('--')) ?? 'doom-room';
    if (!/^[a-z0-9-]+$/.test(name)) throw new Stop('Image names can only use a-z, 0-9 and -.');
    const r = await job(name === 'doom-room' ? 'image' : `image-${name}`, 'atlasTextToImage', async () => {
      const prompt = (await readFile(path.join(DIR, `${name}.txt`), 'utf8').catch(() => { throw new Stop(`atlas/${name}.txt is missing.`); })).trim();
      return { prompt, aspectRatio: '4:3', enhancePrompt: false, seed: 31, numSamples: 2 };
    }, flags);
    for (const [i, f] of r.frames.entries()) say(`image: saved ${path.relative(SITE, await download(f.imageAsset.assetId, path.join(DIR, 'downloads', `${name}-${i + 1}.png`)))}`);
  },
  draft: flags => splat('draft', false, flags),
  refined: flags => splat('refined', true, flags),
};
async function splat(name, refine, flags) {
  const r = await job(name, 'posedImages2Splats', async s => {
    // atlas/drop.json can list view numbers to leave out, for example [3, 7]
    const drop = JSON.parse(await readFile(path.join(DIR, 'drop.json'), 'utf8').catch(() => '[]'));
    const frames = [...need(s, 'pose').frames, ...need(s, 'views').frames.filter((_, i) => !drop.includes(i))];
    return { posedFrames: frames.map(posed), prompt: PROMPT, refine };
  }, flags);
  const sets = refine ? Object.entries(r.refinedSplats).sort((a, b) => b[0] - a[0]) : [['draft', r.draftSplat]];
  for (const [i, [count, asset]] of sets.entries()) {
    const file = await download(asset.assetId, path.join(DIR, 'downloads', `${name}-${count}.spz`));
    const bytes = await readFile(file);
    say(`${name}: ${count} splats, ${(bytes.length / 1e6).toFixed(1)} MB, SPZ version ${spzVersion(bytes) ?? 'unknown'}`);
    if (refine && i === 0) { await mkdir(PUBLIC, { recursive: true }); await writeFile(path.join(PUBLIC, 'room.spz'), bytes); say('saved public/room.spz'); }
  }
}

const [cmd = 'status', ...rest] = process.argv.slice(2);
try {
  if (!Object.hasOwn(commands, cmd)) throw new Stop(`Unknown command "${cmd}". Use: ${Object.keys(commands).join(', ')}`);
  if (cmd !== 'status') await loadKey();
  await commands[cmd](new Set(rest));
} catch (e) {
  console.error(hide(e instanceof Stop ? e.message : e.stack)); process.exit(1);
}
