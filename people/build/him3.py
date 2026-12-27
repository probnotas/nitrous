# him3.py STAGE [VOXEL FRAMES]   Builds the masked player, seated at the synth, in stages. With  POSE=stand HIM=him3up  in front: the same clothes on him standing, in a folder of their own:
#   jacket | trousers   cut from the pattern and dropped onto him as real cloth  -> people/him3/STAGE.npz
#   rest                mask (its neck falls over the collar), boots, braids, zips, hands, chair, then everything together -> people/him3/him3.blend
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parts import *; from flat import *; import mask,ink,time,locks,driver
A=sys.argv[sys.argv.index('--')+1:]; STAGE=A[0]; VOX=float(A[1]) if len(A)>1 else .0075; END=int(A[2]) if len(A)>2 else 45; BEND=float(A[3]) if len(A)>3 else 3; NB=float(os.environ.get('NB','18')); LONG=float(os.environ.get('LONG','.03')); HIM,POSE=os.environ.get('HIM','him3'),os.environ.get('POSE','play'); OUT=P_+'/'+HIM; os.makedirs(OUT,exist_ok=True); T0=time.time()
def play(rig):   # the seat pose, with his right hand already over the keys
    seat(rig); reach(rig,'arm.R','fore.R',(-.112,-.395,.873),(-.75,.15,.55)); orient(rig.pose.bones['hand.R'],(.22,-.95,-.16),(-.18,-.12,.97)); flex(rig,'R',{'index':20,'middle':24,'ring':27,'pinky':30,'thumb':0},thumb=8)
POSES['play']=play
bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); S=bpy.context.scene; body,rig=bpy.data.objects['BODY'],bpy.data.objects['RIG']; SL=driver.slim(rig)
pose(rig,POSE); S.frame_set(40); b=co(body.data).astype('d'); bed=edges(body.data); B0=bones(body,rig); B=driver.bones(body,rig,SL); MP=driver.maps(body,SL); W=weights(body); names=[g.name for g in body.vertex_groups]; one=lambda n:np.eye(len(names))[names.index(n)]
def ring_edges(me):   # the open edges of a piece
    l,s,t=corners(me); a=l; nx=np.arange(len(l))+1; last=s+t-1; nx[last]=s; e=np.stack([a,l[nx]],1); k=np.sort(e,1); _,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); return e[i[c==1]]
def evenedge(v,E,n=12): u=v.copy(); k=np.unique(E); m={a:i for i,a in enumerate(k)}; ee=np.array([[m[a],m[c]] for a,c in E]); u[k]=smooth(v[k],ee,n); return u
def save(name,o,rest_,w):
    l,s,t=corners(o.data); np.savez_compressed(OUT+'/'+name+'.npz',v=co(o.data),l=l,s=s,t=t,rest=rest_,w=w.astype('f4')); print('SAVED',name,len(rest_),'points, %.0f s'%(time.time()-T0))
def load(name):
    d=np.load(OUT+'/'+name+'.npz'); o=mesh(name,d['v'],[tuple(d['l'][a:a+n]) for a,n in zip(d['s'],d['t'])]); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',d['rest'].astype('f').ravel()); return o,d['w']
def hem(o,w,deep=.013,t=.0030,cuffs=False):   # turn every open edge inwards, the way a leather edge is folded and stitched
    me=o.data; v,r=co(me).astype('d'),rest(me); E=ring_edges(me); k=np.unique(E); m={a:i for i,a in enumerate(k)}; ee=np.array([[m[a],m[c]] for a,c in E]); ed=edges(me); on_=np.zeros(len(v),bool); on_[k]=True; l,s_,tt=corners(me); F=[tuple(l[a:a+n]) for a,n in zip(s_,tt)]
    def frame(q):
        now=co(me).copy(); setco(me,q); n=normals(me).astype('d')[k]; setco(me,now); c=np.zeros((len(v),3)); d=np.zeros(len(v))
        for a,b_ in(ed.T,ed.T[::-1]): j=on_[a]&~on_[b_]; np.add.at(c,a[j],q[b_[j]]-q[a[j]]); np.add.at(d,a[j],1)
        i=c[k]; bad=d[k]==0; i=smooth(i+0,ee,6); i-=n*(i*n).sum(1,keepdims=True); i/=np.linalg.norm(i,axis=1,keepdims=True)+1e-9; return smooth(n,ee,3),i
    np_,ip=frame(v); nr,ir=frame(r); V_,R_=[v],[r]; W_=[w]; base=len(v); prev=k
    for dn,di in((-t*.22,-t*.34),(-t*.78,-t*.34),(-t,.0),(-t,deep)): V_.append(v[k]+np_*dn+ip*di); R_.append(r[k]+nr*dn+ir*di); W_.append(w[k]); cur=base+np.arange(len(k)); F+=[(int(prev[b_]),int(prev[a]),int(cur[a]),int(cur[b_])) for a,b_ in ee]; prev=cur; base+=len(k)
    Pv,Pr=V_[-1],R_[-1]
    for c in[np.nonzero((r[k][:,0]*sg>.28)&(r[k][:,2]<1.13))[0] for sg in((1,-1) if cuffs else ())]:
        at=lambda q:q[c]; m2={a:i for i,a in enumerate(c)}; e2=[(m2[a],m2[b_],a,b_) for a,b_ in ee if a in m2 and b_ in m2]; P,RR=at(Pv),at(Pr); from_=prev[c]
        def funnel(q,ring,inw): I=inw.mean(0); I/=np.linalg.norm(I); d=q-ring.mean(0); d-=np.outer(d@I,I); return[q+I*.032-d*.20,q+I*.040-d*.55]
        for qv,qr in zip(funnel(P,at(v[k]),ip[c]),funnel(RR,at(r[k]),ir[c])): V_.append(qv); R_.append(qr); W_.append(w[k][c]); cur=base+np.arange(len(c)); F+=[(int(from_[j]),int(from_[i_]),int(cur[i_]),int(cur[j])) for i_,j,_,_ in e2]; from_=cur; base+=len(c)
    nm=o.name; bpy.data.objects.remove(o); o=mesh(nm,np.concatenate(V_),F); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.concatenate(R_).astype('f').ravel()); return o,np.concatenate(W_)
UP=POSE!='play'; HEMZ=float(os.environ.get('HEMZ','.874' if UP else '.922'))   # the jacket's lower edge on the pattern. Standing it is cut longer and straight, and hangs over the trousers
def boxy(v,me,k=.92,lo=.850,hi=1.31):   # a straight jacket does not follow the waist: from the chest down to the hip it hangs plumb
    from mathutils.bvhtree import BVHTree
    l,s_,t=corners(me); T=BVHTree.FromPolygons([V(q) for q in v],[tuple(int(i) for i in l[a:a+n]) for a,n in zip(s_,t)]); cy=.030; NP=144; zs=np.arange(lo-.01,hi+.0101,.01); ph=np.arange(NP)*2*np.pi/NP; R=np.zeros((len(zs),NP))
    for i,z in enumerate(zs):
        for j,a in enumerate(ph): h=T.ray_cast(V((0,cy,z)),V((math.cos(a),math.sin(a),0))); R[i,j]=min(h[3] if h[0] is not None else .12,.205)
    E=np.zeros_like(R)
    for j in range(NP):   # the tight string over the bulges, from hip to chest
        H_=[]
        for i,z in enumerate(zs):
            while len(H_)>1 and (H_[-1][1]-H_[-2][1])*(z-H_[-2][0])<=(R[i,j]-H_[-2][1])*(H_[-1][0]-H_[-2][0]): H_.pop()
            H_.append((z,R[i,j]))
        E[:,j]=np.interp(zs,*zip(*H_))
    for _ in range(6): E=(np.roll(E,1,1)+2*E+np.roll(E,-1,1))/4
    x,y,z=v.T; arm=ss(.10,.45,W[:,[i for i,n in enumerate(names) if n.split('.')[0].rstrip('123') in('arm','fore','hand','thumb','index','middle','ring','pinky')]].sum(1)); arm=np.maximum(arm,(abs(x)>.245)*1.); a=np.mod(np.arctan2(y-cy,x),2*np.pi)/(2*np.pi)*NP; j=a.astype(int)%NP; f=a-np.floor(a); q=np.clip((z-zs[0])/.01,0,len(zs)-1.001); i=q.astype(int); g_=q-i; bi=lambda G:(G[i,j]*(1-f)+G[i,(j+1)%NP]*f)*(1-g_)+(G[i+1,j]*(1-f)+G[i+1,(j+1)%NP]*f)*g_; r=np.maximum(bi(E)/np.maximum(bi(R),.05),1); w=k*(1-arm)*ss(lo-.05,lo+.01,z)*ss(hi+.05,hi-.02,z); o=v.copy(); m=1+(r-1)*w; o[:,0]=x*m; o[:,1]=cy+(y-cy)*m; return o
if STAGE in('jacket','trousers'):
    fill=body.copy(); fill.data=body.data.copy(); fill.modifiers.clear(); fill.name='FILL'; S.collection.objects.link(fill); fb=smooth(torso(b),bed,8,.5,~((b[:,2]>.72)&(b[:,2]<1.1)&(abs(b[:,0])<.24))); setco(fill.data,boxy(fb,body.data,.92 if UP else .85) if STAGE=='jacket' else driver.plain(fb))
    def parts_(v): x,y,z=abs(v[:,0]),v[:,1],v[:,2]; arm=ss(.0,.05,x-(.19+(1.42-z)*.33))*(z>.7); leg=ss(.90,.70,z)*(1-arm); return x,y,z,arm,leg,(x-.403)*.357+(y+.04)*-.30+(z-.925)*-.884
    def suit(L,legw,armw,neckin=.012,cuff=.009,waist=.022):
        def off(v,n):
            x,y,z,arm,leg,t=parts_(v); d=.026*L*np.ones(len(v)); d+=waist*L*ss(1.34,1.14,z)*(1-arm)*(1-leg); d-=neckin*L*ss(1.40,1.47,z)*(1-arm)
            d=d*(1-leg)+leg*(legw+.014*ss(.5,.15,z)); inner=ss(.1,-.6,n[:,0]*np.sign(v[:,0]))*leg; d-=inner*.030*ss(.55,.78,z); return d*(1-arm)+arm*(armw-(armw-cuff)*ss(-.09,-.015,t))
        return off
    w=V((.403,-.040,.925)); fd=V((.101,-.085,-.25)).normalized(); wm=V((-w.x,w.y,w.z)); fm=V((-fd.x,fd.y,fd.z))
    arms=[(lambda c:c.x>.30 and c.z<1.12,w-fd*.007,fd),(lambda c:c.x<-.30 and c.z<1.12,wm-fm*.007,fm)]; neck=[(lambda c:abs(c.x)<.16 and c.z>1.42,(0,.03,1.525),(0,-.30,1))]
    def hit(grow=0,lo=0,hi=0): keep=((abs(b[:,0])>.36)&(b[:,2]<1.0))|(b[:,2]<.12)|(b[:,2]>1.56); hb=smooth(torso(b),bed,130,.6,~keep); hb=boxy(hb,body.data,.92 if UP else .85) if STAGE=='jacket' else driver.plain(hb); hb=hb+normals(body.data)*(grow*(ss(lo,lo+.05,b[:,2])*ss(1.33,1.23,b[:,2])*ss(.29,.25,abs(b[:,0])) if UP else ss(lo,lo+.05,b[:,2])*ss(hi,hi-.05,b[:,2]))+.016*ss(.14,.10,b[:,2]))[:,None]; return still('HIT',carry(hb,W,B),body.data)
    def roundhem(o,r=.087):
        v=co(o.data).astype('d'); c=np.stack([np.sign(v[:,0])*.180,np.full(len(v),.092)],1); q=v[:,:2]-c; d=np.linalg.norm(q,axis=1); w=ss(.200,.135,v[:,2]); k=np.minimum(1,(r+.02*(1-w))/np.maximum(d,1e-6)); v[:,:2]=c+q*(1-w+w*k)[:,None]; setco(o.data,v); return co(o.data)
    def halflegs(w):   # the skirt of the jacket follows the hips more than the thighs
        w=w.copy(); h=names.index('hips')
        for n in('leg.L','leg.R'): j=names.index(n); w[:,h]+=.55*w[:,j]; w[:,j]*=.45
        return w
    def drop(o,pt,pin,**k):
        me=o.data; E=ring_edges(me); v=evenedge(co(me).astype('d'),E); setco(me,v); me.attributes['rest'].data.foreach_set('vector',v.astype('f').ravel()); pt=evenedge(pt,E); ed=edges(me); wg=evenw(near(v,body,W),ed,int(12*(.011/VOX)**1.6)); wg=halflegs(wg) if UP and STAGE=='jacket' else wg; WD=1. if UP or STAGE=='jacket' else .955; cutq=lambda q:driver.loose(evenedge(driver.loose(carry(q,wg,MP),v,STAGE,WD),E),v,STAGE,WD); fit(o,cutq(pt),carry(cutq(v),wg,B0),pin); drape(o,end=END,**k); run(END); d=freeze(o); setco(d.data,smooth(co(d.data),edges(d.data),4,.45)); save(STAGE,d,v,wg); return d
    if POSE=='play': seatpad=tube('SEAT',[(0,.03,.30),(0,.03,.462),(0,.03,.470)],[.20,.20,.19],40); seatpad.hide_render=True; solid(seatpad,.003,10)
    if STAGE=='trousers': H=hit(); g=shell(fill,'trousers',suit(1,.044,.028),[(lambda c:abs(c.x)<.26 and c.z>.9,(0,0,1.03),(0,0,1)),(lambda c:c.z<.3,(0,0,.098),(0,0,-1))],VOX,int(45*(.011/VOX)**1.5)); v=roundhem(g) if UP else co(g.data); d=drop(g,pattern(v,1,1.010 if UP else 1.06,1.0,1,1.0),np.maximum(ss(.99,1.02,v[:,2]),UP*ss(.128,.106,v[:,2])),bend=BEND,tension=22)   # standing, the hem is held at the ankle, or it creeps up over the boot
    else: H=hit(.017 if UP else .010,.80,1.10); g=shell(fill,'jacket',suit(1.12,.030,.031,.014,**({'waist':.012} if UP else {})),neck+arms+[(lambda c:abs(c.x)<.29 and c.z<1.05,(0,0,HEMZ),(0,0,-1))],VOX,int(45*(.011/VOX)**1.5)); v=co(g.data); x,y,z,arm,leg,t=parts_(v); d=drop(g,pattern(v,1.12,1,1.015,1,1.0),np.maximum.reduce([(x<.16)*ss(1.485,1.505,z-.30*(y-.03)),((x>.30)&(z<1.12))*ss(-.034,-.014,t),*([.45*(x<.29)*ss(HEMZ+.016,HEMZ+.004,z)] if UP else [])]),bend=BEND,tension=26,mass=.45)
    for o in list(bpy.data.objects):
        if o!=d: o.hide_render=True
    shots(P_+'/tests/'+HIM+'_'+STAGE,{'a':(18,.10),'b':(-62,.08),'c':(150,.12)},(800,900),1.15,.98 if STAGE=='jacket' else .45); sys.exit()
# ---- everything else ----
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
done=[]
def add(o,w,k,nm=None):
    setw(o,w,nm or names); o['ink']=k; [setattr(q,'use_smooth',True) for q in o.data.polygons]
    if 'rest' not in o.data.attributes: mask.restof(o)
    done.append(o); return o
def rigid(o,w,k): mask.restof(o); n=len(o.data.vertices); w=np.tile(w,(n,1)); setco(o.data,carry(co(o.data),w,B)); return add(o,w,k)
def tree(v,f): return BVHTree.FromPolygons([V(q) for q in v],f)
def polys(o): l,s,t=corners(o.data); return [tuple(int(i) for i in l[a:a+n]) for a,n in zip(s,t)]
jac,wj=load('jacket'); tro,wt=load('trousers')
rt_=rest(tro.data); vt0=evenedge(co(tro.data).astype('d'),ring_edges(tro.data),20); setco(tro.data,smooth(vt0,edges(tro.data),14,.5,rt_[:,2]>.175)); rj=rest(jac.data).copy()
if UP:   # an even lower edge, no knots between the legs, and trouser hems that stay round
    E=ring_edges(jac.data); E=E[(rj[E,2]<HEMZ+.03).all(1)]; vj=evenedge(co(jac.data).astype('d'),E,14); setco(jac.data,smooth(vj,edges(jac.data),4,.5,(rj[:,2]>HEMZ+.05)|np.isin(np.arange(len(rj)),np.unique(E))))
    v_=co(tro.data).astype('d'); setco(tro.data,smooth(v_,edges(tro.data),45,.5,~((rt_[:,2]>.68)&(rt_[:,2]<.90)&(abs(rt_[:,0])<.075)&((rt_[:,1]>.02)|(rt_[:,2]<.85)))))
vj=co(jac.data).astype('d').copy(); jf=polys(jac); jt=tree(vj,jf)
if UP:   # nothing of the trousers comes through the jacket
    q=co(tro.data).astype('d').copy(); k=np.unique(E); an=lambda v:np.arctan2(v[:,1]-.03,v[:,0]); o_=np.argsort(an(vj[k])); A_=an(vj[k])[o_]; edge=np.interp(an(q),np.r_[A_-2*np.pi,A_,A_+2*np.pi],np.tile(vj[k][o_,2],3)); n_in=0
    for i in np.nonzero(q[:,2]>edge+.004)[0]:
        h=jt.find_nearest(V(q[i])); n_=np.array(h[1]); d_=(q[i]-np.array(h[0]))@n_
        if d_>-.006: q[i]-=n_*min(d_+.006,.03); n_in+=1
    setco(tro.data,smooth(q,edges(tro.data),3,.5,q[:,2]<edge+.012)); print('TUCKED IN',n_in,'points, lower edge from %.3f to %.3f'%(vj[k][:,2].min(),vj[k][:,2].max()))
# ---- dark locks, coming out from under the hem and resting on his shoulders. They are laid first, the mask's neck then falls over them
from mathutils.kdtree import KDTree
kd=KDTree(len(vj)); [kd.insert(V(q),i) for i,q in enumerate(vj)]; kd.balance(); nr_=np.nonzero(abs((rj[:,2]-.30*(rj[:,1]-.03))-1.525)<.004)[0]; nr_=nr_[(abs(rj[nr_,0])<.14)]; ph=np.degrees(np.arctan2(rj[nr_,0],-(rj[nr_,1]-.035))); nc=vj[nr_].mean(0); _,_,vt_=np.linalg.svd(vj[nr_]-nc); up=vt_[2]*np.sign(vt_[2][2]); LOCKS=[]
R_L=.0106   # how thick a lock is
for bi,(p0,L,lift,turn_,up0) in enumerate(((110,.140,.012,-42,0),(125,.165,.004,-27,0),(141,.158,.0,-9,0),(117,.150,.011,-34,.0185),(133,.135,.004,-16,.0180),(-110,.134,.014,40,0),(-125,.160,.005,24,0),(-141,.164,.0,8,0),(-118,.146,.011,32,.0185),(-134,.132,.004,14,.0180))):   # three side by side and two on top, on each side
    i=nr_[np.argsort(abs((ph-p0+180)%360-180))[:10]]; h=vj[i].mean(0); dr=h-nc; dr-=up*(dr@up); dr/=np.linalg.norm(dr); an=math.radians(turn_); sd=np.cross(up,dr); dr=dr*math.cos(an)+sd*math.sin(an); d0=h-nc; d0-=up*(d0@up); d0/=np.linalg.norm(d0); path=[h+up*(.030+up0)-d0*.018,h+up*(.0185+up0)-d0*.006,h+up*(.0125+up0)+(d0+dr)*.004]; N_=7; at=path[-1].copy(); step=L/N_; dd=dr-up*.35; dd/=np.linalg.norm(dd)
    for j in range(1,N_+1):
        at=at+dd*step; q=jt.find_nearest(V(at)); s_=np.array(q[0]); n_=np.array(q[1]); n_=n_ if n_@(at-s_)>0 or n_[2]>0 else -n_; want=R_L+.0008+lift*(j/N_)**2+up0*(1-.50*(j/N_)); at=at+n_*(want-(at-s_)@n_); dd=dd-n_*(dd@n_)*.95; dd/=np.linalg.norm(dd); path.append(at.copy())
    LOCKS.append((path,wj[i].mean(0),bi))
# ---- the mask: the head part is stiff and moves with the head, the neck part is soft and falls over the collar
m=mask.build(body); sh=m['shell']; v0=rest(sh.data).copy(); x,y,z=v0.T; zh=z-.35*y; es=edges(sh.data); hm=mask.HEM(v0); hd=ss(1.548,1.602,zh); T_=np.clip(np.where(zh>1.600,0,(1.600-zh)/np.maximum(1.600-zh+np.clip(hm,0,1),1e-4)),0,1); T_=smooth(T_[:,None].repeat(3,1),es,10)[:,0]*(zh<1.612)
kj=KDTree(len(rj)); [kj.insert(V(q),i) for i,q in enumerate(rj)]; kj.balance(); on_j=np.zeros((len(v0),len(names))); nk=np.nonzero(zh<1.61)[0]
for i in nk: on_j[i]=wj[[j for _,j,_ in kj.find_n(V(v0[i]),5)]].mean(0)
g=ss(.30,.86,T_)[:,None]; wm_=hd[:,None]*one('head')+(1-hd)[:,None]*((1-g)*one('neck')+g*on_j); wm_/=wm_.sum(1,keepdims=True); wm_=smooth(wm_,es,14); wm_[zh>1.615]=one('head'); st=carry(v0,wm_,B); bk=mask.BACK(x,y); free=(T_>.12)&(bk>.35)
lp=np.concatenate([np.array([V(q[i]).lerp(V(q[i+1]),t) for i in range(len(q)-1) for t in np.linspace(0,1,8,endpoint=False)]) for q,_,_ in LOCKS]); kl=KDTree(len(lp)); [kl.insert(V(q),i) for i,q in enumerate(lp)]; kl.balance(); lh=np.array([(lambda q,p:(p-np.array(q[0]))@np.array(q[1]))(jt.find_nearest(V(p)),p) for p in lp])   # how high each lock lies above the jacket
for r_ in range(4):   # lie on the collar, the shoulders and the locks
    for i in np.nonzero(free)[0]:
        q=jt.find_nearest(V(st[i])); s_=np.array(q[0]); n_=np.array(q[1]); d_=(st[i]-s_)@n_; need=.0052
        for c_,j_,_ in kl.find_n(V(st[i]),10):
            w_=np.array(c_)-st[i]; h_=w_@n_
            if abs(h_)<.045: need=max(need,.0052+max(lh[j_]+R_L+.0060-.0052,0)*np.exp(-(np.linalg.norm(w_-h_*n_)/.0140)**2))
        if d_<need and np.linalg.norm(st[i]-s_)<.08: st[i]+=n_*(need-d_)
    st=smooth(st,es,(14,10,7,3)[r_],.5,~free)
ph_=np.arctan2(x,-(y-.035)); setco(sh.data,st); nn=normals(sh.data).astype('d'); cu=np.stack([np.cos(ph_),np.sin(ph_)],1)   # rolls of loose cloth above the collar, softer and more upright behind
warp=ink.noise(np.stack([cu[:,0]*1.3,cu[:,1]*1.3,T_*1.5],1),1.5,3,2); wide=ink.noise(np.stack([cu[:,0]*1.2,cu[:,1]*1.2,T_*1.1],1),2.1,8,2); roll=abs(np.sin(np.pi*(2.35*T_+.16*np.cos(ph_+.5)+.30*np.sin(ph_)+.50*warp+.1)))**.72; h1=.0092*roll*ss(.07,.24,T_)*ss(.97,.76,T_)*(1+.45*wide)*(1-.70*bk); up_=ink.noise(np.stack([ph_*1.9,T_*.55],1),1.9,12,2); h2=.0075*bk*(1-abs(up_)*1.6)*ss(.10,.40,T_)*(1-.6*ss(.85,1,T_))
st=st+nn*(h1+h2)[:,None]; st=smooth(st,es,3,.5,T_<.06); setco(sh.data,st); print('NECK done %.0f s'%(time.time()-T0))
def hem_only(o,w,sel,**k):   # hem only the edges sel says yes to
    global ring_edges; old=ring_edges; r=rest(o.data); ring_edges=lambda me:(lambda E:E[sel(r[E[:,0]])&sel(r[E[:,1]])])(old(me))
    try: return hem(o,w,**k)
    finally: ring_edges=old
sh,wm_=hem_only(sh,wm_,lambda r:mask.HEM(r)<.004,deep=.008,t=.0022); vm=co(sh.data).astype('d').copy(); rm=rest(sh.data).copy(); add(sh,wm_,'shell'); HD=one('head')
rigid(m['plate'],HD,'plate'); [only(o) or [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)] for o in m['rims']]; [rigid(o,HD,'rim') for o in m['rims']]; [(setco(f.data,carry(co(f.data),np.tile(HD,(len(f.data.vertices),1)),B)),add(f,np.tile(HD,(len(f.data.vertices),1)),k)) for f,k in((m['balls'],'ball'),(m['face'],'face'))]
# ---- zip pulls, laid on the cloth where the zips are
def lay(objs,at,k='steel'):   # objs are modelled on the standing pattern; bring them to where that bit of cloth ended up
    i=np.argsort(((rj-at)**2).sum(1))[:60]; a,c=rj[i],vj[i]; ca,cc=a.mean(0),c.mean(0); U,_,Vt=np.linalg.svd((a-ca).T@(c-cc)); R=(Vt.T@np.diag([1,1,np.sign(np.linalg.det(Vt.T@U.T))])@U.T); w=wj[i[:12]].mean(0)
    for o in objs:
        only(o); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; r=co(o.data).astype('d').copy(); mask.restof(o); setco(o.data,(r-ca)@R.T+cc); add(o,np.tile(w,(len(r),1)),k)
rt=tree(rj,jf)
def pull(at,out,along,s=1.):   # a slider with its tab
    out=V(out).normalized(); along=V(along); along=(along-out*along.dot(out)).normalized(); side=along.cross(out); R=M((side,along,out)).transposed(); at=V(at); P=lambda x,y,z:at+R@V((x*s,y*s,z*s)); return [box('slider',P(0,0,.0026),(.0088*s,.0125*s,.0040*s),.0012,R),box('bridge',P(0,-.0005,.0056),(.0030*s,.0085*s,.0026*s),.0008,R),box('tab',P(0,.0190,.0050),(.0062*s,.0270*s,.0014*s),.0006,R),box('tabend',P(0,.0305,.0052),(.0074*s,.0060*s,.0022*s),.0008,R)]
h=rt.ray_cast(V((0,-.5,1.447)),V((0,1,0))); lay(pull(h[0],h[1] if h[1].y<0 else -h[1],(0,0,-1)),np.array(h[0]))
d=(ink.WR-ink.EL); d/=np.linalg.norm(d); o_=np.array([1.,0,0]); o_=o_-d*(o_@d); o_/=np.linalg.norm(o_); f_=np.cross(o_,d); f_=f_ if f_[1]<0 else -f_; a_=math.radians(38); dr=math.cos(a_)*o_+math.sin(a_)*f_
for k in(1,-1):
    c=ink.EL+d*(.552-.2762-.020); g_=np.array([k,1,1]); h=rt.ray_cast(V((c+dr*.2)*g_),V(-dr*g_)); lay(pull(h[0],V(dr*g_),V(-d*g_),.72),np.array(h[0]))
for path,w0,bi in LOCKS:
    _,j,_=kd.find(V(path[-1])); w1=wj[j]; w0=.45*HD+.35*one('neck')+.20*w0
    q=locks.lock('lock',path,R_L*(1.04-.05*(bi%3)),bi+3); t=np.repeat(np.arange(locks.NR)/(locks.NR-1),locks.NS); t=np.clip((t-.10)/.55,0,1)[:,None]; add(q,w0*(1-t)+w1*t,'hair')
# ---- boots with a rubber sole
f=shell(body,'boot',lambda v,n:.0140+.004*ss(.05,.09,v[:,2]),[(lambda c:True,(0,0,.165),(0,0,1))],.0050,40,14); v=co(f.data).astype('d'); s=1 if v[:,0].mean()>0 else -1; v[:,2]=np.maximum(v[:,2],.004); g2=f.copy(); g2.data=f.data.copy(); S.collection.objects.link(g2); q=v.copy(); q[:,0]*=-1
from mathutils.geometry import convex_hull_2d
low=v[v[:,2]<.03][:,:2]; hull=np.array([low[i] for i in convex_hull_2d([V(p) for p in low])]); per=np.r_[0,np.cumsum(np.linalg.norm(np.roll(hull,-1,0)-hull,axis=1))]; T=np.linspace(0,per[-1],121)[:-1]; HX=np.r_[hull,hull[:1]]; ring=np.stack([np.interp(T,per,HX[:,0]),np.interp(T,per,HX[:,1])],1)
for _ in range(3): ring=(np.roll(ring,1,0)+ring*2+np.roll(ring,-1,0))/4
for o,u,k in((f,v,1),(g2,q,-1)):
    setco(o.data,u); o.data.flip_normals() if k<0 else None; mask.restof(o); wb=near(u,body,W); setco(o.data,carry(u,wb,B)); add(o,wb,'boot'); R=ring*[k,1]; cc=R.mean(0); lug=np.where((np.arange(120)//4)%2,1.0,.965); vs=[]
    for z_,sc,l in((.019,.985,0),(.0185,1.045,0),(.016,1.062,0),(-.004,1.066,0),(-.006,1.066,1),(-.022,1.055,1),(-.024,1.035,1)): e=(R-cc)*(sc*lug[:,None] if l else sc)+cc; vs+=[(p[0],p[1],z_) for p in e]
    n_=7; fs=[(j*120+i,j*120+(i+1)%120,(j+1)*120+(i+1)%120,(j+1)*120+i) for j in range(n_-1) for i in range(120)]+[tuple(range(120))[::-1],tuple(range((n_-1)*120,n_*120))]; o=mesh('sole',vs,fs if k*s<0 else [t[::-1] for t in fs],False); rigid(o,one('foot.'+('L' if cc[0]>0 else 'R')),'sole')
for o,mat in ([] if UP else chair()):
    only(o); [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; mask.restof(o); add(o,np.ones((len(o.data.vertices),1)),{'chairpad':'seatpad','chrome':'steel','black':'black'}[mat],['root'])
# ---- a plain shirt under the jacket, so no gap shows at the waist
bs=smooth(torso(b),bed,40,.5)+normals(body.data)*.010; o=body.copy(); o.data=body.data.copy(); o.name='shirt'; o.parent=None; o.modifiers.clear(); S.collection.objects.link(o); setco(o.data,bs); mask.restof(o); setco(o.data,carry(bs,W,B)); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for i,q in enumerate(list(bm.verts)) if not(abs(b[i,0])<.19 and .90<b[i,2]<1.16)],context='VERTS'); bm.to_mesh(o.data); bm.free(); o['ink']='shirt'; [setattr(q,'use_smooth',True) for q in o.data.polygons]; done.append(o)
# ---- his bare hands, straight from the body
o=body.copy(); o.data=body.data.copy(); o.name='hands'; o.parent=None; o.modifiers.clear(); S.collection.objects.link(o); setco(o.data,carry(b,W,B)); a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',b.astype('f').ravel()); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[q for i,q in enumerate(list(bm.verts)) if not(abs(b[i,0])>.33 and b[i,2]<.985)],context='VERTS'); bm.to_mesh(o.data); bm.free(); o['ink']='skin'; done.append(o)
# ---- the trouser legs keep clear of the boots
qt=co(tro.data).astype('d').copy(); rt2=rest(tro.data); et=edges(tro.data); lowleg=np.nonzero(rt2[:,2]<.26)[0]
if not UP:   # the bent knee pulls the trouser legs up. Let them down again, over the boots
    for k in(1,-1): m_=rt2[:,0]*k>0; up_=np.median(qt[m_&(rt2[:,2]<.106),2])-.112; qt[m_,2]-=up_*ss(.52,.13,rt2[m_,2]); print('LEG',k,'let down %.0f mm'%(1e3*up_))
for r_ in range(3):
    for o in[o for o in done if o['ink']=='boot']:
        T_b=tree(co(o.data).astype('d'),polys(o))
        for i in lowleg:
            q=T_b.find_nearest(V(qt[i]),.05)
            if q[0] is None: continue
            n_=np.array(q[1]); d_=(qt[i]-np.array(q[0]))@n_
            if -.03<d_<.0072 and n_[2]<.8: qt[i]+=n_*(.0072-d_)
    if r_<2: qt=smooth(qt,et,6,.5,~((rt2[:,2]<.25)))
if UP:   # no tongue of cloth over the instep: round the shaft of the boot the hem stays a hem
    for k,o in zip((1,-1),[o for o in done if o['ink']=='boot']):
        bv=co(o.data).astype('d'); br=rest(o.data); c=bv[(br[:,2]>.11)&(br[:,2]<.16)].mean(0)[:2]; m_=(rt2[:,2]<.24)&(rt2[:,0]*np.sign(br[:,0].mean())>0)&(np.linalg.norm(qt[:,:2]-c,axis=1)<.24); q=qt[m_,:2]-c; d=np.linalg.norm(q,axis=1); R0=np.median(d[rt2[m_,2]<.125]); f=np.minimum(1,1.32*R0/np.maximum(d,1e-6)); w=ss(.24,.15,rt2[m_,2]); qt[m_,:2]=c+q*(1-w+w*f)[:,None]; print('HEM',k,'round',c.round(3),'median %.3f, widest was %.3f'%(R0,d.max()))
if True:   # and it falls as one clean tube: towards the hem the folds fade into a smooth curve round the leg, clear of the boot all the way
    LOW=.40 if UP else .30
    for o in[o for o in done if o['ink']=='boot']:
        bv=co(o.data).astype('d'); br=rest(o.data); c=bv[(br[:,2]>.11)&(br[:,2]<.16)].mean(0)[:2]; m_=np.nonzero((rt2[:,2]<LOW)&(rt2[:,0]*np.sign(br[:,0].mean())>0))[0]; q=qt[m_,:2]-c; d=np.linalg.norm(q,axis=1); an=np.arctan2(q[:,1],q[:,0]); u=(rt2[m_,2]-.10)/(LOW-.10)
        F=np.stack([g(h*an)*u**p_ for h in range(4) for g in((np.cos,np.sin) if h else (np.cos,)) for p_ in range(3)],1)
        def fit(y,mean=False):
            ok=np.ones(len(y),bool)
            for _ in range(4): k_=np.linalg.lstsq(F[ok],y[ok],rcond=None)[0]; e=abs(F@k_-y); ok=e<2.2*np.median(e)+1e-4
            return (F@k_,F[:,:3]@k_[:3]) if mean else F@k_
        # straight down to the boot, not flared, with a few soft folds where the cloth stands on the instep: slanting half moons, now in front, now behind. What the cloth did by itself stays, a little calmer
        (R_,Rm),Z_=fit(d,True),fit(qt[m_,2]); z_=rt2[m_,2]; own=np.clip(d-R_,-.0045,.0045)*.75*ss(.112,.150,z_); R_=np.interp(z_,[.10,.17,.26,.40],[.0720,.0700,.0700,.0735])*(1+(R_/Rm-1)*np.interp(z_,[.10,.30],[.45,1.])); rnd=np.random.default_rng(5 if br[:,0].mean()>0 else 8); f_=np.zeros(len(m_))
        for i,z0 in enumerate((.146,.188,.226,.285)):
            psi=(1.57 if i%2 else -1.57)*np.sign(br[:,1].mean()-c[1]+1e-9)+rnd.uniform(-.9,.9); tilt,phi,s_=rnd.uniform(.012,.026),psi+rnd.choice((-1,1))*rnd.uniform(.9,1.6),rnd.uniform(.0085,.0125); h_=z_-(z0+rnd.uniform(-.008,.008))-tilt*np.cos(an-phi); f_+=(.0062-.0010*i)*(np.exp(-(h_/s_)**2)-.50*np.exp(-((h_-1.8*s_)/(1.2*s_))**2))*ss(-.15,.95,np.cos(an-psi))
        f_*=ss(.108,.126,z_)*ss(LOW,LOW-.08,z_); T_b=tree(bv,polys(o)); w=ss(LOW-.01,.16,rt2[m_,2]); a_=np.stack([np.cos(an),np.sin(an)],1)
        for i in range(len(m_)):   # clear of the boot
            h=T_b.ray_cast(V((*(c+a_[i]*.4),Z_[i])),V((*-a_[i],0)),.4)
            if h[0] is not None and rt2[m_[i],2]<.20: R_[i]=max(R_[i],np.linalg.norm(np.array(h[0])[:2]-c)+.009)
        was_=qt[m_].copy(); qt[m_,:2]=c+a_*(d*(1-w)+(R_+own)*w+f_)[:,None]; qt[m_,2]=qt[m_,2]*(1-w)+Z_*w; print('HEMS OF THE TROUSERS %d points, moved at most %.1f mm, radius %.3f to %.3f'%(len(m_),1e3*np.linalg.norm(qt[m_]-was_,axis=1).max(),R_.min(),R_.max()))
    qt=smooth(qt,et,3,.5,~(rt2[:,2]<.24)|(rt2[:,2]<.112))
setco(tro.data,qt)
jac,wj=hem(jac,wj,cuffs=True); add(jac,wj,'jacket'); tro,wt=hem(tro,wt,.012,.0026); add(tro,wt,'trousers')
for o in list(bpy.data.objects):
    if o not in done and o!=rig: bpy.data.objects.remove(o)
print('PIECES',len(done),'points',sum(len(o.data.vertices) for o in done),'%.0f s'%(time.time()-T0)); bpy.ops.wm.save_as_mainfile(filepath=OUT+'/him3.blend')
if __name__=='__main__': shots(P_+'/tests/'+HIM,{'a':(18,.10),'b':(-62,.08),'c':(150,.14)},(900,1150),1.55,.70); shots(P_+'/tests/'+HIM+'h',{'a':(10,.06),'b':(70,.05),'c':(158,.2)},(900,900),.62,1.15)
