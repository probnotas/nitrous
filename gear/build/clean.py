# clean.py [NAME]   Takes the grain out of the light, guided by the paint and the shape. Writes gear/raw/NAME_clean.npy (linear)
import bpy, sys, os, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from plan import ROOT
A = sys.argv[sys.argv.index('--') + 1:]; tag = A[0] if A else 'full'; P = ROOT + '/gear/raw/' + tag; t0 = time.time(); lit, col, nor = [np.load(P + '_%s.npy' % k).astype('f') for k in ('lit', 'col', 'nor')]; N = len(lit); nor = nor * 2 - 1
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def im(n, a): i = bpy.data.images.new(n, N, N, float_buffer=True); i.colorspace_settings.name = 'Linear Rec.709' if n == 'b' else 'Non-Color'; i.pixels.foreach_set(np.dstack([a, np.ones((N, N), 'f')]).astype('f').ravel()); i.update(); return i
g = bpy.data.node_groups.new('c', 'CompositorNodeTree'); S.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); d = g.nodes.new('CompositorNodeDenoise'); o = g.nodes.new('NodeGroupOutput')
for n, a, s in (('b', lit, 'Image'), ('a', col, 'Albedo'), ('n', nor, 'Normal')): i = g.nodes.new('CompositorNodeImage'); i.image = im(n, a); g.links.new(i.outputs[0], d.inputs[s])
for s, v in (('HDR', True), ('Prefilter', 'None'), ('Quality', 'High')):
    try: d.inputs[s].default_value = v
    except Exception as e: print('NOTE', s, e)
g.links.new(d.outputs[0], o.inputs[0]); c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; S.render.engine = 'BLENDER_WORKBENCH'; S.render.resolution_x = S.render.resolution_y = N; S.render.use_compositing = True; S.view_settings.view_transform = 'Standard'; f = S.render.image_settings; f.file_format = 'OPEN_EXR'; f.color_depth = '16'; S.render.filepath = P + '_clean.exr'; bpy.ops.render.render(write_still=True)
i = bpy.data.images.load(P + '_clean.exr'); i.colorspace_settings.name = 'Linear Rec.709'; q = np.empty(N * N * 4, 'f'); i.pixels.foreach_get(q); q = q.reshape(N, N, 4)[..., :3]; np.save(P + '_clean.npy', q.astype('f2')); os.remove(P + '_clean.exr'); k = lit.sum(2) > 0; print('CLEANED', tag, '%.0f s, mean %.3f before, %.3f after' % (time.time() - t0, lit[k].mean(), q[k].mean()))
