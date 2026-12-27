# hsheet.py OUT name...   A film strip of his time away from the desk, seen from the wide camera's side, plus a map
import sys; from him import *; from film import row; from floor import chart; import cv2
out,*N=sys.argv[1:]; N=N or list(V); rows=[]; L=[]
for n in N:
    c,m,ch=load(n); k=len(c); print(n,round(k/30,1),'s',[(q[0],round(q[1],1),round(q[2],1)) for q in m]); L.append(ground(c)[0]); parts=max(1,round(k/30/11))
    for a in range(parts): i,j=a*k//parts,(a+1)*k//parts; hd=np.arctan2(*(c.R[i,0]@BR[0].T@np.array([0,0,1.]))[[0,2]]); rows.append(row(c.R[i:j],c.hip[i:j],N=15,w=100,h=186,s=88.,yaw0=-hd,label=n if a==0 else '',t0=i/30))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85]); cv2.imwrite(out.replace('.jpg','_map.png'),chart(L,[(*STAND,0.)],labels=['stand']))
