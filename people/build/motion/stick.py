# stick.py   Draws a movement as a figure made of rods, picture by picture: blue is his left, red his right. For looking at walks without the site
import cv2, numpy as np
from move import *
SEG=[('hips','spine1',.13,0),('spine1','spine2',.13,0),('spine2','spine3',.14,0),('spine3','neck',.13,0),('neck','head',.06,0)]
for s,c in(('L',1),('R',2)): SEG+=[('arm.'+s,'fore.'+s,.05,c),('fore.'+s,'hand.'+s,.04,c),('leg.'+s,'shin.'+s,.075,c),('shin.'+s,'foot.'+s,.055,c),('clav.'+s,'arm.'+s,.05,0)]
COL={0:(150,150,150),1:(210,120,40),2:(60,60,215)}
def draw(c,i,off=np.pi/2,W=150,H=300,a=None,scale=150,cx=None):   # one moment, seen from `off` round from his front
    X=fk(c.R[i:i+1],c.hip[i:i+1])[0]; S=soles(c.cut(i,i+1)); im=np.full((H*2,W*2,3),255,'u1'); hd=a if a is not None else head(c.R[i:i+1])[0]; ang=hd+off; o=np.array([np.cos(ang),0,-np.sin(ang)]); dp=np.array([np.sin(ang),0,np.cos(ang)]); x0=c.hip[i] if cx is None else cx
    px=lambda p:(int(W+((p-x0)@o)*scale*2),int(H*2-24-p[1]*scale*2)); cv2.line(im,(0,H*2-24),(W*2,H*2-24),(200,200,200),2)
    for k in range(-4,5): g=np.round((x0@o)*4)/4+k*.25-(x0@o); cv2.line(im,(int(W+g*scale*2),H*2-24),(int(W+g*scale*2),H*2-14),(170,170,170),2)
    L=[]
    for p,q,r,cc in SEG: P_,Q_=X[BI[p]],X[BI[q]]; L.append(((P_+Q_)@dp/2,'l',P_,Q_,r,COL[cc]))
    for s,cc in(('L',1),('R',2)):
        i_=BI['foot.'+s]; toe=S[s][0][0][1]; heel=S[s][0][0][0]; an=X[i_]; tb=X[BI['toe.'+s]]; F=c.R[i,BI['toe.'+s]]@BR[BI['toe.'+s]].T@FY[s].T; tip=toe+F@np.array([0,0,.075])
        L.append((an@dp,'f',[heel,an+[0,.02,0],toe+[0,.035,0],toe],None,0,COL[cc])); L.append((an@dp+.001,'f',[toe,toe+[0,.03,0],tip+[0,.015,0],tip],None,0,COL[cc])); h=X[BI['hand.'+s]]; t=c.R[i,BI['hand.'+s]]@BR[BI['hand.'+s]].T@((HA[I['middle1.'+s]]-HA[I['hand.'+s]])*1.75); L.append((h@dp,'l',h,h+t,.035,COL[cc]))
    hdp=X[BI['head']]; Fh=c.R[i,BI['head']]@BR[BI['head']].T; L.append((hdp@dp,'h',hdp+Fh@np.array([0,.09,.01]),hdp+Fh@np.array([0,.07,.12]),0,(120,120,120)))
    for d,k,p,q,r,col in sorted(L,key=lambda e:e[0]):
        if k=='l': cv2.line(im,px(p),px(q),tuple(int(v*.55) for v in col),int(r*scale*2)+3,cv2.LINE_AA); cv2.line(im,px(p),px(q),col,int(r*scale*2),cv2.LINE_AA)
        elif k=='f': cv2.fillPoly(im,[np.array([px(v) for v in p])],col,cv2.LINE_AA)
        else: cv2.circle(im,px(p),int(.105*scale*2),tuple(int(v*.6) for v in col),-1,cv2.LINE_AA); cv2.line(im,px(p),px(q),(60,60,60),6,cv2.LINE_AA)
    return cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
def strip(c,t0,n=12,gap=.1,off=np.pi/2,label='',**k):
    p,h=ground(c,(10,12)); o=[]
    for j in range(n):
        i=min(len(c)-1,int(round((t0+j*gap)*FPS))); m=draw(c,i,off,a=h[i],**k); cv2.putText(m,'%.1f'%(i/FPS),(3,12),0,.36,(0,0,160),1,cv2.LINE_AA); o.append(m)
    m=np.hstack(o); cv2.putText(m,label,(6,28),0,.45,(0,0,0),1,cv2.LINE_AA); return m
