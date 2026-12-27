# Puts a skeleton in the body, fingers included
import sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from lib import *
bpy.ops.wm.open_mainfile(filepath=P+'/body.blend'); S=bpy.context.scene; body=bpy.data.objects['BODY']; me=body.data; v=co(me)
# fingers: walk over the skin from the wrist, the five farthest spots are the fingertips
hand=(v[:,0]>.33)&(v[:,2]<.93); idx=np.where(hand)[0]; adj={i:[] for i in idx}
for e in me.edges:
    a,b=e.vertices
    if hand[a] and hand[b]: d=float(np.linalg.norm(v[a]-v[b])); adj[a].append((b,d)); adj[b].append((a,d))
def walk(src,cut=9):
    D={i:0. for i in src}; h=[(0.,i) for i in src]
    while h:
        d,i=heapq.heappop(h)
        if d>D[i]: continue
        for j,w in adj[i]:
            n=d+w
            if n<D.get(j,cut): D[j]=n; heapq.heappush(h,(n,j))
    return D
D=walk([int(i) for i in idx if v[i,2]>.915]); tips=[]; left=dict(D)
while len(tips)<5:
    t=max(left,key=left.get); tips.append(t); near=walk([t],.045)
    for k in near: left.pop(k,None)
fing=[]
for t in tips:
    near=walk([t],.12); ks=np.array(list(near)); ds=np.array(list(near.values()))
    fing.append((t,ks,ds))
order=sorted(range(5),key=lambda k:v[tips[k],1]); print('TIPS',[(v[tips[k]].round(3).tolist(),round(D[tips[k]],3)) for k in order])
names=dict(zip(order,('thumb','index','middle','ring','pinky'))); J={}
for k in range(5):
    t,ks,ds=fing[k]; n=names[k]; L=(.0,.024,.052) if n=='thumb' else {'index':(.0,.026,.050),'middle':(.0,.028,.055),'ring':(.0,.027,.053),'pinky':(.0,.022,.041)}[n]
    c=[v[ks[abs(ds-(l if l else .006))<.005]].mean(0) for l in L]; c[0]=v[t]*.9+c[0]*.1; dirn=(c[1]-c[2])/np.linalg.norm(c[1]-c[2]); base={'thumb':.036,'index':.043,'middle':.047,'ring':.044,'pinky':.035}[n]; c.append(c[2]-dirn*base); J[n]=c[::-1]
wrist=np.array([.403,-.040,.925]); mc=(J['index'][0]+J['pinky'][0]+J['middle'][0])/3; pn=np.cross(J['index'][0]-wrist,J['pinky'][0]-wrist); pn/=np.linalg.norm(pn); pn*=np.sign(pn[0]); print('BACK OF HAND',pn.round(2),'MCP',mc.round(3))
arm=bpy.data.armatures.new('RIG'); rig=bpy.data.objects.new('RIG',arm); S.collection.objects.link(rig); only(rig); bpy.ops.object.mode_set(mode='EDIT'); E=arm.edit_bones
def bone(n,a,b,par=None,link=False,z=None):
    e=E.new(n); e.head=V(a); e.tail=V(b)
    if par: e.parent=E[par]; e.use_connect=link
    if z is not None: e.align_roll(V(z))
bone('hips',(0,.03,.95),(0,.03,1.07)); bone('spine1',(0,.03,1.07),(0,.025,1.19),'hips',True); bone('spine2',(0,.025,1.19),(0,.035,1.32),'spine1',True); bone('spine3',(0,.035,1.32),(0,.055,1.475),'spine2',True)
bone('neck',(0,.055,1.475),(0,.02,1.585),'spine3',True); bone('head',(0,.02,1.585),(0,.0,1.80),'neck',True)
for s,k in(('L',1),('R',-1)):
    f=lambda p:(k*p[0],p[1],p[2]); z=(k*pn[0],pn[1],pn[2])
    bone('clav.'+s,f((.025,.02,1.44)),f((.185,.055,1.425)),'spine3'); bone('arm.'+s,f((.185,.055,1.425)),f((.302,.045,1.175)),'clav.'+s,True,z); bone('fore.'+s,f((.302,.045,1.175)),f(wrist),'arm.'+s,True,z); bone('hand.'+s,f(wrist),f(mc),'fore.'+s,True,z)
    for n in J:
        c=J[n]; par='hand.'+s; d=c[1]-c[0]; zz=np.cross(np.cross(d,pn),d) if n!='thumb' else np.cross(d,np.cross(J['index'][0]-wrist,d)) 
        for i in range(3): bone('%s%d.%s'%(n,i+1,s),f(c[i]),f(c[i+1]),par,i>0,f(zz)); par='%s%d.%s'%(n,i+1,s)
    bone('leg.'+s,f((.095,.015,.93)),f((.150,.030,.505)),'hips'); bone('shin.'+s,f((.150,.030,.505)),f((.182,.095,.095)),'leg.'+s,True); bone('foot.'+s,f((.182,.095,.095)),f((.218,-.03,.025)),'shin.'+s,True,(0,0,1)); bone('toe.'+s,f((.218,-.03,.025)),f((.24,-.085,.02)),'foot.'+s,True)
bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.select_all(action='DESELECT'); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active=rig; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
bpy.ops.object.mode_set(mode='EDIT'); e=arm.edit_bones.new('root'); e.head=(0,0,0); e.tail=(0,.2,0); arm.edit_bones['hips'].parent=e; bpy.ops.object.mode_set(mode='OBJECT')
n0=sum(1 for x in me.vertices if not x.groups); print('NO WEIGHT',n0,'BONES',len(arm.bones))
bpy.ops.object.shade_smooth() if False else [setattr(p,'use_smooth',True) for p in me.polygons]
bpy.ops.wm.save_as_mainfile(filepath=P+'/rig.blend')
for p in POSES:
    pose(rig,p); S.frame_set(40); shots(P+'/tests/pose_'+p,{'front':(0,.1),'side':(70,.1)})
