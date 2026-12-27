# sheet.py OUT name...   A film strip of each crew visit, plus a map of where everybody walks
import sys; from crew import *; from film import row; from floor import chart; import cv2
out,*N=sys.argv[1:]; N=N or list(V); rows=[]; L=[]
for n in N:
    c,m=load(n); k=len(c); print(n,round(k/30,1),'s',[(q[0],round(q[1],1),round(q[2],1)) for q in m]); L.append(ground(c)[0]); w=14; parts=max(1,round(k/30/20))
    for a in range(parts): i,j=a*k//parts,(a+1)*k//parts; rows.append(row(c.R[i:j],c.hip[i:j],N=w,w=104,h=186,s=88.,label=n if a==0 else '',t0=i/30))
cv2.imwrite(out,np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85]); cv2.imwrite(out.replace('.jpg','_map.png'),chart(L,[v for v in AT.values()],labels=list(AT)))
