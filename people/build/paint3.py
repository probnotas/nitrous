# paint3.py SIZE [draft]   Lays every piece of him flat, paints it (ink.py), and gives the quilting and seams real depth.
# Writes him3/ready.blend (what gets lit), him3/site.blend (the light version for the website) and him3/ink.npz
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from atlas import *; import stage,time,locks
A=sys.argv[sys.argv.index('--')+1:]; N=int(A[0]); DRAFT=len(A)>1; D_=P_+'/'+os.environ.get('HIM','him3'); T0=time.time(); FL,HM=D_+'/flat.blend',D_+'/him3.blend'; AGAIN=os.path.exists(FL) and os.path.getmtime(FL)>os.path.getmtime(HM) and not os.environ.get('REPACK'); bpy.ops.wm.open_mainfile(filepath=FL if AGAIN else HM)   # laying flat and packing is slow, so it is kept until the shapes change
objs=[o for o in bpy.data.objects if o.type=='MESH']; rig=bpy.data.objects['RIG']; atlas_talk=0
import atlas; atlas.TALK=0
def r_shell(F,n): b=F[:,1]-ink.BAND(F[:,2]); return np.where(b<0,0,1+(F[:,0]>0)*((F[:,2]<1.79)&(F[:,1]>0)))
def r_jacket(F,n):
    x,y,z=F.T; A=ink.ARM(F); s,a,_=ink.limb(F,[ink.SH,ink.EL,ink.WR]); side=(x>0)*1; front=y<.022+.10*np.clip(z-1.40,0,.1); inner=abs(a)>118; return np.where(A>0,10+side*2+inner,np.where(front,1+side*2+(z<ink.CHEST(x)),5+(z<1.372-.10*abs(x))))
def r_trousers(F,n): s,a,_=ink.limb(F,[ink.HP,ink.KN,ink.AN]); return (F[:,0]>0)*2+(np.mod(a+4,360)<180)
def r_boot(F,n): s,t=ink.foot(F); return np.where((n[:,2]<-.75)&(F[:,2]<.03),2,(t>0)*1)
def r_skin(o):   # his hands like a glove: back and palm, every finger on its own
    me=o.data; n=len(me.vertices); q=np.empty(n*3,'f'); me.attributes['nail'].data.foreach_get('vector',q); f=q.reshape(-1,3)[:,2].astype('d'); f=smooth(f[:,None].repeat(3,1),edges(me),6,.5)[:,0]; nm=[g.name for g in o.vertex_groups]; W=np.zeros((n,len(nm)))
    for i,v in enumerate(me.vertices):
        for g in v.groups: W[i,g.group]=g.weight
    fing=lambda k:next((j+1 for j,t in enumerate(('thumb','index','middle','ring','pinky')) if k.startswith(t)),0); P_i=np.zeros((n,6)); [np.add.at(P_i,(slice(None),fing(k)),W[:,j]) for j,k in enumerate(nm)]; l,s,t=corners(me); a=lambda u:np.add.reduceat(u[l],s,axis=0)/t.reshape((-1,)+(1,)*(u.ndim-1)); x=a(rest(me)[:,0]); return lambda F,N_:(x>0)*20+(a(f)>0)*10+a(P_i).argmax(1)
REG={'shell':r_shell,'jacket':r_jacket,'trousers':r_trousers,'boot':r_boot}
for o in ([] if AGAIN else objs):
    k=o['ink']; [o.modifiers.remove(m) for m in list(o.modifiers)]
    if k=='hair':
        me=o.data; setuv(me,'flat',getuv(me,'strand')*np.array(o['strip']))
    elif k=='skin': stage.handmarks(o,rig); flatten(o,r_skin(o))
    else: flatten(o,REG.get(k,lambda F,n:np.zeros(len(F))),method='SMART' if k in('sole','steel','black','seatpad') else 'MINIMUM_STRETCH',quiet=k not in REG)
IMP={'shell':lambda c:np.where(c[:,1]-ink.BAND(c[:,2])<0,1.75,1.10),'plate':2.0,'rim':1.9,'face':1.1,'ball':1.3,'jacket':lambda c:np.where((ink.ARM(c)<0)&(c[:,1]>.03),.90,1.12),'trousers':.58,'boot':.75,'sole':.42,'seatpad':.32,'steel':.40,'black':.34,'hair':.70,'skin':1.45,'shirt':.5}
if not AGAIN: pack(objs,IMP); bpy.ops.wm.save_as_mainfile(filepath=FL,copy=True)
uv=np.concatenate([getuv(o.data,'bake') for o in objs]); print('PACKED within %.3f..%.3f, %.0f s'%(uv.min(),uv.max(),time.time()-T0)); C,H,R,M,hit=paint(objs,N); jk=next(o for o in objs if o['ink']=='jacket'); tl,tv,_=tris(jk.data); pj=rest(jk.data)[tv]; dens=np.sqrt(abs(area2(getuv(jk.data,'bake')[tl])).sum()/(.5*np.linalg.norm(np.cross(pj[:,1]-pj[:,0],pj[:,2]-pj[:,0]),axis=1)).sum())*N/1000
big=lowpass(H,hit,max(1.,1.7*dens)); print('PAINTED %.0f s, %.0f%% of the picture used, %.2f dots per mm on the jacket'%(time.time()-T0,100*(hit==2).mean(),dens)); mt=cloth(C,H,R,M,hit,big); np.savez(D_+'/ink.npz',C=C.astype('f2'),R=R.astype('f2'),hit=hit,H=H.astype('f4')); stage.makemats(); SITE=[]
LEVEL={'jacket':2,'shell':1,'trousers':1,'boot':1}; GOAL={'jacket':19000,'shell':10500,'trousers':8500,'boot':1500,'sole':700,'plate':4800,'rim':900,'face':1300,'ball':500,'hair':290,'skin':8200,'seatpad':420,'steel':.62,'black':.40,'shirt':700}
def sub(o,n):
    if n: only(o); s=o.modifiers.new('s','SUBSURF'); s.levels=n; s.uv_smooth='NONE'; bpy.ops.object.modifier_apply(modifier='s')
def count(o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
def light(o,goal):   # a lighter copy for the website; the edges of the flat pieces stay where they are, so the picture keeps fitting
    if o['ink']=='hair': SITE.append(locks.coarse(o)); return
    n=o.copy(); n.data=o.data.copy(); bpy.context.scene.collection.objects.link(n); have=count(n); r=goal if goal<1 else goal/have
    if r<1:
        me=n.data; l,s,t=corners(me); uv=getuv(me,'bake'); lo=np.full((len(me.vertices),2),9.); hi=-lo; np.minimum.at(lo,l,uv); np.maximum.at(hi,l,uv); seam=((hi-lo).max(1)>1e-5); g=n.vertex_groups.new(name='_free'); g.add([int(i) for i in np.nonzero(~seam)[0]],1.,'REPLACE'); 
        only(n); d=n.modifiers.new('d','DECIMATE'); d.ratio=r; d.vertex_group='_free'; d.vertex_group_factor=.5; bpy.ops.object.modifier_apply(modifier='d'); g=n.vertex_groups.get('_free'); g and n.vertex_groups.remove(g)
    SITE.append(n); return n
for o in objs:
    k=o['ink']; lv=LEVEL.get(k,0)
    if k in ink.INK:
        if lv==2 and not DRAFT: q=o.copy(); q.data=o.data.copy(); bpy.context.scene.collection.objects.link(q); sub(q,1); lift(q,big); light(q,GOAL[k]); bpy.data.objects.remove(q)
        sub(o,lv); lift(o,big) if k in('shell','jacket','trousers','boot','plate','rim') else None
    if not DRAFT and lv<2: light(o,GOAL[k])
    o.data.materials.clear(); o.data.materials.append(mt if k in ink.INK else stage.M_['skin'])
print('SHAPED %.0f s, %d triangles to light'%(time.time()-T0,sum(count(o) for o in objs)))
if not DRAFT:
    by={}; [by.__setitem__(o['ink'],by.get(o['ink'],0)+count(o)) for o in SITE]; print('SITE TRIANGLES',sum(by.values()),by)
    for o in SITE:
        o.data.materials.clear(); [o.data.uv_layers.remove(o.data.uv_layers[n]) for n in [u.name for u in o.data.uv_layers] if n!='bake']
        for a in[a.name for a in o.data.attributes if a.name in('rest','extra','nail','joint')]: o.data.attributes.remove(o.data.attributes[a])
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in SITE]; bpy.context.view_layer.objects.active=SITE[0]; bpy.ops.object.join(); s=SITE[0]; s.name='player1'; bpy.data.libraries.write(D_+'/site.blend',{s,rig}); bpy.data.objects.remove(s)
bpy.ops.wm.save_as_mainfile(filepath=D_+'/ready.blend',compress=False); print('SAVED %.0f s'%(time.time()-T0))
