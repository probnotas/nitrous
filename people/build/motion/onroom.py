# onroom.py OUT NAME t1,t2,...|a-b/n [x0,y0,x1,y1]   A worker drawn into the picture of the room from the wide camera, moment by moment, to judge posture and whether hands meet the gear
import sys, json; from film import *; from jobs import OUT as CREW
IM=cv2.imread(P+'/../realistic-room/room-final.png'); H_,W_=IM.shape[:2]
def project(v,pos,fwd,up,f,cx,cy):
    r=np.cross(fwd,up); r/=np.linalg.norm(r); u=np.cross(r,fwd); d=v-pos; z=d@fwd; return np.stack([cx+f*(d@r)/z,cy-f*(d@u)/z],1),z
def paint(im,v,pr,off,s,tint=(236,236,234)):
    p,z=project(v,*pr); p=(p-off)*s; t=T0[np.argsort(-z[T0].mean(1))]; a,b,c=v[t[:,0]],v[t[:,1]],v[t[:,2]]; n=nrm(np.cross(b-a,c-a)); vis=((pr[0]-a)*n).sum(1)>-.002; sh=.50+.50*np.clip(n@nrm(np.array([-.25,.85,.45])),0,1)
    for q,g in zip(p[t[vis]],sh[vis]): cv2.fillConvexPoly(im,(q*8).astype('i4'),tuple(float(c*g) for c in tint),cv2.LINE_AA,3)
if __name__=='__main__':
    out,name,ts=sys.argv[1:4]; z=np.load(CREW+name+'.npz'); R=q2m(z['q']); hip=z['hip'].astype('d'); ex=json.loads(str(z['ex'])) if 'ex' in z else {}
    if '/' in ts: r,n=ts.split('/'); a,b=map(float,r.split('-')); ts=np.linspace(a,b,int(n))
    else: ts=[float(x) for x in ts.split(',')]
    pr=eval(open(os.path.dirname(os.path.abspath(__file__))+'/widecam.txt').read(),{'np':np}); tiles=[]; box=[float(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
    for t in ts:
        i=min(len(R)-1,int(t*30)); v=skin(R[i],hip[i]); p,_=project(v,*pr)
        if box is None: c=p.mean(0); hh=max(np.ptp(p[:,1])*.62,60); x0,y0,x1,y1=c[0]-hh*.95,c[1]-hh,c[0]+hh*.95,c[1]+hh
        else: x0,y0,x1,y1=box
        S=430/(y1-y0); M=np.array([[S,0,-x0*S],[0,S,-y0*S]]); im=cv2.warpAffine(IM,M,(int((x1-x0)*S),430),flags=cv2.INTER_AREA if S<1 else cv2.INTER_CUBIC,borderValue=(255,255,255)); paint(im,v,pr,np.array([x0,y0]),S)
        for k in {q.split('.')[0] for q in ex if '.' in q}:
            if ex[k+'.on'][i]>.5: q=np.array([[ex[k+'.x'][i],ex[k+'.y'][i],ex[k+'.z'][i]]]); m=q2m(np.array([[ex[k+'.'+a][i] for a in 'abcd']]))[0]; w={'record':(.15,0,.15),'case':(.21,.11,.14),'board':(.112,.157,.003)}.get(k,(.05,.05,.05)); cor=np.array([(a,b,c) for a in(-1,1) for b in(-1,1) for c in(-1,1)])*w; cp,_=project(q+cor@m.T,*pr); cp=((cp-[x0,y0])*S); cv2.polylines(im,[cv2.convexHull(cp.astype('f4')).astype('i4')],True,(30,30,200),1,cv2.LINE_AA)
        cv2.putText(im,'%.1f'%t,(6,18),0,.55,(0,0,200),1,cv2.LINE_AA); tiles.append(im)
    per=max(1,min(len(tiles),6 if box is None else 3)); w=max(t.shape[1] for t in tiles); tiles=[cv2.copyMakeBorder(t,2,2,2,w-t.shape[1]+2,cv2.BORDER_CONSTANT,value=(255,255,255)) for t in tiles]
    while len(tiles)%per: tiles.append(np.full_like(tiles[0],255))
    cv2.imwrite(out,np.vstack([np.hstack(tiles[i:i+per]) for i in range(0,len(tiles),per)]),[cv2.IMWRITE_JPEG_QUALITY,88])
