# chair3.py [shape]   His chair as a piece of its own: it rolls back when he gets up and stays where he left it.
# Writes chair3/ready.blend (what gets lit by bake3.py), chair3/ink.npz (what clean3.py wants to know) and chair3/chair.glb. Its middle stands at 0,0
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *; from flat import *; import stage
OUT=P_+'/chair3'; os.makedirs(OUT,exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; stage.makemats(); done=[]
z,y=.47,.03
def pad(cx,cy,cz,a,b,h,up,dish=0,nu=60,nv=18):   # a cushion: a flat top, fully rounded edges, a soft dip in the middle
    def f(u,w):
        t=u*2*math.pi; e=3.; ca,sa=math.cos(t),math.sin(t); n=(abs(ca)**e+abs(sa)**e)**(-1/e); s=(w-.5)*2; r=(1-abs(s)**3.4)**(1/2.2) if abs(s)<1 else 0.; k=np.sign(s)*min(1,abs(s)*1.35)**.75; q=(ca*n*(a-h*.5+h*.5*min(1,r*1.0))*min(1,r*1.02) if abs(s)<1 else 0,sa*n*(b-h*.5+h*.5*min(1,r))*min(1,r*1.02) if abs(s)<1 else 0,k*h/2)
        rr=math.hypot(q[0]/a,q[1]/b); lift=dish*rr**2*min(1,max(0,s)*1.6)
        return (cx+q[0],cy+q[1],cz+q[2]+lift) if up else (cx+q[0],cy+q[2]+lift-.055*(q[0]/a)**2,cz+q[1])
    return grid('pad',f,nu,nv)
def add(o,m):
    only(o); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(stage.M_[m]); [setattr(p,'use_smooth',True) for p in o.data.polygons]; done.append(o)
def curve(pts,n=26):   # a bent tube's middle line, rounded at every corner
    p=np.array(pts,'d'); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; u=np.linspace(0,d[-1],160); q=np.stack([np.interp(u,d,p[:,i]) for i in range(3)],1); k=np.exp(-.5*(np.arange(-14,15)/6.)**2); k/=k.sum(); w=np.concatenate([2*q[:1]-q[1:15][::-1],q,2*q[-1:]-q[-15:-1][::-1]]); q=np.stack([np.convolve(w[:,i],k,'valid') for i in range(3)],1); return [tuple(x) for x in q[np.linspace(0,159,n).astype(int)]]
add(pad(0,y,z-.028,.212,.205,.056,True,.010),'chairpad'); add(pad(0,y+.232,z+.300,.186,.130,.044,False,-.006),'chairpad')
add(tube('spine',curve([(0,y+.10,z-.066),(0,y+.215,z-.062),(0,y+.266,z-.02),(0,y+.272,z+.12),(0,y+.262,z+.29)]),.0105,14),'chrome')
add(tube('post',[(0,y,z-.058),(0,y,.262)],[.0135,.0135],24),'chrome'); add(tube('sleeve',[(0,y,.272),(0,y,.268),(0,y,.130),(0,y,.104),(0,y,.098)],[.0225,.0250,.0250,.0300,.0260],28),'black'); add(box('plate',(0,y,z-.062),(.170,.170,.012),.004),'black'); add(tube('lever',curve([(.05,y-.01,z-.070),(.16,y-.02,z-.071),(.205,y-.025,z-.078)],10),.0052,10),'chrome')
for i in range(5):
    a=math.radians(18+72*i); d=V((math.cos(a),math.sin(a),0)); c=V((0,y,0)); n=14; T=np.linspace(0,1,n); add(tube('leg',[c+d*(.015+.250*t)+V((0,0,.121-.046*t**1.5)) for t in T],[.0170-.0055*t for t in T],14),'chrome'); s=V((-d.y,d.x,0)); w=c+d*.262+V((0,0,.027)); add(tube('stem',[w+V((0,0,.052)),w+V((0,0,.014))],[.0066,.0066],10),'chrome'); add(tube('hood',[w-s*.020,w-s*.0185,w+s*.0185,w+s*.020],[.0150,.0170,.0170,.0150],14),'black')
    for k in(-1,1): add(tube('wheel',[w+s*k*.0060,w+s*k*.0070,w+s*k*.0165,w+s*k*.0182],[.0235,.0268,.0268,.0235],26),'black')
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in done]; bpy.context.view_layer.objects.active=done[0]; bpy.ops.object.join(); o=done[0]; o.name='chair'; me=o.data; [me.uv_layers.remove(u) for u in list(me.uv_layers)]; me.uv_layers.new(name='bake'); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.004,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
me.calc_loop_triangles(); print('CHAIR',len(me.loop_triangles),'triangles',co(me).min(0).round(3),co(me).max(0).round(3)); bpy.ops.wm.save_as_mainfile(filepath=OUT+'/ready.blend')
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.export_scene.gltf(filepath=OUT+'/chair.glb',export_format='GLB',use_selection=True,export_animations=False,export_normals=False,export_tangents=False,export_materials='NONE',export_draco_mesh_compression_enable=True,export_draco_mesh_compression_level=6,export_draco_position_quantization=14,export_draco_texcoord_quantization=14,export_yup=True); print('SAVED %d KB'%(os.path.getsize(OUT+'/chair.glb')//1024))
shots(P_+'/tests/chair3',{'a':(25,.25),'b':(-150,.30),'c':(90,.12)},(700,900),1.0,.42)
