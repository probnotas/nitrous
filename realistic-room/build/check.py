# how far each object is from the photo:  python3 check.py _r4
import sys, numpy as np, cv2
R_='../renders/'; d=np.load(R_+'_id.npz'); ID=d['id']; nm=list(d['names']); IH,IW=ID.shape
s=cv2.imread('../../room.png')[...,::-1].astype('f4')/255; P=np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4)
for f in sys.argv[1:]:
    R=np.load(R_+f+'.npy').astype('f4'); R=R if R.shape[0]==IH else cv2.resize(R,(IW,IH)); l=np.log(np.maximum(R.mean(2),1e-3)/np.maximum(P.mean(2),1e-3)); out=[]
    for i,n in enumerate(nm):
        m=ID==i
        if i and m.sum()>1500: out.append('%s %+.2f'%(n[3:],np.median(l[m])))
    print(f,'all %+.3f |'%np.median(l),', '.join(out))
