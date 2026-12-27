# overlap.py TAG…   Finds places of a finished body that share the same spot in its picture (they would show each other's light)
import bpy,sys,os,numpy as np; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def raster(uv,tri,own,N=1024):   # how many different surfaces claim each dot
    top=np.full((N,N),-1,'i'); bad=np.zeros((N,N),bool); hit=[]
    for k,t in enumerate(tri):
        p=uv[t]*N; a=np.floor(p.min(0)).astype(int).clip(0,N-1); b=np.ceil(p.max(0)).astype(int).clip(0,N-1)
        if (b-a).min()<0: continue
        x,y=np.meshgrid(np.arange(a[0],b[0]+1)+.5,np.arange(a[1],b[1]+1)+.5); d=(p[1,0]-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(p[1,1]-p[0,1])
        if abs(d)<1e-9: continue
        u=((x-p[0,0])*(p[2,1]-p[0,1])-(p[2,0]-p[0,0])*(y-p[0,1]))/d; v=((p[1,0]-p[0,0])*(y-p[0,1])-(x-p[0,0])*(p[1,1]-p[0,1]))/d; q=(u>1e-6)&(v>1e-6)&(u+v<1-1e-6)
        yy,xx=np.nonzero(q); yy+=a[1]; xx+=a[0]; o=top[yy,xx]; m=o>=0; bad[yy[m],xx[m]]=1; hit+=[(k,j) for j in set(o[m])]; top[yy,xx]=k
    return top,bad,hit
if __name__=='__main__':
    for tag in sys.argv[sys.argv.index('--')+1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=P+'/%s.glb'%tag); o=max((o for o in bpy.data.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices)); me=o.data; me.calc_loop_triangles()
        uv=np.empty(len(me.loops)*2,'f'); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); t=np.empty(len(me.loop_triangles)*3,'i'); me.loop_triangles.foreach_get('loops',t); t=t.reshape(-1,3); vi=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        top,bad,hit=raster(uv,t,None); c=co[vi[t]].mean(1); far=[(a,b) for a,b in hit if np.linalg.norm(c[a]-c[b])>.03]; print('OVERLAP: %s  dots used %d  shared %d (%.2f%%)  pairs far apart %d'%(tag,(top>=0).sum(),bad.sum(),100*bad.sum()/(top>=0).sum(),len(far)))
        if far:
            f=np.array([c[a] for a,b in far]); g=np.array([c[b] for a,b in far]); k=np.round(np.hstack([f,g])*5)/5; u,n=np.unique(k,axis=0,return_counts=True)
            for i in np.argsort(-n)[:14]: print('PAIR: %5d  %s  with  %s'%(n[i],u[i][:3],u[i][3:]))
