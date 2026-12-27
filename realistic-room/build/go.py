# Runs build files inside Blender and keeps their names between calls:  exec(open('.../build/go.py').read()); run('lib','mats','shell')
import bpy, time
RR = bpy.app.driver_namespace.setdefault('rr', {'__name__': 'rr'})
_B = '/Users/armaansharma/Downloads/mcp-for-blender-main/music-room/realistic-room/build/'
def run(*names):
    for n in names: t = time.time(); exec(compile(open(_B + n + '.py').read(), n + '.py', 'exec'), RR); print(n, round(time.time() - t, 1), 's')
def shot(name, samples=48, pct=100, cam=None, region=None):
    S = RR['S']; S.cycles.samples = samples; S.render.resolution_percentage = pct; S.camera = bpy.data.objects[cam or 'CAM_Photo_Match']
    S.render.use_border = S.render.use_crop_to_border = bool(region)
    if region: S.render.border_min_x, S.render.border_min_y, S.render.border_max_x, S.render.border_max_y = region[0] / 1672, 1 - region[3] / 941, region[2] / 1672, 1 - region[1] / 941
    S.render.filepath = RR['ROOT'] + '/renders/' + name + '.png'; t = time.time(); bpy.ops.render.render(write_still=True, scene=S.name); S.render.use_border = False; print('render', name, round(time.time() - t, 1), 's')
REG = {'wall centre top': (780, 60, 900, 120), 'wall centre mid': (860, 250, 1000, 350), 'wall right': (1500, 100, 1600, 250), 'wall left': (80, 100, 180, 250), 'ceiling': (620, 5, 700, 20), 'floor front': (300, 860, 520, 930), 'floor front mid': (980, 860, 1200, 930), 'floor mid': (900, 600, 1040, 650), 'desk top': (700, 505, 980, 520), 'desk edge': (620, 533, 1050, 546), 'post': (818, 600, 856, 660), 'plate': (740, 800, 800, 818), 'pole': (1087, 560, 1097, 660), 'spk front': (1060, 388, 1070, 392), 'case A front': (710, 440, 780, 470), 'table top': (1420, 500, 1540, 505), 'tape cream side': (392, 260, 408, 340), 'tape grey': (500, 300, 512, 312), 'synth end': (128, 400, 150, 440), 'press base side': (1215, 510, 1235, 535), 'crown': (1290, 247, 1310, 262), 'hose': (640, 744, 700, 752), 'bench edge': (60, 515, 170, 530), 'records': (1330, 475, 1390, 485), 'bench leg': (222, 560, 232, 660), 'under bench floor': (330, 650, 400, 680)}
def measure(samples=24, pct=40):
    """Linear brightness of matching patches in the photo and the render."""
    import numpy as np
    S = RR['S']; r = S.render; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; S.cycles.samples = samples; r.resolution_percentage = pct; r.filepath = RR['ROOT'] + '/renders/_m.exr'; bpy.ops.render.render(write_still=True, scene=S.name)
    r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'
    def load(p, linear):
        im = bpy.data.images.load(p, check_existing=False); w, h = im.size; a = np.empty(w * h * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]; bpy.data.images.remove(im); return a if linear else np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    A, B = load(RR['PHOTO'], False), load(r.filepath, True); k = pct / 100; out = {}
    for n, (x0, y0, x1, y1) in REG.items(): p = A[y0:y1, x0:x1].reshape(-1, 3).mean(0); q = B[int(y0 * k):max(int(y0 * k) + 1, int(y1 * k)), int(x0 * k):max(int(x0 * k) + 1, int(x1 * k))].reshape(-1, 3).mean(0); out[n] = (p, q); print('%-18s photo %.3f  render %.3f  ratio %.3f  tint %s | %s' % (n, p.mean(), q.mean(), q.mean() / p.mean(), (p / p.mean()).round(2), (q / q.mean()).round(2)))
    return out
