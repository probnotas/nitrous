# look.py SAMPLES PERCENT shot...    Puts the people in a copy of the room (never saved) and renders tests/look_<shot>.png
import sys,os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,P+'/build')
from lib import *
A=sys.argv[sys.argv.index('--')+1:]; SMP,PCT,SH=int(A[0]),int(A[1]),A[2:]
bpy.ops.wm.open_mainfile(filepath=os.path.dirname(P)+'/realistic-room/realistic-room.blend',use_scripts=False); S=bpy.context.scene
def mat(name,col=(.8,.8,.8),rough=.6,metal=0,**k):
    m=bpy.data.materials.new('P_'+name); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for q,v in k.items(): b.inputs[q.replace('_',' ')].default_value=v
    return m,t,b
def fabric(tag,k,weave,sheen,crinkle):
    m,t,b=mat(tag+k,rough=.6); L=t.links; N=t.nodes.new
    def im(s,cs): n=N('ShaderNodeTexImage'); n.image=bpy.data.images.load(P+'/tex/%s_%s_%s'%(tag,k,s)); n.image.colorspace_settings.name=cs; return n
    L.new(im('c.png','sRGB').outputs[0],b.inputs['Base Color']); L.new(im('r.png','Non-Color').outputs[0],b.inputs['Roughness']); b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=.35
    a=N('ShaderNodeAttribute'); a.attribute_name='rest'; w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=900; w.inputs['Detail'].default_value=1; L.new(a.outputs['Vector'],w.inputs['Vector']); b0=N('ShaderNodeBump'); b0.inputs['Distance'].default_value=weave; b0.inputs['Strength'].default_value=.6; L.new(w.outputs[0],b0.inputs['Height'])
    c=N('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=16; c.inputs['Detail'].default_value=4; c.inputs['Distortion'].default_value=1.4; L.new(a.outputs['Vector'],c.inputs['Vector']); b1=N('ShaderNodeBump'); b1.inputs['Distance'].default_value=crinkle; L.new(c.outputs[0],b1.inputs['Height']); L.new(b0.outputs[0],b1.inputs['Normal'])
    b2=N('ShaderNodeBump'); b2.inputs['Distance'].default_value=.02; L.new(im('h.exr','Non-Color').outputs[0],b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal']); return m
def visor():
    m,t,b=mat('visor'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.04; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.76,.60,1); f=t.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.12; x=t.nodes.new('ShaderNodeMixShader'); t.links.new(f.outputs[0],x.inputs[0]); t.links.new(tr.outputs[0],x.inputs[1]); t.links.new(g.outputs[0],x.inputs[2]); o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); t.links.new(x.outputs[0],o.inputs[0]); return m
M_={'skin':mat('skin',(.165,.078,.047),.48,Subsurface_Weight=.12,Subsurface_Radius=(.012,.004,.002))[0],'skin2':mat('skin2',(.56,.33,.23),.5,Subsurface_Weight=.15,Subsurface_Radius=(.012,.004,.002))[0],'glove':mat('glove',(.66,.66,.66),.75,Sheen_Weight=.1)[0],'plastic':mat('plastic',(.80,.81,.81),.24,Coat_Weight=.3)[0],'grey':mat('grey',(.35,.35,.36),.7)[0],'black':mat('black',(.012,.012,.013),.35)[0],'metal':mat('metal',(.75,.76,.77),.25,1)[0],'chrome':mat('chrome',(.72,.73,.74),.12,1)[0],'visor':visor(),'hair':mat('hair',(.011,.007,.005),.42)[0],'boot':mat('boot',(.74,.735,.71),.42)[0],'cover':mat('cover',(.62,.64,.66),.7,Sheen_Weight=.1)[0],'chairpad':mat('chairpad',(.36,.35,.33),.6)[0],'suit2':mat('suit2',(.68,.69,.70),.8,Sheen_Weight=.1)[0],'balaclava':mat('balaclava',(.66,.66,.65),.85,Sheen_Weight=.1)[0]}
PAINTED=('jacket','trousers','mask','hood','suit')
def bring(tag,places):
    with bpy.data.libraries.load(P+'/%s.blend'%tag) as (a,b): b.objects=list(a.objects)
    for i,(loc,deg) in enumerate(places):
        e=bpy.data.objects.new('%s_%d'%(tag,i),None); S.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,math.radians(deg))
        for o in b.objects:
            if o is None or o.type!='MESH': continue
            o.modifiers.clear() if i==0 and any(q.type=='ARMATURE' for q in o.modifiers) else None
            n=o if i==0 else o.copy(); S.collection.objects.link(n); n.parent=e
            if i==0:
                k=o['mat']; m=fabric(tag,k,*{'jacket':(.00012,.08,.0030),'trousers':(.00015,.1,.0045),'mask':(.00008,.1,.0004),'hood':(.00015,.12,.0025),'suit':(.0002,.12,.0075)}[k]) if k in PAINTED else M_[k]; o.data.materials.clear(); o.data.materials.append(m)
                if k in PAINTED: s=o.modifiers.new('ss','SUBSURF'); s.levels=0; s.render_levels=1
bring('player1',[((-.03,.52,0),0)]); bring('worker1',[((-1.36,1.95,.004),-90),((1.50,3.45,.004),90)])
def cam(n,p,t,fov): c=bpy.data.objects.new(n,bpy.data.cameras.new(n)); S.collection.objects.link(c); c.location=p; c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); c.data.sensor_fit='VERTICAL'; c.data.angle=math.radians(fov); c.data.clip_start=.02; return c
CAMS={'wide':None,'zoom':((.62,.98,1.52),(-.04,.12,.80),44,1280,720),'front':((.55,-1.35,1.30),(-.03,.35,.82),40,900,1000),'mask':((.12,-.42,1.12),(-.03,.30,1.14),24,900,900),'back':((.75,1.75,1.45),(-.03,.45,.95),34,900,900),'worker':((-.55,-.05,1.45),(-1.45,1.9,1.02),40,800,1000),'whead':((-1.75,1.05,1.62),(-1.62,1.93,1.52),30,800,800)}
S.cycles.samples=SMP; S.cycles.use_denoising=True; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.render.use_persistent_data=True
import time
for s in SH:
    t=time.time()
    if s=='wide': S.camera=bpy.data.objects['CAM_Photo_Match']; S.render.resolution_x,S.render.resolution_y=1672,941
    else: p,q,f,rx,ry=CAMS[s]; S.camera=cam(s,p,q,f); S.render.resolution_x,S.render.resolution_y=rx,ry
    S.render.resolution_percentage=PCT; S.render.filepath=P+'/tests/look_%s.png'%s; S.render.image_settings.file_format='PNG'; bpy.ops.render.render(write_still=True); print('LOOK',s,'%.0f s'%(time.time()-t))
