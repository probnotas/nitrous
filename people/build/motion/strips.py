# strips.py OUT take[:from-to] ...   One row per recording: poses through time, plus the path walked from above
import numpy as np, cv2, sys, os
P=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); out=sys.argv[1]; T=sys.argv[2:]; N=17; W,H=104,150; rows=[]
for a in T:
    k,_,r=a.partition(':'); z=np.load(P+'/mocap/npz/%s.npz'%k); X=z['X']; n=[str(x) for x in z['names']]; par=z['par']; fps=float(z['fps']); 
    if r: s,e=[float(v) for v in r.split('-')]; X=X[int(s*fps):int(e*fps)]
    h=n.index('Hips'); L,R=n.index('LeftUpLeg'),n.index('RightUpLeg'); im=np.full((H,N*W+H,3),250,'u1'); d=(X[:,L]-X[:,R])[:,[0,2]].mean(0); d/=np.linalg.norm(d)+1e-9
    # facing at the start: look from the front, a bit to the side
    d0=(X[:20,L]-X[:20,R])[:,[0,2]].mean(0); d0/=np.linalg.norm(d0)+1e-9; f=np.array([-d0[1],d0[0]]); a0=np.arctan2(f[0],f[1])+.45; ax=np.array([np.cos(a0),0,-np.sin(a0)])
    s=72.
    for i in range(N):
        q=int((i+.5)*len(X)/N); p=X[q]; c=p[h]; u=((p-c)@ax)*s+W*(i+.5); v=H-8-p[:,1]*s
        for j in range(len(n)):
            if par[j]<0: continue
            col=(200,90,20) if n[j].startswith('L') and not n[j].startswith('Lower') else (30,30,210) if n[j].startswith('R') else (40,40,40); th=1 if any(x in n[j] for x in('Finger','Thumb','Index','_end')) else 2
            if 'Thumb' in n[j] or 'Index' in n[j]: continue
            cv2.line(im,(int(u[par[j]]),int(v[par[j]])),(int(u[j]),int(v[j])),col,th,cv2.LINE_AA)
        hd=n.index('Head_end') if 'Head_end' in n else n.index('Head'); cv2.circle(im,(int(u[hd]),int(v[hd])),6,(40,40,40),1,cv2.LINE_AA); cv2.putText(im,'%.1f'%(q/fps+(float(r.split('-')[0]) if r else 0)),(W*i+4,H-1),0,.32,(120,120,120),1,cv2.LINE_AA)
    g=X[:,h][:,[0,2]]; m=(g.max(0)+g.min(0))/2; sc=min(26.,(H-14)/max(np.ptp(g,0).max(),.1)); q=((g-m)*sc*[1,1]+[N*W+H/2,H/2]).astype(int); cv2.polylines(im,[q.reshape(-1,1,2)],False,(150,60,150),1,cv2.LINE_AA); cv2.circle(im,tuple(int(x) for x in q[0]),3,(0,160,0),-1); cv2.putText(im,'%.1fm'%np.ptp(g,0).max(),(N*W+4,H-4),0,.35,(120,60,120),1,cv2.LINE_AA)
    v=np.linalg.norm(np.diff(g[::6],axis=0),axis=1)*fps/6; cv2.putText(im,'%s  %.0fs  %.1f m/s'%(k,len(X)/fps,np.percentile(v,60)),(4,12),0,.42,(0,0,0),1,cv2.LINE_AA); rows.append(im); rows.append(np.full((2,im.shape[1],3),200,'u1'))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
