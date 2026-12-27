# soft.py   How the jacket holds on to the bones. Taken straight from the body, it went from the spine to the thighs within a finger's width, which showed as a torn line across his back as soon as he bent forward.
# (the rest of that line came from the arms, see below). Here the back bends evenly from the hips to the shoulders, and only the lowest edge goes along with the thighs. Used by export3.py for the shape on the site and by bake3.py (DESK=1) for the fine one, so the light fits
import numpy as np
def pieces(n,E):   # which loose piece every point belongs to
    lab=np.arange(n)
    while True:
        m=np.minimum(lab[E[:,0]],lab[E[:,1]]); new=lab.copy(); np.minimum.at(new,E[:,0],m); np.minimum.at(new,E[:,1],m); new=new[new]
        if (new==lab).all(): return lab
        lab=new
def step(x,a,b): u=np.clip((x-a)/(b-a),0,1); return u*u*u*(u*(6*u-15)+10)
SPINE=('hips','spine1','spine2','spine3'); AT=(.965,1.085,1.205,1.345)   # around which height each of them has the most to say
def soften(z,W,names):   # z: how high each point of the jacket is, W: its share of every bone
    g=lambda k:W[:,names.index(k)]; U=np.zeros_like(W); low=1-step(z,.885,1.02)
    for k in('leg.L','leg.R'): U[:,names.index(k)]=g(k)*low
    arms=[k for k in names if k not in SPINE and not k.startswith(('leg.','shin.'))]
    all_=step(sum(g(k) for k in arms),.03,.18)
    for k in arms: U[:,names.index(k)]=g(k)*all_   # a trace of the arms' pull on his back ended abruptly: a step in the cloth once he reaches forward
    left=np.maximum(1-U.sum(1),0); up=[np.ones(len(z))]+[step(z,AT[i]-.035,AT[i+1]+.035) for i in range(3)]+[np.zeros(len(z))]
    for i,k in enumerate(SPINE): U[:,names.index(k)]=left*(up[i]-up[i+1]).clip(0)
    return U/np.maximum(U.sum(1,keepdims=True),1e-9)
