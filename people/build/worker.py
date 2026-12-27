# worker.py TAG POSE VOXEL FRAMES key=value...   A worker's coverall, draped
import sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from lib import *
A=sys.argv[sys.argv.index('--')+1:]; TAG,POSE,VOX,END=A[0],A[1],float(A[2]),int(A[3]); O=dict(x.split('=') for x in A[4:]); F=lambda k,d:float(O.get(k,d))
bpy.ops.wm.open_mainfile(filepath=P+'/rig.blend'); body,rig=bpy.data.objects['BODY'],bpy.data.objects['RIG']
def off(v,n):
    x,y,z=abs(v[:,0]),v[:,1],v[:,2]; arm=ss(.0,.05,x-(.19+(1.42-z)*.33))*(z>.7); leg=ss(.90,.70,z)*(1-arm); L=F('loose',1)
    d=.026*L*np.ones(len(v)); d+=.022*L*ss(1.34,1.14,z)*(1-arm)*(1-leg); d-=.012*L*ss(1.40,1.47,z)*(1-arm)
    d=d*(1-leg)+leg*(.040*L+.014*ss(.5,.15,z)); inner=ss(.1,-.6,n[:,0]*np.sign(v[:,0]))*leg; d-=inner*.030*ss(.55,.78,z)
    t=(x-.403)*.357+(y+.04)*-.30+(z-.925)*-.884          # how far along the forearm, 0 at the wrist
    return d*(1-arm)+arm*(.028*L-.019*ss(-.09,-.015,t))
w=V((.403,-.040,.925)); fd=V((.101,-.085,-.25)).normalized()
cuts=[(lambda c:abs(c.x)<.16 and c.z>1.42,(0,.03,1.515),(0,-.30,1)),(lambda c:c.x>.30 and c.z<1.12,w-fd*.012,fd),(lambda c:c.x<-.30 and c.z<1.12,V((-w.x,w.y,w.z))-V((-fd.x,fd.y,fd.z))*.012,(-fd.x,fd.y,fd.z)),(lambda c:c.z<.3,(0,0,.055),(0,0,-1))]
g=shell(body,'COVERALL',off,cuts,VOX); v=co(g.data); ed=edges(g.data); print('CLOTH VERTS',len(v))
pose(rig,POSE); bpy.context.scene.frame_set(40); B=bones(body,rig); W=weights(body); Wg=evenw(near(v,body,W),ed,int(.14/VOX)); start=carry(v,Wg,B)
b=co(body.data); keep=((abs(b[:,0])>.36)&(b[:,2]<1.0))|(b[:,2]<.12)|(b[:,2]>1.56); hb=smooth(b,edges(body.data),50,.6,~keep); H=still('HIT',carry(hb,W,B),body.data)
arm=(abs(v[:,0])>.30)&(v[:,2]<1.12); t=(abs(v[:,0])-.403)*.357+(v[:,1]+.04)*-.30+(v[:,2]-.925)*-.884
pin=np.maximum((abs(v[:,0])<.16)*ss(1.485,1.50,v[:,2]-.30*(v[:,1]-.03)),arm*ss(-.040,-.020,t))
fit(g,pattern(v,F('sleeve',1.06),F('leg',1.07),F('body',1.02),F('waist',.93)),start,pin); drape(g,F('bend',5),F('tens',20),end=END,quality=int(F('q',6))); run(END)
d=freeze(g); ds=smooth(co(d.data),edges(d.data),2,.5); setco(d.data,ds); [setattr(p,'use_smooth',True) for p in d.data.polygons]; print('SIZE',ds.min(0).round(2),ds.max(0).round(2)); bpy.ops.wm.save_as_mainfile(filepath=P+'/'+TAG+'.blend')
looks(TAG,{'a':(20,.08),'b':(-65,.08)},(H,),res=(700,1000))
