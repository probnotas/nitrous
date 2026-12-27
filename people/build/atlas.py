# atlas.py: one picture for a whole person. Packs the flat pieces, paints them with ink.py, and turns the relief into real shape
from flat import *
import ink, time
TALK=1
def pack(objs,imp):   # flat pieces of all objects side by side in one square. imp: how much room a piece gets
    for o in objs:
        me=o.data; uv=getuv(me,'flat'); k=imp.get(o['ink'],1.); l,s,t=corners(me); isl=islands(me,uv); li=np.repeat(isl,t); c=rest(me)[l]; f=np.ones(len(l))
        if callable(k):
            for i in range(isl.max()+1): m=li==i; f[m]=float(np.mean(k(c[m])))
        else: f[:]=k
        out=np.empty_like(uv)
        for i in range(isl.max()+1): m=li==i; out[m]=uv[m]*f[m][:,None]+[i*2.0,0]
        setuv(me,'bake',out+np.array([0,objs.index(o)*3.])); me.uv_layers.active=me.uv_layers['bake']
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); S=bpy.context.scene; S.tool_settings.use_uv_select_sync=True; bpy.ops.uv.pack_islands(rotate=True,scale=True,margin_method='FRACTION',margin=.0014,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def paint(objs,N):   # returns colour, height, roughness, metal and what is used of the picture
    t0=time.time(); C=np.full((N,N,3),.7,'f'); H=np.zeros((N,N),'f'); R=np.full((N,N),.6,'f'); M=np.zeros((N,N),'f'); hit=np.zeros((N,N),'u1'); G=np.zeros((N,N,9),'f')
    for o in objs:
        if o['ink'] not in ink.INK: continue
        me=o.data; now=co(me).copy(); r=rest(me); setco(me,r); nr=normals(me).copy(); setco(me,now); tl,tv,_=tris(me); a=me.attributes.get('extra'); e=np.zeros(len(r),'f'); a and a.data.foreach_get('value',e); vals=np.concatenate([r[tv],nr[tv],getuv(me,'flat')[tl],e[tv][...,None]],2); h=np.zeros((N,N),'u1'); raster(getuv(me,'bake')[tl],vals,N,G,h); k=(h>0)&((h==2)|(hit==0)); ys,xs=np.nonzero(k)
        for i in range(0,len(ys),400000):
            a,b=ys[i:i+400000],xs[i:i+400000]; q=G[a,b].astype('d'); n=q[:,3:6]; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); c,hh,ro,mt=ink.INK[o['ink']](q[:,:3],n,q[:,6:8],q[:,8:9]); C[a,b]=c; H[a,b]=hh; R[a,b]=ro; M[a,b]=mt
        hit[k]=np.maximum(hit[k],h[k]); TALK and print('PAINT',o.name,o['ink'],'%.1f%% of the picture, %.0f s'%(100*(h==2).mean(),time.time()-t0))
    return C,H,R,M,hit
def lowpass(H,hit,s):   # soften the relief without leaking over the edges of a piece
    m=(hit>0).astype('f'); r=int(3*s+1); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2).astype('f'); k/=k.sum()
    def b(a):
        for ax in(0,1): a=sum(w*np.roll(a,i-r,ax) for i,w in enumerate(k))
        return a
    return b(H*m)/np.maximum(b(m),1e-4)*m
def sample(a,uv): N=a.shape[0]; u=np.clip(uv*N-.5,0,N-1.001); i=u.astype(int); f=u-i; x,y=i.T; fx,fy=f.T; g=lambda q:q; return (a[y,x]*(1-fx)+a[y,x+1]*fx)*(1-fy)+(a[y+1,x]*(1-fx)+a[y+1,x+1]*fx)*fy
def lift(o,H):   # push every point out by the relief there
    me=o.data; l,_,_=corners(me); uv=getuv(me,'bake'); h=sample(H,uv); s=np.bincount(l,h,len(me.vertices)); c=np.bincount(l,minlength=len(me.vertices)).clip(1); setco(me,co(me)+normals(me)*(s/c)[:,None])
def image(name,a,cs,path=None,exr=False):
    N=a.shape[0]; a=a if a.ndim==3 else np.dstack([a]*3); im=bpy.data.images.new(name,N,N,float_buffer=exr); im.colorspace_settings.name=cs; im.pixels.foreach_set(np.dstack([a,np.ones((N,N),'f')]).astype('f').ravel()); im.update()
    if path: im.filepath_raw=path; im.file_format='OPEN_EXR' if exr else 'PNG'; im.save()
    else: im.pack()
    return im
srgb=lambda a:np.where(a<.0031308,a*12.92,1.055*np.maximum(a,1e-6)**(1/2.4)-.055)
def cloth(C,H,R,M,hit,fine):   # one material for everything painted
    m=bpy.data.materials.new('P_painted'); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='bake'
    def tx(im,ip='Cubic'): n=t.nodes.new('ShaderNodeTexImage'); n.image=im; n.interpolation=ip; t.links.new(u.outputs[0],n.inputs[0]); return n.outputs[0]
    t.links.new(tx(image('ink_c',srgb(C),'sRGB')),b.inputs['Base Color']); s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tx(image('ink_r',np.dstack([R,M,np.clip((R-.6)*3,0,1)]),'Non-Color')),s.inputs[0]); t.links.new(s.outputs[0],b.inputs['Roughness']); t.links.new(s.outputs[1],b.inputs['Metallic']); q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=.10; t.links.new(s.outputs[2],q.inputs[0]); t.links.new(q.outputs[0],b.inputs['Sheen Weight']); b.inputs['Specular IOR Level'].default_value=.42
    bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.001; bp.inputs['Strength'].default_value=1; t.links.new(tx(image('ink_h',(H-fine)*1000,'Non-Color',exr=True)),bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal']); return m
def studio(cams,out,res=(1000,1150),smp=40,sky=.75,key=1.):   # a bright white room to judge things in
    S=bpy.context.scene; S.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices(); [setattr(d,'use',d.type=='METAL') for d in pr.devices]; S.cycles.device='GPU'; S.cycles.samples=smp; S.cycles.use_denoising=True; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.93,.96,1,1); bg.inputs[1].default_value=sky; S.view_settings.view_transform='Standard'
    l=bpy.data.lights.new('k','AREA'); l.energy=26*key; l.size=1.6; k=bpy.data.objects.new('k',l); S.collection.objects.link(k); k.location=(-.7,-1.3,2.9); k.rotation_euler=(V((0,0,1.55))-V(k.location)).to_track_quat('-Z','Y').to_euler(); S.render.resolution_x,S.render.resolution_y=res; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=94
    for n,(p,q,fov) in cams.items():
        c=bpy.data.objects.new(n,bpy.data.cameras.new(n)); S.collection.objects.link(c); c.location=p; c.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.sensor_fit='VERTICAL'; c.data.angle=math.radians(fov); c.data.clip_start=.02; S.camera=c; S.render.filepath=out+'_'+n+'.jpg'; t=time.time(); bpy.ops.render.render(write_still=True); print('STUDIO',n,'%.0f s'%(time.time()-t))
