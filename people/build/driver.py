# driver.py   His build: a slim racing driver instead of the strong man the free body is. The patterns, the seams and the painting are all drawn on that old body, so it stays as it is.
# slim(rig) moves the shoulders of the skeleton in and gives, for every bone, the map that takes a point of the old body to the slim one. Multiplied into the bones, whatever is carried into a pose comes out slim.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
#            across, front to back (from the middle line)
TRUNK={'hips':(.915,.90),'spine1':(.90,.90),'spine2':(.865,.885),'spine3':(.815,.86)}
#            how thick, seen along the bone
LIMB={'arm':.76,'fore':.82,'leg':.83,'shin':.86,'neck':.90}
IN=.815   # how long the collar bones are now. That takes both arms in, the way they hang stays the same
def slim(rig):
    only(rig); bpy.ops.object.mode_set(mode='EDIT'); E=rig.data.edit_bones; T={}; move={}
    for s in 'LR':
        c=E['clav.'+s]; d=(c.tail-c.head)*(IN-1); move[s]=d.copy()
    old={e.name:(e.head.copy(),e.tail.copy()) for e in E}
    for s in 'LR':
        c=E['clav.'+s]; k=[e.name for e in c.children_recursive]; c.tail=old[c.name][0]+(old[c.name][1]-old[c.name][0])*IN
        for n in k: E[n].head=old[n][0]+move[s]; E[n].tail=old[n][1]+move[s]
    bpy.ops.object.mode_set(mode='OBJECT'); mv=lambda p:M.Translation(V(p))
    for n,(h,t) in old.items():
        b=n.split('.')[0]; s=n[-1] if n[-2:] in('.L','.R') else ''
        if b in TRUNK: x,y=TRUNK[b]; T[n]=mv((0,.030,0))@M.Diagonal((x,y,1,1))@mv((0,-.030,0))
        elif b=='clav': x,y=TRUNK['spine3']; T[n]=mv((0,.030,0))@M.Diagonal((IN,y,1,1))@mv((0,-.030,0))
        elif b in LIMB:
            k=LIMB[b]; d=(t-h).normalized(); R=M([[k*(i==j)+(1-k)*d[i]*d[j] for j in range(3)] for i in range(3)]).to_4x4(); T[n]=mv(h+(move[s] if b in('arm','fore') else V((0,0,0))))@R@mv(-h)
        else: T[n]=mv(move[s]) if s and b not in('foot','toe') else M()
    return T
def maps(body,T): return np.array([T[g.name] for g in body.vertex_groups],'d')
def bones(body,rig,T): return np.array([rig.pose.bones[g.name].matrix@rig.data.bones[g.name].matrix_local.inverted()@T[g.name] for g in body.vertex_groups],'d')
# ---- the cut of the suit: straight, roomy sleeves and legs, like a race suit, instead of a skin that follows every muscle ----
#        along the arm from the shoulder joint, and how wide the sleeve is there (radius, metres). The same for the legs, from the hip joint
SLEEVE=([.00,.08,.16,.27,.40,.50,.56],[.070,.069,.066,.0605,.0560,.0530,.0525])
LEG=([.00,.08,.20,.42,.60,.86],[.118,.116,.107,.092,.086,.086])
# between the legs loose trousers fall straight from the belly to the crotch seam, which sits low. v: points of the old body or of the pattern
def plain(v):
    x,y,z=abs(v[:,0]),v[:,1],v[:,2]; w=ss(.100,.045,x)*ss(.965,.935,z)*ss(.690,.715,z)*ss(.035,.005,y); to=np.interp(z,[.70,.74,.78,.82,.86,.90,.94],[-.028,-.044,-.058,-.070,-.080,-.088,-.095]); o=v.copy(); o[:,1]=y+(to-y)*w; o[:,2]-=.022*ss(.075,.02,x)*ss(.93,.80,z)*ss(.62,.70,z); return o
def axis(p,J,n=11,r=.085):   # nearest spot on the line through the bones: how far along it is, the spot, and the way out from it
    A,B_,C=[np.asarray(q,'d') for q in J]; u=(A-B_)/np.linalg.norm(A-B_); w=(C-B_)/np.linalg.norm(C-B_); P0,P2=B_+u*r,B_+w*r; t=np.linspace(0,1,n)[:,None]; K=np.concatenate([[A],(1-t)**2*P0+2*t*(1-t)*B_+t*t*P2,[C]]); full=np.linalg.norm(np.diff(K,axis=0),axis=1).sum(); sc=(np.linalg.norm(B_-A)+np.linalg.norm(C-B_))/full
    best=np.full(len(p),9.); S_=np.zeros(len(p)); F=np.zeros((len(p),3)); s0=0
    for i in range(len(K)-1):
        d=K[i+1]-K[i]; L=np.linalg.norm(d); d=d/L; q=p-K[i]; t=np.clip(q@d,-9 if i==0 else 0,9 if i==len(K)-2 else L); f=K[i]+t[:,None]*d; k=np.linalg.norm(p-f,axis=1); m=k<best; best[m]=k[m]; S_[m]=(s0+t[m])*sc; F[m]=f[m]; s0+=L
    return S_,F,best
def loose(q,v,part,wide=1.):   # q: the piece on the slim body, v: the same points on the old one
    import ink; out=q.copy(); d=(np.array([.185,.055,1.425])-np.array([.025,.02,1.44]))*(IN-1); J=[j+d for j in(ink.SH,ink.EL,ink.WR)] if part=='jacket' else [ink.HP,ink.KN,ink.AN]; T_=SLEEVE if part=='jacket' else LEG
    for k in(1,-1):
        m=np.nonzero(v[:,0]*k>0)[0]; p=q[m]*[k,1,1]; s,f,r=axis(p,J)
        if part=='jacket': w=ss(-.004,.030,ink.ARM(v[m]))*ss(.02,.13,s)
        else: w=ss(.02,.16,s)*ss(.93,.80,v[m][:,2])
        R=np.interp(s,*T_)*wide; n=(p-f)/np.maximum(r,1e-6)[:,None]; out[m]=(f+n*(r*(1-w)+R*w)[:,None])*[k,1,1]
    return out
if __name__=='__main__':   # a look at him without clothes, before and after
    bpy.ops.wm.open_mainfile(filepath=P_+'/rig.blend'); S=bpy.context.scene; body,rig=bpy.data.objects['BODY'],bpy.data.objects['RIG']; b=co(body.data).astype('d').copy(); W=weights(body); T=slim(rig); rig.hide_render=True; body.modifiers.clear(); body.parent=None
    for p in('seat','stand'):
        pose(rig,p); S.frame_set(40); B=bones(body,rig,T); setco(body.data,carry(b,W,B)); shots(P_+'/tests/slim_'+p,{'a':(0,.05),'b':(-70,.05)},(700,1000),1.95,.9)
    q=carry(b,W,maps(body,T)); w=lambda v,z,x0,x1:(lambda m:v[m])((abs(v[:,2]-z)<.012)&(abs(v[:,0])>=x0)&(abs(v[:,0])<=x1))
    for n,v in(('OLD',b),('SLIM',q)): up=v[(v[:,2]>1.28)&(v[:,2]<1.45)]; ch=w(v,1.30,0,.19); wa=w(v,1.10,0,.19); th=w(v,.75,0,.3); print(n+'BUILD: shoulders %.3f chest %.3f x %.3f waist %.3f x %.3f legs to %.3f'%(np.ptp(up[:,0]) if False else 2*np.sort(abs(w(v,1.36,0,.4)[:,0]))[-3:].mean(),np.ptp(ch[:,0]),np.ptp(ch[:,1]),np.ptp(wa[:,0]),np.ptp(wa[:,1]),abs(th[:,0]).max()))
