# look3.py OUT names...   Photographs him in a plain bright room. HIM says which one
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from atlas import *
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=P_+'/'+os.environ.get('HIM','him3')+'/ready.blend')
CAM={'front':((.05,-2.35,1.22),(0,-.12,.98),30),'mask':((.16,-1.05,1.17),(0,-.22,1.19),25),'side':((1.45,-1.05,1.30),(.02,-.12,1.02),33),'back':((.75,1.45,1.62),(0,-.05,1.05),33),'eyes':((0,-.20,1.29),(0,-.62,.80),72),'legs':((-1.2,-2.0,.75),(0,-.15,.42),30),'chest':((-.22,-1.05,1.20),(-.02,-.05,1.02),27),'sleeve':((.95,-.70,1.15),(.24,-.15,.93),28),
  # and for the standing one
  'up':((.35,-4.1,1.25),(0,0,.94),28),'upside':((3.3,-2.4,1.35),(0,0,.94),28),'upback':((-1.5,3.8,1.45),(0,0,.94),28),'upchest':((.35,-1.75,1.45),(0,0,1.28),30),'upcuff':((1.25,-1.15,1.05),(.33,0,.92),26)}
bpy.ops.mesh.primitive_plane_add(size=8,location=(0,0,-.004)); m=bpy.data.materials.new('floor'); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'].default_value=(.72,.73,.75,1); bpy.context.object.data.materials.append(m)
studio({n:CAM[n] for n in A[1:]},A[0],(1000,1000),int(os.environ.get('SMP','36')),float(os.environ.get('SKY','.62')),float(os.environ.get('KEY','1')))
