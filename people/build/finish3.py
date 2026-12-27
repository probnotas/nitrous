# finish3.py NAME OUT [size]   [BASE=full for the picture at the synth]   Turns the clean light picture into the website's webp. What lies between the pieces is filled in, so no dark lines creep in from far away
import sys,json,numpy as np,cv2,os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+os.environ.get('HIM','him3')+'/'; tag,out=sys.argv[1:3]; a=np.load(P+tag+'_clean.npy').astype('f'); lit=np.load(P+tag+'_lit.npy'); on=(lit.sum(2)>0).astype('u1'); on=cv2.erode(on,np.ones((3,3)),iterations=2); G=lambda a:np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
def fill(a,m):   # half the size, fill that, blow it up again
    if min(a.shape[:2])<4: return a
    h,w=a.shape[:2]; k=m[...,None].astype('f'); s=cv2.resize(a*k,((w+1)//2,(h+1)//2),interpolation=cv2.INTER_AREA); c=cv2.resize(m.astype('f'),((w+1)//2,(h+1)//2),interpolation=cv2.INTER_AREA); s=fill(s/np.maximum(c,1e-5)[...,None],c>1e-4); return a*k+cv2.resize(s,(w,h),interpolation=cv2.INTER_LINEAR)*(1-k)
col=np.load(P+tag+'_col.npy').astype('f'); skin=((col.max(2)<.36)&(col[...,0]>1.45*col[...,2])&(col[...,0]>.035)).astype('f'); skin=cv2.GaussianBlur(cv2.medianBlur(skin,5),(0,0),2)[...,None]
a=np.maximum(a,0); w=a/np.maximum(col,.012); g=w.mean(2,keepdims=True); g2=np.maximum(g,.42); a=a*(1-skin)+col*(g2+(w-g)*.30*g2/np.maximum(g,1e-3))*skin   # the light his synth throws on his fingers stays soft
if os.path.exists(P+'cloth.npy'):   # deep in a fold, where cloth lies on cloth, no light gets at all. Real cloth is never pitch black there, and when he moves such a spot looks like dirt: it is lifted towards the light around it
    N=a.shape[0]; T=np.load(P+'cloth.npy')*N-.5; k=np.zeros((N,N),'u1'); cv2.fillPoly(k,[t for t in np.round(T*16).astype('i4')],1,shift=4) if len(T)<10 else [cv2.fillConvexPoly(k,t,1,shift=4) for t in np.round(T*16).astype('i4')]; k=(k>0)&(cv2.erode((col.sum(2)>0).astype('u1'),np.ones((3,3)),iterations=2)>0)
    q=N//4; sm=lambda x:cv2.resize(x.astype('f'),(q,q),interpolation=cv2.INTER_AREA); b=lambda x,s:cv2.GaussianBlur(x,(0,0),s*q/768); m=sm(k)
    W=k|((col.min(2)>.40)&(cv2.erode((col.sum(2)>0).astype('u1'),np.ones((3,3)),iterations=2)>0)); mw=sm(W); big=lambda x:cv2.resize(x,(N,N),interpolation=cv2.INTER_LINEAR)   # W: everything white on him, the mask too
    def around(x,least):   # how strong x is around here, not counting the dark spots themselves
        v=sm(x*W); near=b(v,22)/np.maximum(b(mw,22),1e-3)
        for _ in range(4): g=mw*((v/np.maximum(mw,1e-3))>least*near); near=b(v*g,22)/np.maximum(b(mw*g,22),1e-3)
        return big(near)
    if os.environ.get('BASE'):   # BASE=full: where he holds his arms to his sides no light got in, and that shows as black patches when he straightens up. So do the spots where a lock touched the neck of his mask. They take the light of that other picture, as strong as it is around them
        f=np.load(P+os.environ['BASE']+'_clean.npy').astype('f'); x=f.mean(2)/np.maximum(col.mean(2),.03); l=around(x,.62); t=x/np.maximum(l,1e-3); f=np.where((W&(t<.62))[...,None],col*(l*(.62-(.62-t)*.35))[...,None],f)   # its own folds lightened first
        r=np.minimum(a.mean(2)/np.maximum(f.mean(2),.02),1.6); l=around(r,.72); h=np.clip((.80-r/np.maximum(l,1e-3))/.35,0,1)*W; d=N//3072*9|1; h=cv2.GaussianBlur(cv2.dilate(h.astype('f'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))),(0,0),N/3072*4)[...,None]*W[...,None]
        a=a*(1-h)+f*l[...,None]*.86*h; on=((on>0)|(h[...,0]>.5)).astype('u1'); print('ARMS',' %.1f%% of his white cloth took the light of'%(100*(h[W]>.5).mean()),os.environ['BASE'])
    w=a.mean(2)/np.maximum(col.mean(2),.03); near=around(w,.62); t=w/np.maximum(near,1e-3); d=max(3,N//3072*13)
    c,piece,size,_=cv2.connectedComponentsWithStats((W&(t<.20)).astype('u1')); small=size[:,4]<9000*(N/3072)**2; small[0]=False   # only spots: the inside of a cuff is dark all over, and stays so
    spot=cv2.dilate(small[piece].astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))); whole=fill(w[...,None].repeat(3,2),W&(spot<1))[...,:1]; s=cv2.GaussianBlur(spot.astype('f'),(0,0),N/3072*3.5)[...,None]*W[...,None]   # a black spot gets the light of the cloth around it
    shade=np.clip((cv2.GaussianBlur(np.minimum(t,1),(0,0),N/3072*26)-.42)/.25,0,1); up=np.where(k&(t<.62),1+((.62-(.62-t)*.6)/np.maximum(t,.05)-1)*shade,1).astype('f')[...,None]; a=a*up*(1-s)+col*whole*.96*s; on=((on>0)|(W&(spot>0))).astype('u1')                                                                   # a shadow stays a shadow, only softer
    t=a.mean(2)/np.maximum(col.mean(2),.03)/np.maximum(near,1e-3); d=N//3072*39|1; least=.70*cv2.morphologyEx(np.minimum(t,1.2).astype('f'),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))); u=(W&(t<least))[...,None]; a=np.where(u,col*(near*least)[...,None],a); on=((on>0)|u[...,0]).astype('u1')   # a hairline of a fold is never much darker than the cloth on both sides of it, or it looks like a crack
    print('FOLDS',' %.2f%% of the cloth had no light, now it has'%(100*(spot[W]>0).mean()))
K=float(os.environ.get('K','1.35')); TOP=float(os.environ.get('TOP','.60'))
L=np.log(a.mean(2)+.012).astype('f'); m=(on>0).astype('f'); b=lambda x:cv2.GaussianBlur(x,(0,0),a.shape[0]/3072*6); lo=b(L*m)/np.maximum(b(m),1e-3); a=a*np.exp(np.clip((L-lo)*(K-1),-.35,.22)*m*(1-1.6*skin[...,0]))[...,None]   # seams, stitching and mesh a touch stronger, as a sharp lens shows them
Y=a.max(2); a=a*np.where(Y>TOP,(TOP+(.97-TOP)*(1-np.exp(-(Y-TOP)/(.97-TOP))))/np.maximum(Y,1e-6),1)[...,None]   # the brightest cloth rolls off gently and keeps its folds
a=fill(a,on>0)[::-1].copy(); W=P+'wipe.json'
for u0,v0,u1,v1 in (json.load(open(W)) if os.path.exists(W) else []):   # small dark creases that should not be there, as boxes on the picture (0 to 1, from the top left): lifted to the cloth around them
    N=a.shape[0]; e=.006; y0,y1,x0,x1=[int(q*N) for q in(v0-e,v1+e,u0-e,u1+e)]; c=a[y0:y1,x0:x1]; q=cv2.GaussianBlur(cv2.morphologyEx(cv2.medianBlur(c.astype('f'),5),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))),(0,0),5); k=np.zeros(c.shape[:2],'f'); r=int(e*N); k[r:-r,r:-r]=1; k=cv2.GaussianBlur(k,(0,0),r*.45)[...,None]; a[y0:y1,x0:x1]=c*(1-k)+np.maximum(c,q)*k
n=int(sys.argv[3]) if len(sys.argv)>3 else a.shape[0]; a=cv2.resize(a,(n,n),interpolation=cv2.INTER_AREA) if n!=a.shape[0] else a
cv2.imwrite(out,(G(a[...,::-1]).clip(0,1)*255+.5).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,int(os.environ.get('Q','88'))]); print(tag,a.shape,os.path.getsize(out)//1024,'KB, used %.0f%%'%(100*on.mean()))
