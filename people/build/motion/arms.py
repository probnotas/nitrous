# arms.py NAME t...   Which way forearm and hand point at a moment, in the room and seen from the body
import sys; from jobs import *
z=np.load(OUT+sys.argv[1]+'.npz'); R=q2m(z['q']); hip=z['hip'].astype('d'); X=fk(R,hip); c=Clip(R,hip,z['con']); h=ground(c,(4,5))[1]
for t in map(float,sys.argv[2:]):
    i=min(len(R)-1,int(t*30)); Y=yaw(h[i]).T
    for k in 'LR': f=nrm(X[i,HB[k]]-X[i,BI['fore.'+k]]); d=R[i,HB[k]][:,1]; b=R[i,HB[k]][:,2]; print(t,k,'forearm room',f.round(2),'body',(Y@f).round(2),'| hand points',d.round(2),'body',(Y@d).round(2),'back',(Y@b).round(2),'| wrist',X[i,HB[k]].round(2))
