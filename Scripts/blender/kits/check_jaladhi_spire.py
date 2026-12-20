"""Open a generated kit, verify its anchors, and stage the wall in the actual market shot."""
import bpy,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(__file__).resolve().parents[3]/'Renders'/'blender'
base=out/'chapter02'
assets=base/'Jaladhi-Assets.blend'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.open_mainfile(filepath=str(assets))
def shot(s,frame):
 bpy.context.window.scene=s
 s.frame_set(frame)
 s.render.resolution_percentage=85
 s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.max_bounces=1;s.cycles.use_denoising=False
 s.render.filepath=str(base/(s.name+'.png'))
 if '--norender' not in sys.argv:bpy.ops.render.render(write_still=True)
for name in ['BOAT-15','BOAT-16','BOAT-17','FX-26']:
 c=bpy.data.collections[name]
 assert all(o.name.startswith(name) for o in c.objects)
 assert len([o for o in c.objects if not o.parent])==1
 print('PASS',name,len(c.objects),bpy.data.objects[name].location[:])
for i in range(1,8):
 s=next(sc for sc in bpy.data.scenes if sc.name.startswith('%02d-'%i))
 if i==4:
  hinge=next(o for o in s.objects if 'outer_leaf' in o.name)
  bpy.context.window.scene=s
  s.frame_set(1);before=hinge.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.copy();s.frame_set(102)
  print('Hinge',hinge.evaluated_get(bpy.context.evaluated_depsgraph_get()).rotation_euler[:],hinge.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation[:])
  assert (before.translation-hinge.evaluated_get(bpy.context.evaluated_depsgraph_get()).matrix_world.translation).length>1
 shot(s,103 if i==4 else 1)
shot(bpy.data.scenes["08-Held-Sea"],1)
s=bpy.data.scenes['01-station']
bpy.context.window.scene=s
s.frame_set(1)
for name,lo,hi in [('BOAT-16',-240,100),('BOAT-15',-.37,1.78)]:
 z=[(o.matrix_world@v.co).z for o in bpy.data.collections[name].objects if o.type=='MESH' for v in o.data.vertices]
 print('Bounds',name,min(z),max(z))
 assert abs(min(z)-lo)<.02 and abs(max(z)-hi)<.08
bpy.ops.wm.open_mainfile(filepath=str(out/'scenes'/'market_steps'/'loc_market_steps.blend'))
sc=bpy.context.scene
sc.name='09-Market-Steps'
for col in sc.collection.children:
 print('Market layer',col.name)
for o in list(sc.objects):
 hide=o.name.startswith(('held_sea_wall','slot_','label_','path_')) or o.type=='FONT'
 if 'scene' in o:hide=hide or o['scene']!='2.5'
 elif 'when' in o:hide=hide or ('2.5' not in o['when'].split(','))
 o.hide_render=o.hide_viewport=hide
with bpy.data.libraries.load(str(assets)) as (a,b):b.collections=['FX-26']
sc.collection.children.link(b.collections[0])
sc.camera=bpy.data.objects['shot_2.5_wall']
sc.render.resolution_x=1600;sc.render.resolution_y=900
sc.world.use_nodes=True
sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.48,.63,1)
sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.88
light=bpy.data.lights.new("Sky",'SUN');light.energy=2.25
sun=bpy.data.objects.new('Sun',light);sc.collection.objects.link(sun);sun.rotation_euler=(.36,-.62,-.82)
for m in bpy.data.materials:
 if m.name=='m_water':
  m.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=1
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   v=area.spaces.active;v.clip_end=12000;v.clip_start=.04;v.overlay.show_overlays=False
   v.shading.color_type='MATERIAL';v.region_3d.view_perspective='CAMERA'
bpy.context.view_layer.update()
cam=sc.camera
for n,p in [('tower',(900,1000,62)),('child',bpy.data.objects['char_varun_looking_back_2.5'].matrix_world.translation),('east',(165,30,60)),('middle',(0,0,60))]:
 u,v,d=world_to_camera_view(sc,cam,Vector(p))
 print('In frame',n,u,v,d)
 assert 0<u<1 and 0<v<1 and d>0
sc.render.engine='CYCLES'
sc.cycles.samples=8;sc.cycles.use_denoising=False
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Market-Steps-2.5.blend'),compress=True)
shot(sc,1)
