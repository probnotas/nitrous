# ink.py: what is on the cloth. For every spot of a piece: colour, relief in metres, how rough, how metallic.
# p: where the spot is on the standing pattern (metres), n: which way it faces there, f: where it is on the flat cut of leather (metres), e: extra number of the piece
import numpy as np, math
from mask import eye, plateline, BROW, BAND, HEM, away
W=.00042   # softness of a drawn edge, about one dot of the picture
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); g=lambda d,w:np.exp(-(d/w)**2); on=lambda d,w=W:np.clip(d/w+.5,0,1)   # on: 1 where d is above zero
LEATHER=np.array([.80,.803,.797]); KNIT=np.array([.785,.788,.785]); TAN=np.array([.66,.545,.375]); STEEL=np.array([.60,.61,.62]); HOLE=np.array([.20,.195,.19])
def noise(p,scale,seed=0,oct=1):   # smooth value noise in space
    out=0; amp=1; tot=0
    for o in range(oct):
        q=p*scale*2**o+seed*17.3; i=np.floor(q).astype('i8'); u=q-i; u=u*u*(3-2*u); v=0
        for a in(0,1):
            for b in(0,1):
                for c in((0,1) if q.shape[1]>2 else (0,)):
                    k=(i[:,0]+a)*73856093^(i[:,1]+b)*19349663^((i[:,2]+c)*83492791 if q.shape[1]>2 else 0)^(seed+o)*2654435761; k=(k^(k>>13))*1274126177; r=((k^(k>>16))&0xffff)/65535.; w=(u[:,0] if a else 1-u[:,0])*(u[:,1] if b else 1-u[:,1])*((u[:,2] if c else 1-u[:,2]) if q.shape[1]>2 else 1); v=v+r*w
        out=out+amp*(v-.5)*2; tot+=amp; amp*=.5
    return out/tot
class Map2:   # a number for every spot seen from the front, looked up quickly
    def __init__(s,fn,x0,x1,z0,z1,g=.0006): s.o=(x0,z0); s.g=g; xs,zs=np.arange(x0,x1,g),np.arange(z0,z1,g); X,Z=np.meshgrid(xs,zs); s.a=fn(np.stack([X.ravel(),Z.ravel()],1)).reshape(X.shape).astype('f')
    def __call__(s,x,z): u=np.clip((x-s.o[0])/s.g,0,s.a.shape[1]-1.001); v=np.clip((z-s.o[1])/s.g,0,s.a.shape[0]-1.001); i,j=u.astype(int),v.astype(int); u,v=u-i,v-j; return (s.a[j,i]*(1-u)+s.a[j,i+1]*u)*(1-v)+(s.a[j+1,i]*(1-u)+s.a[j+1,i+1]*u)*v
_m={}
def maps():
    if not _m: _m.update(eye=Map2(lambda q:np.minimum(away(q,eye(1)),away(q,eye(-1))),-.13,.13,1.60,1.76),plate=Map2(lambda q:away(q,plateline()),-.13,.13,1.50,1.72))
    return _m
def dots(f,p=.0046,r=.00108):   # rows of punched holes, every second row shifted
    b=f[:,1]/(p*.866); j=np.round(b); a=f[:,0]/p-np.mod(j,2)*.5; return on(r-np.hypot((a-np.round(a))*p,(b-j)*p*.866))
def thread(d,al,p=.0036,w=.00042,gap=.68): t=np.mod(al/p,1); return g(d,w)*on(np.minimum(t,gap-t)*p,.0006)   # a line of stitches: d across it, al along it
def grain(p): return .00006*noise(p,620,3,2)+.00010*noise(p,170,5,2)   # leather
def seam(H,C,d,al,where,deep=.0010,side=.0034,both=True,pucker=.00022,raised=.00045):   # two pieces sewn together: a crease, soft shoulders, a line of stitches on one or both sides, small puckers
    k=where.astype('d'); H-=k*deep*g(d,.00075); H+=k*raised*(g(abs(d)-.0021,.0017)); H+=k*pucker*np.sin(al*2*np.pi/.0072+2*np.sin(al*90))*g(d,.0062)
    t=thread(d-side,al)+(thread(d+side,al+.0017) if both else 0); H+=k*(.00022*t-.00030*(g(d-side,.0007)+(g(d+side,.0007) if both else 0))); C*=(1-.20*k*g(d,.00055)-.09*k*t)[:,None]
def zipper(H,C,R,M,d,al,k,w=.0042,pitch=.0027):   # metal teeth that meet in the middle, on woven tape. d across, al along, k where
    t=np.mod(al/pitch+(d>0)*.5,1); tooth=on(w-abs(d))*on(.30-abs(t-.5),.10)*k; gapd=on(w-abs(d))*k*(1-tooth); tape=on(w+.0040-abs(d))*k*(1-on(w-abs(d))); C[:]=C*(1-(tooth+gapd))[:,None]+tooth[:,None]*STEEL*1.12+gapd[:,None]*.13; M[:]=M*(1-tooth)+tooth; R[:]=R*(1-tooth)+tooth*.27; H+=tooth*(.0013+.0004*np.cos((t-.5)*6))-gapd*.0003; C*=(1-.10*tape*(np.mod(al/.0011,1)<.5))[:,None]; H-=tape*.0004
def shell(p,n,f,e):   # the soft part of the mask
    x,y,z=p.T; X=abs(x); m=maps(); front=y<-.028; E=np.where(front,m['eye'](x,z),.09); PL=np.where(front&(n[:,1]<.25),m['plate'](x,z),.09); N=len(p); C=np.tile(LEATHER,(N,1)); H=np.zeros(N); R=np.full(N,.47); M=np.zeros(N)
    b=y-BAND(z); al=np.where(z>1.69,np.arctan2(X,z-1.69)*.090,.1414+(1.69-z)); strip=on(.0072-abs(b)); back=on(b-.0072); fr=1-on(b+.0072); zl=1.7005-.0135*ss(-.012,-.078,y)
    # leather on top, perforated from the temples down
    perf=fr*on(zl-z)*on(E-.0135)*on(PL+.002); d=dots(f)*perf*on(-b-.0100)*on(E-.0152)*on(PL-.0008)*on(zl-z-.0016); C=C*(1-d)[:,None]+HOLE*d[:,None]; H-=d*.0007; H-=perf*.0005
    q=(z-zl); seam(H,C,q,y,(front|(y<-.012))&(E>.0125)&(PL>.002)&(b<-.0066),.0009,.0030,False)
    # the forehead: three seams running up to the crown
    top=fr*(z>BROW(x)+.004)
    for c0 in(0,.0465): dd=X-(c0-.055*(z-1.72)*(c0>0)); dd=x if c0==0 else dd; seam(H,C,dd,z-.6*y,(top>.5),.0008,.0026)
    # the double seam over the brows
    q=z-BROW(x); w=(front)&(b<-.0066)&(q>-.012)&(q<.018); H+=w*.0010*(ss(-.0008,.0008,q)*ss(.0084,.0066,q)); H-=w*.0009*(g(q+.0004,.0008)+g(q-.0082,.0008)); t=thread(q-.0014,x)+thread(q-.0060,x+.002); H+=w*(.0002*t); C*=(1-.09*w*t-.18*w*(g(q+.0004,.0006)+g(q-.0082,.0006)))[:,None]
    # piping around the eye pads
    w=front*on(E-.0075); up=ss(1.674,1.684,z); H+=w*(.0013*g(E-.0122,.0011)-.0009*g(E-.0101,.0008)-.0006*g(E-.0140,.0008))*(.35+.65*up); C*=(1-.16*w*g(E-.0101,.0007))[:,None]
    # the strip over the crown, gathered at the sides
    H+=strip*.0014*ss(.0072,.0050,abs(b)); gath=ss(1.735,1.690,z); ruf=np.sin(al*2*np.pi/.0098+1.4*np.sin(al*83)+.8*np.sin(al*37)); H+=gath*.0011*ruf*g(b,.0085)+gath*.0006*ruf*g(b-.013,.008); H-=.0011*(g(abs(b)-.0076,.0007)); t=thread(abs(b)-.0052,al); H+=.0002*t; C*=(1-.20*g(abs(b)-.0076,.0006)-.10*t)[:,None]
    # knit behind it: fine ribs, soft wrinkles
    rib=np.sin(f[:,0]*2*np.pi/.0030); pearl=np.sin(f[:,1]*2*np.pi/.0021+np.where(rib>0,0,np.pi)); H+=back*(.00030*rib+.00010*pearl); C=C*(1-back)[:,None]+back[:,None]*KNIT*(1-.055*(rib<-.35)*on(.5-abs(rib)*0))[:,None]; R=R*(1-back)+back*.86
    s=y*.35+z; H+=back*.0016*(1-abs(noise(np.stack([x*.5,y*.5,s*2.1],1),26,9,2)))*ss(.010,.035,b); seam(H,C,x,z+y,(b>.012)&(y>.02),.0009,.0030); c=z-(1.588-.30*(y-.02)); seam(H,C,c,np.arctan2(x,y)*.09,(b>.012),.0008,.0028,False)
    H+=grain(p)*(1-back); q=HEM(p); C*=(1-.09*thread(q-.0095,np.arctan2(x,y-.03)*.11))[:,None]; H-=.0004*g(q-.0095,.0010); return C,H,R+.05*perf,M
def plate(p,n,f,e):   # smooth moulded leather, pores and all, dark inside the slits
    N=len(p); x,y,z=p.T; m=maps(); d=-m['plate'](x,z); C=np.tile(LEATHER*1.01,(N,1)); H=grain(p)*.8; R=np.full(N,.40); al=x*1.3+z; edge=(n[:,1]<-.1); H-=edge*.00035*g(d-.0031,.0008); t=thread(d-.0031,np.arctan2(x,z-1.61)*.06)*edge; C*=(1-.05*t)[:,None]; H+=.00014*t; C*=(1-.05*edge*g(d-.0031,.0006))[:,None]
    H-=.00025*g(x,.0006)*(z<1.645)*edge; k=np.clip(e[:,0]*1.15,0,1)[:,None]; C=C*(1-k)+k*np.array([.020,.015,.013]); return C,H,R,np.zeros(N)
def rim(p,n,f,e): N=len(p); C=np.tile(LEATHER,(N,1)); E=maps()['eye'](p[:,0],p[:,2]); a=np.arctan2(p[:,2]-1.6825,abs(p[:,0])-.0372)*.025; t=thread(E-.0066,a,.0032); H=grain(p)+.00016*t-.0003*g(E-.0066,.0007); C*=(1-.10*t)[:,None]; k=ss(.30,.75,e[:,0]); C=C*(1-k)[:,None]+k[:,None]*np.array([.088,.042,.028])*(1+.12*noise(p,300,2,2))[:,None]; return C,H*(1-k),.46-.02*k,np.zeros(N)
def face(p,n,f,e):   # dark skin in the shade of the mask
    x,y,z=p.T; X=abs(x); N=len(p); C=np.tile(np.array([.105,.050,.033]),(N,1))*(1+.12*noise(p,300,2,2))[:,None]; R=np.full(N,.44); H=.00010*noise(p,900,4,2); u=X-.0357; w=z-1.6805; q=y+.1015; lid=on(.0165-abs(u),.003)
    lash=lid*(g(w-.0052+u*u/.05,.0010)+.7*g(w+.0050-u*u/.05,.0009))*(y>-.1062); C*=(1-.80*np.clip(lash,0,1))[:,None]; crease=g(w-.0098+u*u/.045,.0009)*lid; C*=(1-.40*crease)[:,None]; H-=.0003*crease; return C,H,R,np.zeros(N)
def ball(p,n,f,e):   # his eyes, turned down to the keys
    from mask import BALL,BALLR
    N=len(p); d=(p-np.stack([np.sign(p[:,0])*BALL[0],np.full(N,BALL[1]),np.full(N,BALL[2])],1))/BALLR; a=math.radians(15); G=np.array([0,-math.cos(a),-math.sin(a)]); an=np.arccos(np.clip(d@G,-1,1))*BALLR; C=np.tile(np.array([.30,.265,.24]),(N,1)); C*=(1-.35*ss(.007,.013,an))[:,None]; i=on(.0061-an,.0006)[:,None]; C=C*(1-i)+i*(np.array([.052,.024,.012])*(1+.5*noise(np.stack([an*200,np.arctan2(d[:,0],d[:,2])*9],1),1,3)[:,None])*(1-.55*ss(.0046,.0062,an))[:,None]); q=on(.0022-an,.0005)[:,None]; C=C*(1-q)+q*.004; u=abs(p[:,0])-BALL[0]; h=p[:,2]-(BALL[2]+.0014-u*u/.055); lid=on(h,.0005)[:,None]; C=C*(1-lid)+lid*np.array([.105,.050,.033]); C*=(1-.85*g(h-.0002,.0007))[:,None]; return C,.0006*lid[:,0],.07+.36*lid[:,0],np.zeros(N)
# ---- the suit. Everything is drawn on the standing pattern: x sideways, y back, z up; s measures along the arm from the shoulder joint, a goes around it (0 outside, +90 front, -90 back)
SH,EL,WR=np.array([.185,.055,1.425]),np.array([.302,.045,1.175]),np.array([.403,-.040,.925]); NK=np.array([.070,.045,1.492])
def spl(pts):
    from mask import spline as sp
    q=sp(np.array(pts,'d'),400); q=q[np.argsort(q[:,0])]; return lambda t:np.interp(t,q[:,0],q[:,1])
def bend(J,r=.085,n=9):   # the line through the bones with its corner rounded off
    A,B,C=J; u=(A-B)/np.linalg.norm(A-B); w=(C-B)/np.linalg.norm(C-B); P0,P2=B+u*r,B+w*r; t=np.linspace(0,1,n)[:,None]; return np.concatenate([[A],(1-t)**2*P0+2*t*(1-t)*B+t*t*P2,[C]])
def limb(p,J):   # how far along the bones, how far around, how far away
    K=bend(J); q=p.copy(); q[:,0]=abs(q[:,0]); N=len(p); best=np.full(N,9.); S=np.zeros(N); X_=np.zeros(N); Y_=np.zeros(N); s0=0; full=np.linalg.norm(np.diff(K,axis=0),axis=1).sum(); scale=(np.linalg.norm(J[1]-J[0])+np.linalg.norm(J[2]-J[1]))/full
    for i in range(len(K)-1):
        d=K[i+1]-K[i]; L=np.linalg.norm(d); d=d/L; r=q-K[i]; t=r@d; tc=np.clip(t,-9 if i==0 else 0,9 if i==len(K)-2 else L); w=r-tc[:,None]*d; k=np.sqrt((w*w).sum(1)); o=np.array([1.,0,0]); o=o-d*(o@d); o/=np.linalg.norm(o); f=np.cross(o,d); f=f if f[1]<0 else -f; m=k<best; best[m]=k[m]; S[m]=(s0+tc)[m]; X_[m]=(w@o)[m]; Y_[m]=(w@f)[m]; s0+=L
    return S*scale,np.degrees(np.arctan2(Y_,X_)),best
ARM=lambda p:abs(p[:,0])-(.166+(1.470-p[:,2])*.150)   # the armhole: more than 0 is sleeve
XIN=spl([(1.284,.1935),(1.298,.1865),(1.325,.1705),(1.355,.1535),(1.385,.1395),(1.415,.1275),(1.440,.1175),(1.462,.1060),(1.482,.0920),(1.52,.070)])   # inner edge of the tan panel, by height
CHEST=lambda x:1.2845+.0085*np.clip(abs(x)/.19,0,1.3)**2
PAD=lambda x:1.4845-.36*(np.clip(abs(x),.05,.4)-.075)-1.6*np.clip(abs(x)-.10,0,.4)**1.6   # front edge of the padded strip along the top of the shoulder, seen from the front
def edge(H,C,d,al,where,h=.0012,w=.0016,st=.0036):   # one piece lapped over another at d=0, the upper one on the side where d is above zero, with a line of stitches
    k=where.astype('d'); H+=k*h*ss(-w*.4,w*.6,d)*np.exp(-np.clip(d,0,1)/.012); H-=k*.0004*g(d+w*.5,.0007); t=thread(d-st,al); H+=k*(.00020*t-.00028*g(d-st,.0007)); C*=(1-k*(.22*g(d+.0003,.00055)+.09*t))[:,None]
def tint(C,m,col): C[:]=C*(1-m)[:,None]+m[:,None]*col
def leather(p,N): return np.tile(LEATHER,(N,1))*(1+.012*noise(p,7,8,2))[:,None],grain(p),np.full(N,.46)+.03*noise(p,40,9),np.zeros(N)
def sleeve(p,n,H,C,R,M,arm):   # everything from the shoulder seam to the cuff. arm: 1 on the sleeve
    s,a,r=limb(p,[SH,EL,WR]); c=np.radians(a)*.064; x,y,z=p.T; L=abs(p[:,0]); top=np.clip(-s,0,1)
    # thick quilted tubes over the shoulder, then a padded patch with lengthwise channels
    u=s+.052; k=np.mod(u/.0262,1); q=np.floor(u/.0262); inb=(u>0)&(q<6); lim=np.interp(s,[-.055,-.02,.02,.11],[44,70,98,92]); roll=np.sin(np.pi*k)**.62; fade=ss(0,-14,abs(a+4)-lim); m=inb*arm*fade; H+=m*(.0088*roll); C*=(1-.13*inb*arm*on(-(abs(a+4)-lim),6)*g(np.minimum(k,1-k)*.0262,.0010))[:,None]
    cr=np.minimum(k,1-k)*.0262; t=thread(cr-.0024,c); H+=inb*arm*(fade>.5)*.00018*t; C*=(1-.07*inb*arm*(fade>.3)*t)[:,None]
    l0,l1=.108,.246; mid=(l0+l1)/2; hw=.0655; dd=np.maximum(abs(c+.003)-hw,0); e1=((np.clip(abs(c+.003)/hw,0,3))**4+np.where(s>mid,np.clip((s-mid)/(l1-mid),0,3),np.clip((mid-s)/(mid-l0),0,3)*.98)**4)**.25; inn=(1-e1)*.055; m=arm*on(inn,.002)*(s>l0-.02); ch=np.mod((c+.003)/.0262+.5,1); H+=m*(.0060*np.sin(np.pi*ch)**.6*ss(0,.010,inn)+.0012*ss(0,.003,inn)); C*=(1-.12*m*g(np.minimum(ch,1-ch)*.0262,.0010))[:,None]; seam(H,C,inn,np.arctan2(c,s-mid)*.07,(arm>.5)&(abs(inn)<.012)&(s>l0),.0009,.0034,False)
    # tan gusset behind the elbow
    e=(1-np.sqrt((np.clip((s-.281)/.043,-3,3))**2+(np.clip((a+88)/50,-3,3))**2)*(1+.12*np.cos(3*np.arctan2((a+88)/50,(s-.281)/.043))))*.040; m=arm*on(e); tint(C,m,TAN*(1+.05*noise(p,60,4))[:,None]); H-=m*.0016; edge(H,C,-e,np.arctan2(a+88,(s-.281)*900)*.05,(arm>.5)&(abs(e)<.014),.0014)
    # long seams, the zip above the cuff, the cuff itself
    j=(arm>.5)&(s>.30); seam(H,C,np.radians(a+22)*r,s,j&(abs(a+22)<30),.0009,.0032); up=(arm>.5)&(s>.02)&(s<.30)
    for q in(118,-118): seam(H,C,np.radians(a-q)*r,s,(arm>.5)&(s>.03)&(abs(a-q)<25)&~(m>.3),.0009,.0032)
    seam(H,C,s-.315,c,(arm>.5)&(abs(a+88)>58),.0009,.0032)
    e0=.552; zc=np.radians(a-38)*r; zs=(s>e0-.150)*(s<e0-.006)*(arm>.5)*(abs(a-38)<28); zz=zs*1.; tint(C,zz*on(.0085-abs(zc)),LEATHER*.96); zipper(H,C,R,M,zc,s,zz*on(.0085-abs(zc)),.0030,.0024); edge(H,C,abs(zc)-.0066,s,(zs>0)&(abs(zc)<.018),.0012,.0014,.0034); en=np.hypot(zc,np.maximum(0,(e0-.150)-s))-.0085; seam(H,C,en,s,(arm>.5)&(abs(a-38)<28)&(s<e0-.146)&(s>e0-.18),.0007,.0030,False)
    q=s-(e0-.024); seam(H,C,q,c,(arm>.5)&(s>e0-.05)&(abs(zc)>.012),.0008,.0030,False); C*=(1-.09*arm*thread(s-(e0-.006),c))[:,None]; H-=arm*.0003*g(s-(e0-.006),.0008); return s,a
HEMZ=float(__import__('os').environ.get('HEMZ','.922'))   # the lower edge of the jacket on the pattern
def jacket(p,n,f,e):
    N=len(p); x,y,z=p.T; X=abs(x); C,H,R,M=leather(p,N); A=ARM(p); front=y<.022+.10*np.clip(z-1.40,0,.1); neck=(z-.30*(y-.03))-1.525; collar=neck>-.030; body_=(A<0)&~collar; pad=np.where(front,PAD(x)-z,1.4825-.30*(X-.075)-z); topstrip=(pad<0)&~collar&(A<.03)
    arm=on(A,.0012)*(~collar); arm=np.where(topstrip&(X<.17),0,arm); s,a=sleeve(p,n,H,C,R,M,np.where((A>-.075)&~collar&((A>0)|topstrip),1.,0.))
    # front: punched yoke, tan panels, the seam across the chest
    zc=CHEST(x); xi=XIN(z); yoke=body_&front&(pad>0); d1=xi-X; d2=X-.0300; d3=z-zc; k=yoke*on(d1)*on(d2)*on(d3); hole=dots(f,.0047,.00108)*yoke*on(d1-.0045)*on(d2-.0035)*on(d3-.0085)*on(pad-.0040)*on(-neck-.0345); C[:]=C*(1-hole)[:,None]+HOLE*hole[:,None]; H-=hole*.0007
    tan=yoke*on(-d1)*on(d3)*on(-A); tint(C,tan,TAN*(1+.05*noise(p,60,4))[:,None]); H-=tan*.0012; R+=tan*.04
    al=z+x*.3; edge(H,C,d1,al,yoke&(d3>0)&(abs(d1)<.014)&(d2>0),.0013); seam(H,C,A,al,(~collar)&(abs(A)<.012)&(pad>0),.0014,.0034,False)
    band=front&(A<-.001)&(d2>0)&(z<1.33); H+=band*.0011*(ss(-.0004,.0012,d3)*ss(.0100,.0084,d3)); H-=band*.0010*(g(d3+.0002,.0008)+g(d3-.0098,.0008)); t=thread(d3-.0022,x)+thread(d3-.0078,x+.0017); C*=(1-band*(.09*t+.20*(g(d3+.0002,.0006)+g(d3-.0098,.0006))))[:,None]; H+=band*.0002*t
    seam(H,C,pad,X,(~collar)&(X>.05)&(A<.004)&(abs(pad)<.012)&front,.0012,.0034,False)
    # zip between two tan strips, from the collar to the hem
    zp=front&(X<.040)&(z>HEMZ-.062); st=zp*on(.0278-X)*on(X-.0098); tint(C,st,TAN*(1.02+.05*noise(p,60,4))[:,None]); H+=zp*.0011*ss(.0290,.0272,X)*ss(.0088,.0104,X); t=thread(X-.0123,z)+thread(X-.0252,z+.0016); C*=(1-zp*(.16*t+.22*(g(X-.0285,.0006)+g(X-.0095,.0006))))[:,None]; H+=zp*(.00022*t-.0003*(g(X-.0123,.0007)+g(X-.0252,.0007))-.0009*g(X-.0288,.0009)); zipper(H,C,R,M,x,z,zp*on(.0092-X),.0042,.0030)
    # the panels below: long curved seams front and back, a seam down each side, a yoke behind
    low=front&(z<zc-.001)&(A<0); xs=.098+.020*ss(1.28,.95,z); seam(H,C,X-xs,z,low&(abs(X-xs)<.02),.0010,.0034,False)
    side=(A<0)&(z<1.29)&(X>.10); seam(H,C,y-.022,z,side&(abs(y-.022)<.02),.0010,.0034); back=(~front)&(A<0)&~collar; zb=1.372-.10*X; dd=z-zb; hole=dots(f,.0047,.00108)*back*on(dd-.0085)*on(pad-.004)*on(.150-X)*on(-neck-.0345); C[:]=C*(1-hole)[:,None]+HOLE*hole[:,None]; H-=hole*.0007; edge(H,C,dd,x,back&(abs(dd)<.014)&(pad>0),.0013); xb=.070+.55*np.clip(z-1.18,0,.2)**1.3+.030*ss(1.1,.9,z); seam(H,C,X-xb,z,back&(z<zb)&(abs(X-xb)<.02),.0010,.0034); seam(H,C,x,z,back&(z<zb),.0009,.0034)
    tb=back*on(X-(.158-.30*np.clip(z-1.385,0,.1)))*on(z-1.300)*on(pad)*on(-A); tint(C,tb,TAN*(1+.05*noise(p,60,4))[:,None]); H-=tb*.0010; dk=X-(.158-.30*np.clip(z-1.385,0,.1)); edge(H,C,-dk,z,back&(z>1.298)&(abs(dk)<.012)&(pad>0),.0012); edge(H,C,1.300-z,x,back&(dk>0)&(abs(z-1.3)<.012),.0012); seam(H,C,pad,X,back&(X>.05)&(abs(pad)<.012),.0012,.0034,False)
    # hem and collar
    q=z-HEMZ-.035; seam(H,C,q,x+y,(z<HEMZ+.063)&(X>.032)&(A<0),.0009,.0034); C*=(1-.09*(z<HEMZ+.028)*thread(z-HEMZ-.0085,x+y))[:,None]; q=neck+.030; seam(H,C,q,np.arctan2(x,y)*.08,(A<0)&(abs(q)<.012),.0012,.0032,False); ck=collar*1.; H+=ck*.0026*np.sin(np.pi*np.mod((neck+.030)/.0100,1))**.7*ss(0,.003,neck+.030); return C,H,np.clip(R,.2,.8),M
HP,KN,AN=np.array([.095,.015,.93]),np.array([.150,.030,.505]),np.array([.182,.095,.095])
def trousers(p,n,f,e):
    N=len(p); x,y,z=p.T; C,H,R,M=leather(p,N); R+=.10; s,a,r=limb(p,[HP,KN,AN]); rr=np.maximum(r,.05); leg=(z<.86)&(s>.03); c=np.radians(a-90)*.075
    lens=.0105*(1-(np.clip(c/.058,-2,2))**2)-abs(s-.422-.05*c); m=leg*on(lens); tint(C,m,TAN*(.92+.05*noise(p,60,4))[:,None]*(1-.45*ss(.006,.0,lens-0)*(s<.422+.05*c))[:,None]); H-=m*.0022; edge(H,C,-lens,c,leg&(abs(lens)<.014)&(abs(c)<.070),.0018)
    for q in(-4,176): dg=np.mod(a-q+180,360)-180; seam(H,C,np.radians(dg)*rr,s,leg&(abs(dg)<16)&~(m>.2),.0010,.0036)
    for h,wd in((.375,1),(.480,1)): seam(H,C,s-h-.10*(c**2)/.07*np.sign(h-.425),c,leg&(abs(c)<.105)&(abs(lens)>.004),.0009,.0034)
    seam(H,C,np.radians(a-90)*rr,s,leg&((s<.36)|(s>.50))&(abs(a-90)<14),.0008,.0034,False); C*=(1-.09*leg*thread(z-.075,x*2+y*2))[:,None]; H-=leg*.0004*g(z-.075,.0009); return C,H,R,M
HE,TO=np.array([.170,.128]),np.array([.250,-.128])
def foot(p):   # along the foot from the heel, and across it
    q=np.stack([abs(p[:,0]),p[:,1]],1)-HE; d=(TO-HE)/np.linalg.norm(TO-HE); return q@d,q@np.array([-d[1],d[0]])
def boot(p,n,f,e):
    N=len(p); C,H,R,M=leather(p,N); R-=.06; s,t=foot(p); z=p[:,2]; L=.268; cap=s-(.198+1.9*t*t*3); seam(H,C,cap,t,(z>.02)&(abs(cap)<.02),.0010,.0034); hc=s-(.070-.25*np.clip(z-.03,0,.1)); seam(H,C,hc,z,(abs(hc)<.02)&(z>.028),.0010,.0034); v=abs(t)-(.0165+.05*np.clip(.16-s,0,.1)); tong=(s>.075)&(s<.186)&(n[:,2]>-.2)&(z>.045); edge(H,C,v,s,tong&(abs(v)<.014),.0016)
    k=np.mod((s-.082)/.0170,1); lace=tong*on(.020-abs(t))*on(.0042-abs(k-.5)*.0170)*(s<.178); H+=lace*.0022; C*=(1-.10*tong*on(-v)*(1-lace))[:,None]; R+=lace*.3; q=z-.0205; seam(H,C,q,s,abs(q)<.01,.0008,.0030,False); return C,H,R,M
def sole(p,n,f,e): N=len(p); C=np.tile(np.array([.78,.78,.765]),(N,1)); s,t=foot(p); z=p[:,2]; H=.0006*g(z-.004,.0012)*-1+.0003*noise(p,200,2); C*=(1-.18*g(z-.004,.0009))[:,None]; return C,H,np.full(N,.62),np.zeros(N)
def hair(p,n,f,e):   # soft dark hair: fine lines that follow the twist, nearly black in the creases, a touch of brown where light catches it
    N=len(p); P_,W=.0310,.0570; L=math.hypot(P_,W); al=(f[:,0]*P_+f[:,1]*W)/L; ac=(f[:,0]*W-f[:,1]*P_)/L; a=noise(np.stack([al*110,ac*2300],1),1,3,2); b=noise(np.stack([al*420,ac*1100],1),1,5); c=np.array([.0175,.0118,.0092]); k=np.clip(e[:,0],0,1); return np.tile(c,(N,1))*(np.clip(1+.85*a+.40*b,.25,2.6)*(.22+.95*k))[:,None],.00034*a+.00028*b,np.full(N,.56),np.zeros(N)
def shirt(p,n,f,e): N=len(p); return np.tile(KNIT*.94,(N,1)),.00025*np.sin(f[:,0]*2*np.pi/.0024),np.full(N,.85),np.zeros(N)
def seatpad(p,n,f,e): N=len(p); C=np.tile(np.array([.34,.335,.32]),(N,1))*(1+.03*noise(p,30,2,2))[:,None]; return C,grain(p)*1.5,np.full(N,.52),np.zeros(N)
def steel(p,n,f,e): N=len(p); return np.tile(np.array([.70,.71,.72]),(N,1)),np.zeros(N),np.full(N,.16),np.ones(N)
def black(p,n,f,e): N=len(p); return np.tile(np.array([.014,.014,.015]),(N,1)),np.zeros(N),np.full(N,.38),np.zeros(N)
INK={'shell':shell,'plate':plate,'rim':rim,'face':face,'ball':ball,'jacket':jacket,'trousers':trousers,'boot':boot,'sole':sole,'hair':hair,'seatpad':seatpad,'shirt':shirt,'steel':steel,'black':black}
