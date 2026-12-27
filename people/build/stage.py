# stage.py: the people's materials, and placing them in a copy of the room. Nothing here saves the room
from lib import *
P=P_
def room(): bpy.ops.wm.open_mainfile(filepath=os.path.dirname(P)+'/realistic-room/realistic-room.blend',use_scripts=False); return bpy.context.scene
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
def handmarks(o,rig):   # writes down, for every point of the hands, where on which finger it sits, so nails and creases can be painted there
    me=o.data; n=len(me.vertices); r=np.empty(n*3,'f'); me.attributes['rest'].data.foreach_get('vector',r); r=r.reshape(-1,3); now=co(me).copy(); setco(me,r); me.update(); N=normals(me).copy(); setco(me,now); me.update()
    names=[g.name for g in o.vertex_groups]; W=np.zeros((n,len(names)))
    for i,v in enumerate(me.vertices):
        for g in v.groups: W[i,g.group]=g.weight
    top=np.array(names)[W.argmax(1)]; A=np.tile(np.array([-1.,0,0]),(n,1)); K=np.full(n,.05); J=lambda k:rig.data.bones[k]
    for s in 'LR':
        z=np.array(J('hand.'+s).matrix_local.col[2][:3]); m=np.char.endswith(top,'.'+s); A[m,2]=N[m]@z
        for f in('thumb','index','middle','ring','pinky'):
            for i in(1,2,3):
                k='%s%d.%s'%(f,i,s); m=top==k
                if not m.any(): continue
                b=J(k); h=np.array(b.head_local); t=np.array(b.tail_local); d=(t-h)/np.linalg.norm(t-h); L=np.linalg.norm(t-h); z=np.array(b.matrix_local.col[2][:3])
                if f=='thumb': pn=np.array(J('hand.'+s).matrix_local.col[2][:3]); rad=np.array(J('index1.'+s).head_local)-np.array(J('pinky1.'+s).head_local); rad/=np.linalg.norm(rad); z=.8*pn+.6*rad; z-=d*(z@d); z/=np.linalg.norm(z)
                x=np.cross(d,z); q=(r[m]-h); u=q@d; A[m,2]=N[m]@z; K[m]=abs(L-u) if i==1 else np.minimum(abs(u),abs(L-u)) if i==2 else abs(u)
                if i==3: lat=q@x; A[m,0]=u/u.max(); A[m,1]=(lat-(lat.max()+lat.min())/2)/((lat.max()-lat.min())/2)
    a=me.attributes.new('nail','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',A.astype('f').ravel()); a=me.attributes.new('joint','FLOAT','POINT'); a.data.foreach_set('value',K.astype('f'))
def skin():
    m,t,b=mat('skin',(.2,.09,.05),.46,Subsurface_Weight=.12,Subsurface_Radius=(.012,.004,.002)); L=t.links
    def N(k,*ins,**kw):
        n=t.nodes.new('ShaderNode'+k); [setattr(n,q,v) for q,v in kw.items()]
        for i,v in enumerate(ins):
            if v is None: continue
            L.new(v,n.inputs[i]) if hasattr(v,'is_output') else setattr(n.inputs[i],'default_value',v)
        return n.outputs[0]
    M2=lambda op,a,b_=None,c=None: N('Math',a,b_,c,operation=op); st=lambda v,a,c: N('MapRange',v,a,c,0.,1.,interpolation_type='SMOOTHSTEP')
    def mix(f,a,c): n=t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; L.new(f,n.inputs[0]); [L.new(v,n.inputs[i]) if hasattr(v,'is_output') else setattr(n.inputs[i],'default_value',(*v,1)) for i,v in((6,a),(7,c))]; return n.outputs[2]
    at=lambda k,o: next(q for q in[t.nodes.new('ShaderNodeAttribute')] if not setattr(q,'attribute_name',k)).outputs[o]
    sp=t.nodes.new('ShaderNodeSeparateXYZ'); L.new(at('nail','Vector'),sp.inputs[0]); u,s,f=sp.outputs; k=at('joint','Fac'); P0=at('rest','Vector')
    no=lambda sc,de: N('TexNoise',P0,None,sc,de); back=st(f,-.35,.25); wob=M2('MULTIPLY_ADD',no(160.,2.),.0022,-.0011); kk=M2('ADD',k,wob)
    near=M2('POWER',2.718,M2('MULTIPLY',M2('POWER',M2('DIVIDE',k,.0062),2.),-1.)); wr=M2('MULTIPLY',M2('MULTIPLY',M2('SINE',M2('MULTIPLY',kk,2850.)),near),back); line=M2('MULTIPLY',st(M2('ABSOLUTE',kk),.0016,.0002),M2('SUBTRACT',1.,back))
    e=M2('ADD',M2('POWER',M2('ABSOLUTE',M2('DIVIDE',M2('SUBTRACT',u,.72),.26)),3.),M2('POWER',M2('ABSOLUTE',M2('DIVIDE',s,.70)),3.)); on=M2('MULTIPLY',st(e,1.04,.92),st(f,.05,.2)); rim=M2('MULTIPLY',M2('MULTIPLY',st(e,1.7,1.0),M2('SUBTRACT',1.,on)),st(f,.05,.2))
    c=mix(no(55.,3.),(.150,.062,.034),(.245,.112,.062)); c=mix(M2('MULTIPLY',M2('SUBTRACT',1.,back),.75),c,(.40,.215,.145)); c=mix(M2('MULTIPLY',near,M2('MULTIPLY',back,.55)),c,(.085,.036,.022)); c=mix(M2('MULTIPLY',line,.6),c,(.14,.06,.035)); c=mix(M2('MULTIPLY',rim,.6),c,(.075,.032,.02)); c=mix(on,c,(.33,.165,.115)); c=mix(M2('MULTIPLY',on,st(u,.91,.95)),c,(.50,.37,.29)); L.new(c,b.inputs['Base Color'])
    L.new(M2('SUBTRACT',.47,M2('MULTIPLY',on,.24)),b.inputs['Roughness']); hgt=M2('ADD',M2('ADD',M2('MULTIPLY',wr,.00016),M2('MULTIPLY',line,-.0003)),M2('ADD',M2('MULTIPLY',no(700.,2.),.00022),M2('MULTIPLY',on,.00035))); bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=1; L.new(hgt,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def visor():
    m,t,b=mat('visor'); g=t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.04; tr=t.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.93,.76,.60,1); f=t.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value=.12; x=t.nodes.new('ShaderNodeMixShader'); t.links.new(f.outputs[0],x.inputs[0]); t.links.new(tr.outputs[0],x.inputs[1]); t.links.new(g.outputs[0],x.inputs[2]); o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); t.links.new(x.outputs[0],o.inputs[0]); return m
M_={}
def makemats(): M_.update({'board':mat('board',(.10,.10,.105),.35)[0],'paper':mat('paper',(.74,.74,.72),.8)[0],'skin':skin(),'skin2':mat('skin2',(.56,.33,.23),.5,Subsurface_Weight=.15,Subsurface_Radius=(.012,.004,.002))[0],'glove':mat('glove',(.66,.66,.66),.75,Sheen_Weight=.1)[0],'plastic':mat('plastic',(.80,.81,.81),.24,Coat_Weight=.3)[0],'grey':mat('grey',(.35,.35,.36),.7)[0],'black':mat('black',(.012,.012,.013),.35)[0],'metal':mat('metal',(.75,.76,.77),.25,1)[0],'chrome':mat('chrome',(.72,.73,.74),.12,1)[0],'visor':visor(),'hair':mat('hair',(.011,.007,.005),.42)[0],'sole':mat('sole',(.70,.695,.675),.6)[0],'boot':mat('boot',(.74,.735,.71),.42)[0],'cover':mat('cover',(.62,.64,.66),.7,Sheen_Weight=.1)[0],'chairpad':mat('chairpad',(.36,.35,.33),.6)[0],'suit2':mat('suit2',(.68,.69,.70),.8,Sheen_Weight=.1)[0],'balaclava':mat('balaclava',(.66,.66,.65),.85,Sheen_Weight=.1)[0]})
PAINTED=('jacket','trousers','mask','hood','suit')
def bring(tag,places,sub=1,rig=False):
    S=bpy.context.scene
    if not M_: makemats()
    with bpy.data.libraries.load(P+'/%s.blend'%tag) as (a,b): b.objects=list(a.objects)
    for i,(loc,deg) in enumerate(places):
        e=bpy.data.objects.new('%s_%d'%(tag,i),None); S.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,math.radians(deg))
        for o in b.objects:
            if o is None or o.type!='MESH': continue
            o.modifiers.clear() if i==0 and any(q.type=='ARMATURE' for q in o.modifiers) else None
            n=o if i==0 else o.copy(); S.collection.objects.link(n); n.parent=e
            if i==0:
                k=o['mat']; m=fabric(tag,k,*{'jacket':(.00012,.08,.0030),'trousers':(.00015,.1,.0045),'mask':(.00008,.1,.0004),'hood':(.00015,.12,.0025),'suit':(.0002,.12,.0022)}[k]) if k in PAINTED else M_[k]; o.data.materials.clear(); o.data.materials.append(m)
                if k in PAINTED: s=o.modifiers.new('ss','SUBSURF'); s.levels=0; s.render_levels=sub
    return [o for o in b.objects if o is not None]
