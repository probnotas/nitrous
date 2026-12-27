# plan.py OUT   Maps the room from above: what stands where, and how high. Opens the room read-only
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
out=sys.argv[sys.argv.index('--')+1]; S=room(); dg=bpy.context.evaluated_depsgraph_get(); R=[]; H={}
G=.04; x0,y0,nx,ny=-4.,-4.,200,260; low=np.full((ny,nx),9.,'f4'); top=np.zeros((ny,nx),'f4')
for o in S.objects:
    if o.type!='MESH' or o.hide_render: continue
    me=o.evaluated_get(dg).to_mesh(); V=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_world); V=V@M[:3,:3].T+M[:3,3]
    R.append([o.name]+[round(float(v),2) for v in (V[:,0].min(),V[:,0].max(),V[:,1].min(),V[:,1].max(),V[:,2].min(),V[:,2].max())])
    if o.name.startswith(('SM_Floor','SM_Wall','SM_Ceiling','SM_Baseboard')): continue
    me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('vertices',T); P=V[T.reshape(-1,3)]
    # sample every triangle finely enough for the grid
    e=np.maximum(np.linalg.norm(P[:,1]-P[:,0],axis=1),np.linalg.norm(P[:,2]-P[:,0],axis=1)); n=np.clip((e/(G*.6)).astype(int)+1,1,60)
    for k in np.unique(n):
        Q=P[n==k]; a,b=np.meshgrid(np.linspace(0,1,k+1),np.linspace(0,1,k+1)); m=a+b<=1.0001; a,b=a[m],b[m]
        for i in range(0,len(Q),20000):
            q=Q[i:i+20000]; pts=(q[:,None,0]*(1-a-b)[None,:,None]+q[:,None,1]*a[None,:,None]+q[:,None,2]*b[None,:,None]).reshape(-1,3); pts=pts[(pts[:,2]>.03)&(pts[:,2]<2.0)]
            ix=((pts[:,0]-x0)/G).astype(int); iy=((pts[:,1]-y0)/G).astype(int); ok=(ix>=0)&(ix<nx)&(iy>=0)&(iy<ny); np.minimum.at(low,(iy[ok],ix[ok]),pts[ok,2]); np.maximum.at(top,(iy[ok],ix[ok]),pts[ok,2])
    o.evaluated_get(dg).to_mesh_clear()
np.savez(out+'/plan.npz',low=low,top=top,G=G,x0=x0,y0=y0); json.dump(R,open(out+'/objects.json','w'))
for r in sorted(R): print('OBJECT:',*r)
