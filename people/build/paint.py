# paint.py TAG SIZE   Draws seams, zips, pockets, mesh dots and tan panels onto the clothes: a colour picture and a height picture for each piece
import sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from lib import *
A=sys.argv[sys.argv.index('--')+1:]; TAG,N=A[0],int(A[1]); bpy.ops.wm.open_mainfile(filepath=P+'/'+TAG+'.blend'); os.makedirs(P+'/tex',exist_ok=True)
TAN=np.array([.72,.645,.505]); ZT=np.array([.735,.615,.40]); WHITE=np.array([.845,.848,.843]); STEEL=np.array([.62,.63,.64])
g=lambda d,w:np.exp(-(d/w)**2)
def line(d,w=.0008): return g(d,w)
def stitch(d,along,w=.0006,p=.0042): return g(d,w)*(np.mod(along/p,1)<.62)
def lens(a,b,la,lb): return 1-(a/la)**2-abs(b)/lb        # >0 inside an eye shape
def dots(a,b,p=.0043,r=.00078):
    i=np.round(b/(p*.866)); a=a-(np.mod(i,2)*.5)*p; return ((a-np.round(a/p)*p)**2+(b-i*p*.866)**2)<r*r
def zipper(d,along,C,Hh,w=.0055):
    k=abs(d)<w; t=np.mod(along/.0034,1)<.55; C[k]=np.where(t[k][:,None],STEEL*1.15,STEEL*.55); Hh[k]+=np.where(t[k],.0012,.0002); e=(abs(d)>w)&(abs(d)<w*1.8); Hh[e]-=.0003
def arms(p):
    x=abs(p[:,0]); a=x-(.19+(1.42-p[:,2])*.33); q=np.array([.117,-.010,-.250]); L=np.linalg.norm(q); q/=L; d=np.stack([x-.185,p[:,1]-.055,p[:,2]-1.425],1); s=d@q; r=d-s[:,None]*q; o=np.array([.906,0,.424]); return a,s,r@o,r[:,1]  # armhole, along arm, outward, back
def jacket(p,n):
    x,y,z=p.T; X=abs(x); C=np.tile(WHITE,(len(p),1)); H=np.zeros(len(p)); a,s,out,back=arms(p); body=(a<.004)|(z<1.12)&(X<.27); f=(n[:,1]<0)&body; b=(n[:,1]>=0)&body; sl=~body
    xin=np.where(f,.112,.138)+.85*abs(z-1.372); tan=body&(X>xin)&(z>1.27)&(z<1.47); C[tan]=TAN; H-=.0010*tan; H+=.0012*line(X-xin,.0016)*body*(z>1.27)*(z<1.47)
    per=f&(z>1.297)&(X>.032)&(X<xin-.004)&(z<1.50); k=per&dots(x,z); C[k]=.62*WHITE; H-=.0008*k
    band=f&(z>1.276)&(z<1.294)&(X>.030); H+=.0010*band; 
    for q in(1.2785,1.2915): C*=(1-.16*(stitch(z-q,x)*f*(X>.032)))[:,None]
    t2=f&(X>.0105)&(X<.031); C[t2]=ZT; H+=.0007*t2
    for q in(.0128,.0288): C*=(1-.22*(stitch(X-q,z)*f))[:,None]
    m=f&(X<.0105); cc,hh=C[m],H[m]; zipper(x[m],z[m],cc,hh); C[m],H[m]=cc,hh
    H-=.0014*line(a-.004,.0012)*(z>1.12); C*=(1-.10*line(a-.004,.0012)*(z>1.12))[:,None]; H-=.0010*line(y-.035-.05*(z-1.1),.0011)*body*(z<1.26)
    H-=.0010*line(X-(.075+.35*(z-1.05)**2*4),.0010)*b*(z<1.40)*(z>.90); H-=.0009*line(z-1.36,.001)*b; H+=.0008*body*(z<.905); C*=(1-.12*stitch(z-.905,x)*body)[:,None]
    pad=sl&(out>-.012)&(s>.008)&(s<.128); H+=pad*(.0052*abs(np.sin(np.pi*(s-.008)/.024))**.55); e=np.clip(1-(back/.048)**2,0,1); lim=.142+.118*np.sqrt(e); pan=sl&(out>-.004)&(s>=.134)&(s<lim)&(abs(back)<.047); H+=pan*(.0036*abs(np.sin(np.pi*(back+.047)/.0188))**.5); H+=.0011*line(s-lim,.0014)*sl*(out>-.01)*(s>.13); H-=.0012*line(s-.131,.0012)*sl
    k=lens(back*.6+out*-.8-.004,s-.286,.046,.0150)*(back>-.012)*sl; C[k>0]=TAN*.95; H-=.0016*(k>0); H+=.0010*line(k,.12)*sl*(s>.24)*(s<.33)
    fo=np.array([.101,-.085,-.25]); L=np.linalg.norm(fo); fo/=L; d=np.stack([X-.403,y+.040,z-.925],1); u=d@fo; r=d-u[:,None]*fo; q=r[:,1]*.8+r[:,2]*.2; m=sl&(u>-.118)&(u<-.018)&(r[:,0]>0); cc,hh=C[m],H[m]; zipper(q[m],u[m],cc,hh,.0042); C[m],H[m]=cc,hh; H+=.0008*sl*(u>-.020)
    return C,H,np.where((abs(x)<.0055)&f,.35,.46)
def trousers(p,n):
    x,y,z=p.T; X=abs(x); C=np.tile(WHITE,(len(p),1)); H=np.zeros(len(p)); f=n[:,1]<0; cx=.155; k=lens(X-cx,z-(.512+1.6*(X-cx)**2+.12*(X-cx)),.066,.0135)*f; C[k>0]=TAN; H-=.0014*(k>0); H+=.0010*line(k,.14)*f*(abs(z-.51)<.04)
    H-=.0011*line(y-.03-.05*ss(.6,.2,z),.0012)*(X>.1); C*=(1-.10*stitch(y-.036-.05*ss(.6,.2,z),z)*(X>.12))[:,None]; H-=.0009*line(X-.012,.001)*f*(z>.86); H+=.0008*(z<.085); C*=(1-.12*stitch(z-.088,x+y))[:,None]; H-=.0009*line(z-.60-.1*(X-.15),.001)*f; return C,H,np.full(len(p),.55)
def eye(p): X=abs(p[:,0])-.0345; Z=p[:,2]-1.6865; c,s=math.cos(math.radians(24)),math.sin(math.radians(24)); u,w=X*c+Z*s,-X*s+Z*c; return u,w
def mask(p,n):
    x,y,z=p.T; X=abs(x); f=y<-.028; C=np.tile(WHITE,(len(p),1)); H=np.zeros(len(p)); u,w=eye(p); r=np.sqrt((u/.0262)**2+(w/np.where(w>0,.0112,.0138))**2)
    hole=f&(r<1); C[hole]=[.055,.032,.026]; ib=hole&(((u+.002)/.0105)**2+((w+.001)/.0062)**2<1); C[ib]=[.23,.20,.18]; ir=hole&((u+.002)**2+(w+.001)**2<.0046**2); C[ir]=[.02,.012,.01]; H-=.0060*ss(1.04,.90,r)*f; H+=.0030*np.exp(-((r-1.16)/.12)**2)*f; H+=.0013*np.exp(-((r-1.62)/.07)**2)*f
    top=1.727-.35*X**2/.05+.004*np.cos(x*60); H+=.0013*line(z-top,.0014)*f*(X<.066); 
    for q in(0,.040): H+=.0010*line(X-q-.04*(z-1.75)*(q>0),.0011)*f*(z>top)*(z<1.80); C*=(1-.08*stitch(X-q-.003,z)*f*(z>top))[:,None]
    for i in range(4):
        cx=.0170+.0004*i; cz=1.6300-.0082*i; a=(X-cx); b=(z-cz)-.38*a; k=f&(abs(a)<.0064)&(abs(b)<.00125*np.sqrt(np.clip(1-(a/.0064)**2,0,1))+.0002); C[k]=[.30,.30,.30]; H-=.0022*k; H+=.0006*g(b,.0026)*(abs(a)<.0078)*f*(~k)
    jaw=.050+.35*(z-1.60); H+=.0014*line(X-jaw,.0014)*f*(z<1.672)*(z>1.565); k=(X>jaw+.004)&(z<1.70)&(z>1.54)&dots(y*1.0+X*.4,z,p=.0036,r=.00062); C[k]*=.62; H-=.0008*k; return C,H,np.full(len(p),.50)
def hood(p,n):
    x,y,z=p.T; C=np.tile(WHITE,(len(p),1)); H=np.zeros(len(p)); up=(z>1.60); H-=.0010*line(x,.0010)*up
    for q in(.0055,): C*=(1-.20*stitch(abs(x)-q,y+z)*up)[:,None]; H+=.0005*(abs(x)<q)*up
    H-=.0009*line(z-1.665-.25*(y-.02),.0011)*(abs(x)>.02); return C,H,np.full(len(p),.68)
def suit(p,n):
    x,y,z=p.T; X=abs(x); C=np.tile(np.array([.85,.856,.862]),(len(p),1)); H=np.zeros(len(p)); a,s,out,back=arms(p); body=(a<.004)|(z<1.12)&(X<.27); f=(n[:,1]<0)&body; b=(n[:,1]>=0)&body
    pl=f&(X<.019)&(z>.86); H+=.0013*pl; C*=(1-.13*stitch(X-.0168,z)*f*(z>.86))[:,None]; H-=.0009*line(X-.0195,.0009)*f*(z>.86)
    def pocket(u,v,w,h,on):
        k=on&(abs(u)<w)&(abs(v)<h); H[k]+=.0014; e=np.maximum(abs(u)-w,abs(v)-h); H[on]-=.0008*g(e[on],.0010); C[on]*=(1-.13*stitch(e[on]+.0028,(u+v)[on]))[:,None]
    pocket(X-.098,z-1.255,.048,.055,f); k=f&(abs(X-.098)<.050)&(abs(z-1.303)<.013); H[k]+=.0012; H-=.0010*line(z-1.2895,.0009)*f*(abs(X-.098)<.050)
    sd=(z<.80)&(X>.12); pocket(y-.035,z-.655,.062,.075,sd&(n[:,0]*np.sign(x)>.35)); H-=.0011*line(y-.02-.45*(z-.93)*0-.6*(.99-z).clip(0),.0012)*(z<.99)*(z>.84)*(X>.10)*f
    w=body&(abs(z-1.092)<.017); H+=.0010*w; C*=(1-.12*(stitch(z-1.108,x)+stitch(z-1.076,x))*body)[:,None]; H-=.0013*line(a-.004,.0012)*(z>1.12); C*=(1-.10*stitch(a+.002,z)*(z>1.12))[:,None]
    H-=.0010*line(z-1.375-.12*(X-.1)*0,.0011)*b; H-=.0010*line(y-.035,.0011)*(X>.10)*(z<1.24); H-=.0009*line(x,.0010)*b*(z<1.375); C*=(1-.12*stitch(z-.095,x+y)*(z<.2))[:,None]; return C,H,np.full(len(p),.82)
PAINT={'jacket':jacket,'trousers':trousers,'mask':mask,'hood':hood,'suit':suit}
def raster(uv,tri,vals,N):   # carries the pattern position of every spot on the cloth into the flat picture
    out=np.zeros((N,N,vals.shape[1]),'f'); hit=np.zeros((N,N),bool); U=uv*N-.5
    for t in range(len(tri)):
        q=U[t]; x0,y0=np.floor(q.min(0)-1).astype(int).clip(0,N-1); x1,y1=np.ceil(q.max(0)+1).astype(int).clip(0,N-1); X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(q[1,1]-q[2,1])*(q[0,0]-q[2,0])+(q[2,0]-q[1,0])*(q[0,1]-q[2,1])
        if abs(d)<1e-9: continue
        a=((q[1,1]-q[2,1])*(X-q[2,0])+(q[2,0]-q[1,0])*(Y-q[2,1]))/d; b=((q[2,1]-q[0,1])*(X-q[2,0])+(q[0,0]-q[2,0])*(Y-q[2,1]))/d; c=1-a-b; e=1.0/max(abs(d)**.5,1); k=(a>-e)&(b>-e)&(c>-e); inside=(a>=0)&(b>=0)&(c>=0); k&=inside|~hit[Y,X]
        v=vals[tri[t]]; out[Y[k],X[k]]=a[k][:,None]*v[0]+b[k][:,None]*v[1]+c[k][:,None]*v[2]; hit[Y[k],X[k]]=True
    return out,hit
import time
for o in list(bpy.data.objects):
    k=o.get('mat')
    if k not in PAINT: continue
    t0=time.time(); me=o.data; r=np.empty(len(me.vertices)*3,'f'); me.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3); posed=co(me).copy(); setco(me,r); nr=normals(me).copy()
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='uv'); only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70),island_margin=.004,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    me.calc_loop_triangles(); T=len(me.loop_triangles); lt=np.empty(T*3,'i'); me.loop_triangles.foreach_get('loops',lt); vt=np.empty(T*3,'i'); me.loop_triangles.foreach_get('vertices',vt); uv=np.empty(len(me.loops)*2,'f'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)[lt].reshape(-1,3,2); vt=vt.reshape(-1,3)
    G,hit=raster(uv,vt,np.concatenate([r,nr],1),N); C=np.tile(WHITE,(N*N,1)).reshape(N,N,3).astype('f'); H=np.zeros((N,N),'f'); R=np.full((N,N),.6,'f'); c,h,ro=PAINT[k](G[hit][:,:3].astype('d'),G[hit][:,3:].astype('d')); C[hit]=c; H[hit]=h; R[hit]=ro
    np.savez_compressed(P+'/tex/%s_%s.npz'%(TAG,k),C=(C.clip(0,1)*255).astype('u1'),H=H.astype('f2'),R=(R*255).astype('u1')); setco(me,posed)
    for nm,arr,cs in((k+'_c',np.dstack([C,np.ones((N,N))]),'sRGB'),(k+'_h',np.dstack([H*50+.5]*3+[np.ones((N,N))]),'Non-Color'),(k+'_r',np.dstack([R]*3+[np.ones((N,N))]),'Non-Color')):
        im=bpy.data.images.new(TAG+'_'+nm,N,N,float_buffer=nm.endswith('_h')); im.colorspace_settings.name=cs; im.pixels.foreach_set(arr.astype('f').ravel()); im.filepath_raw=P+'/tex/%s_%s.%s'%(TAG,nm,'exr' if nm.endswith('_h') else 'png'); im.file_format='OPEN_EXR' if nm.endswith('_h') else 'PNG'; im.save()
    print('PAINTED',o.name,'%.0f s'%(time.time()-t0),'used %.0f%%'%(hit.mean()*100))
bpy.ops.wm.save_as_mainfile(filepath=P+'/'+TAG+'.blend')
