"""Build the four Jaladhi assets in a fresh Blender process. See Docs/handoff/log.md."""
import bpy, math, sys, json
from pathlib import Path
from math import sin,cos,pi,atan2,radians
from mathutils import Matrix, Vector as V, Euler
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parent),str(here.parent/'scenes')]
import jaladhi_constants as J
from scene_common import HELD_SEA_CENTER,HELD_SEA_H,HELD_SEA_TOWER
out=here.parents[2]/'Renders'/'blender'/'chapter02'
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.name='02.15   |   Spire and moorings'
s.unit_settings.system='METRIC'
colors={'stone':'677e86','slab':'8c9996','hair':'405662','dark':'192e40','blue':'245686','sea':'22878e','abyss':'133e56','iron':'495c6c','brass':'cf914b','paper':'f3ddba','gold':'f5b549','copper':'b75f32','roof':'993d33','turq':'23978e','sail':'d8b774','net':'78927c','boat':'186478','coal':'172438','ivory':'e2eaed','alarm':'e03621','signal':'55e8be','dead':'778488','lamp':'f9cb71','violet':'754f70','sky':'62c5d6'}
mats={}
for k,h in colors.items():
 m=bpy.data.materials.new(k)
 val=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=val
 m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=val
 p.inputs['Roughness'].default_value=.2 if k in ('sea','brass','copper') else .67
 if k in ('lamp','signal'):
  p.inputs['Emission Color'].default_value=val
  p.inputs['Emission Strength'].default_value=2
 if k=='sea':
  p.inputs['Alpha'].default_value=.43
  m.diffuse_color=(*val[:3],.43)
 mats[k]=m
def group(name,hidden=False):
 global C,par
 par=None
 C=bpy.data.collections.get(name)
 if C is None:
  C=bpy.data.collections.new(name);s.collection.children.link(C)
 C.hide_viewport=hidden; C.hide_render=hidden
def obj(name,data,loc=(0,0,0)):
 o=bpy.data.objects.new(name,data)
 C.objects.link(o)
 if par:o.parent=par
 o.location=loc
 return o
def assembly(n,loc,rot=0):
 global par
 par=None
 par=obj(n,None,loc)
 par.rotation_euler.z=radians(rot)
 par.empty_display_size=.3
 return par
def mesh(n,vs,fs,p,mat,smooth=False):
 d=bpy.data.meshes.new(n)
 d.from_pydata(vs,[],fs);d.update()
 d.materials.append(mats[mat])
 if smooth:
  for f in d.polygons:f.use_smooth=True
 return obj(n,d,p)
def loft(n,p,rings,m='stone',sides=16,smooth=False):
 # rings use (height, radius x, radius y, centre x, centre y)
 vs=[];fs=[]
 for z,x,y,u,v in rings:
  vs.extend([(u+x*cos(2*pi*i/sides),v+y*sin(2*pi*i/sides),z) for i in range(sides)])
 for a in range(len(rings)-1):
  for i in range(sides):
   j=(i+1)%sides; k=a*sides
   fs.append((k+i,k+j,k+j+sides,k+i+sides))
 k=len(vs)-sides
 fs.extend([tuple(reversed(range(sides))),tuple(k+i for i in range(sides))])
 return mesh(n,vs,fs,p,m,smooth)
def box(n,p,d,m='slab',rot=0,bevel=0):
 x,y,z=[a/2 for a in d]
 vs=[(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 o=mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],p,m)
 if rot:o.rotation_euler.z=radians(rot)
 if bevel:
  mod=o.modifiers.new('Edge radius','BEVEL');mod.width=bevel;mod.segments=2
 return o
def pole(n,a,b,r,m='iron',r2=None,segments=10):
 v=V(b)-V(a);rr=r2 if r2!=None else r
 o=loft(n,a,[(0,r,r,0,0),(v.length,rr,rr,0,0)],m,segments)
 o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 return o
def ball(n,p,d,m='stone',res=12):
 a,b,c=d
 return loft(n,p,[(c*sin(i*pi/10),a*cos(i*pi/10),b*cos(i*pi/10),0,0) for i in range(-5,6)],m,res,True)
def beam(n,a,b,w,h,m='slab'):
 v=V(b)-V(a);o=box(n,(V(b)+V(a))/2,(w,v.length,h),m)
 o.rotation_euler=v.to_track_quat('Y','Z').to_euler()
 return o
def ring(n,p,r,t,m='brass',N=32):
 vs=[];fs=[]
 for i in range(N):
  a=i*pi*2/N
  for j in range(6):
   b=j*pi/3
   vs.append(((r+t*cos(b))*cos(a),(r+t*cos(b))*sin(a),t*sin(b)))
   u=6*i;v=6*((i+1)%N)
   fs.append((u+j,v+j,v+(j+1)%6,u+(j+1)%6))
 return mesh(n,vs,fs,p,m,True)
def cable(n,points,r=.05,m='dark'):
 for u,v in zip(points,points[1:]):pole(n,u,v,r,m,segments=6)
def cam(n,at,target,lens=35,orth=0):
 d=bpy.data.cameras.new(n);d.lens=lens;d.clip_start=.05;d.clip_end=12000
 if orth:d.type='ORTHO';d.ortho_scale=orth
 o=obj(n,d,at);o.rotation_euler=(V(target)-V(at)).to_track_quat('-Z','Y').to_euler()
 return o
def dummy(x,y,z,f=1,c='gold'):
 def q(a,b,h):return (x+f*a,y+f*b,z+f*h)
 ball('Head • 1.7m adult',q(0,0,1.57),(.108*f,.115*f,.13*f),c)
 pole('Chest',q(0,0,.85),q(0,0,1.4),.14*f,c,.197*f)
 for k in [-1,1]:
  pole('Leg',q(.11*k,0,.06),q(.08*k,0,.91),.066*f,'coal',.09*f)
  pole('Arm',q(.235*k,-.04,.79),q(.155*k,0,1.35),.049*f,c,.068*f)

def asset(code,loc):
 group(code)
 root=assembly(code,loc)
 root['tracker_id']=code
 root['base_m']=list(loc)
 root.empty_display_size=.9
 return root

def finish():
 # Every mesh origin is centred on the bottom of its oriented parent-space bounds.
 # Moving an origin never moves vertices in world space. Rotating hinge empties stay at the pins.
 for o in C.objects:
  o['tracker_id']=C.name
  if o.name!=C.name:o.name=C.name+'_'+o.name.replace('   |   ','_').replace(' ','_')
  if o.type!='MESH':continue
  o.data.name=o.name
  p=o.rotation_euler.to_matrix()
  points=[p@v.co for v in o.data.vertices]
  mid=V([(min(v[j] for v in points)+max(v[j] for v in points))/2 for j in (0,1)]+[min(v.z for v in points)])
  o.data.transform(Matrix.Translation(-(p.inverted()@mid)))
  o.location+=mid
  o.data.update()
 C.asset_mark()

cx,cy=HELD_SEA_CENTER
radius=math.dist(HELD_SEA_CENTER,HELD_SEA_TOWER)
tower_angle=atan2(HELD_SEA_TOWER[1]-cy,HELD_SEA_TOWER[0]-cx)
a=asset('FX-26',(cx,cy,0))
a['centreline_m']=radius
a['crest_m']=HELD_SEA_H
# Continuous annular section. A single smooth flat crest and a clearer 28 degree arc.
N=512
vs=[];fs=[];indices=[]
for i in range(N):
 t=tower_angle+2*pi*i/N
 gap=abs(math.degrees(atan2(sin(t-tower_angle),cos(t-tower_angle))))
 thick=40+50*max(0,min(1,(gap-14)/6))
 for dr,z in [(-thick/2,0),(-thick/2,HELD_SEA_H-2),(-thick/2+2,HELD_SEA_H),(thick/2-2,HELD_SEA_H),(thick/2,HELD_SEA_H-2),(thick/2,0)]:
  vs.append(((radius+dr)*cos(t),(radius+dr)*sin(t),z))
 for j in range(6):
  u=i*6;v=((i+1)%N)*6;k=(j+1)%6
  fs.append((u+j,u+k,v+k,v+j));indices.append(1 if gap<14 else 0)
surface=mesh('Glass',vs,fs,(0,0,0),'turq',True)
surface.data.materials.append(mats['sky'])
for poly,k in zip(surface.data.polygons,indices):
 poly.material_index=k
 if poly.index%6 in [2,5]:poly.use_smooth=False
for nm,opacity in [('sky',.31),('turq',1)]:
 m=mats[nm];bs=m.node_tree.nodes.get('Principled BSDF')
 bs.inputs['Alpha'].default_value=opacity;bs.inputs['Roughness'].default_value=.14
 bs.inputs['Emission Color'].default_value=(.015,.23,.27,1)
 bs.inputs['Emission Strength'].default_value=.55
 m.diffuse_color=(*m.diffuse_color[:3],opacity)
finish()

GY=J.GATE_Y
a=asset('BOAT-16',(0,GY,-240))
a['tip_z']=100.
a['waterline_local_z']=240.
loft('Shell',(0,0,0),[(0,.35,.35,0,0),(80,6,6,0,0),(188,9,9,0,0),(248,6,6,0,0),(305,3.5,3.5,0,0),(339,.23,.23,0,0)],'ivory',64,True)
pole('Tip',(0,0,339),(0,0,340),.26,'brass',.05)
for j in range(6):
 a1=j*pi/3
 def ray(r,z):return (r*cos(a1),r*sin(a1),z)
 for r1,z1,r2,z2 in [(6.14,246,3.6,305),(3.6,305,.41,338),(9.1,188,6.14,246),(6.15,80,9.1,188)]:
  pole('Service seam',ray(r1,z1),ray(r2,z2),.15,'brass',.085)
 for k in range(20):
  pole('Charge %02d'%k,ray(6.1-.125*k,248+2.8*k),ray(5.99-.125*k,250.4+2.8*k),.12,'signal')
for z,r in [(80,6),(186,9),(201,8.4),(240,6.5),(244,6.3),(248,6),(305,3.5)]:
 ring('Shell joint',(0,0,z),r,.24,'brass',64)
finish()

# Stumps from loc_descent_gate. Clamp centres in each stump's local coordinate system.
towers=[(-34,J.ABYSS_Y-22,28,-12,4),(38,J.ABYSS_Y-30,24,16,-3),(6,J.ABYSS_Y-48,30,-26,2)]
frames=[]
for x,y,w,z,rot in towers:
 frames.append(Matrix.Translation((x,y,(J.RIM_Z+z)/2))@Euler((radians(rot),0,radians(12))).to_matrix().to_4x4())
def at(i,x,y,z):
 return frames[i]@V((x,y,z))
clamps=[at(0,-8,1,69),at(1,12,1,58),at(2,-7,-5,62)]
buoys=[(-124,GY-65,0),(134,GY-44,0),(-20,GY-142,0)]
dead_max=121.
a=asset('BOAT-17',(0,GY,min(p.z for p in clamps)))
anchors=[]
for i,(pos,fix) in enumerate(zip(buoys,clamps)):
 letter='ABC'[i]
 depth=math.dist(fix[:2],(0,GY));rb=math.dist(pos[:2],(0,GY))
 assert depth<dead_max<rb-2.5
 base=V(a.location)
 anchors.append(dict(line=letter,buoy=pos,clamp=list(fix),clamp_radius=depth,buoy_radius=rb))
 par=a
 buoy=obj(letter+'_buoy',None,V(pos)-base-V((0,0,1.36)))
 par=buoy
 loft('Float',(0,0,0),[(0,1,1,0,0),(.7,2.08,2.08,0,0),(1.43,2.18,2.18,0,0),(2.48,1.38,1.38,0,0),(2.57,.96,.96,0,0)],'alarm',32)
 for z,r in [(.97,2.16),(1.45,2.2),(2.48,1.38)]:ring('Fender',(0,0,z),r,.1,'hair')
 for j in range(8):
  t=pi*j/4
  box('Reflector',(1.82*cos(t),1.82*sin(t),1.95),(.16,.46,.25),'ivory',j*45)
 pole('Shackle pin',(-.97,0,2.72),(.97,0,2.72),.18,'brass')
 for k in (-1,1):
  pole('Clevis',(k*.64,0,2.72),(k*.64,0,3.34),.145,'gold')
 for j in range(16):
  def arc(k):return (.64*cos(k*pi/16),0,3.34+.64*sin(k*pi/16))
  pole('Release',arc(j),arc(j+1),.15,'gold')
 box('Grip',(0,-.22,2.76),(1,.19,.28),'brass',bevel=.04)
 par=a
 clamp=obj(letter+'_clamp',None,fix-base)
 clamp.rotation_euler=(frames[i].to_3x3()@Matrix.Rotation(pi/2 if i==1 else 0,3,'Y')).to_euler()
 par=clamp
 box('Clamping shoe',(0,0,.15),(2.6,2.3,.30),'ivory',bevel=.09)
 for x in (-1,1):
  for y in (-.83,.83):pole('Bolt',(x,y,.3),(x,y,.5),.18,'brass',segments=6)
 for x in (-.45,.45):box('Cheek',(x,0,.66),(.2,1.35,.73),'hair',bevel=.08)
 pole('Pivot',(-.66,0,.93),(.66,0,.93),.18,'gold')
 par=a
 p=V(pos)-base
 v=V((pos[0],pos[1]-GY,0)).normalized()
 cable(letter+'_upper',[V((0,0,14-a.location.z))+v*6.1,p+V((0,0,1.38))],.135,'hair')
 end=fix-base+clamp.rotation_euler.to_matrix()@V((0,0,.93))
 cable(letter+'_lower',[p-V((0,0,1.15)),end],.115,'iron')
finish()

# An independent mooring on the east side of tower B. Inner deck swings up.
a=asset('BOAT-15',(52.5,J.ABYSS_Y-30,-.37))
a.rotation_euler.z=pi
b1=obj('Fixed axis',None,(0,0,.99));par=b1
def leaf():
 for i in range(6):
  box('Floating floor',(-5.25,-5+i*2,0),(10.46,1.96,.32),'ivory',bevel=.03)
 for x in [-.21,-5.25,-10.29]:
  box('Cross frame',(x,0,-.23),(.37,12,.26),'hair')
 for y in [-5.72,5.72]:
  box('Pontoons',(-5.25,y,-.52),(10.4,.52,.94),'brass',bevel=.15)
  for i in range(5):
   x=-1.25-2*i;pole('Safety rail',(x,y,.16),(x,y,1.1),.045,'iron')
  pole('Safety rail',(-1.25,y,1.1),(-9.25,y,1.1),.06,'iron')
  for i in range(10):
   box('Warning',(-.6-i,y*.929,.174),(.53,.38,.02),'gold',rot=18)
 for x in [-.65,-9.85]:
  for y in [-4.7,4.7]:
   ring('Tie eye',(x,y,.26),.14,.04,'hair').rotation_euler.x=pi/2
leaf()
pole('Pivot',(0,-6,0),(0,6,0),.26,'gold')
b=obj('outer leaf hinge',None,(-10.5,0,0));par=b;leaf()
pole('Hinge barrel',(0,-6,0),(0,6,0),.32,'gold')
for j in range(6):
 pole('Hinge band',(0,j*2-5.4,0),(0,j*2-4.9,0),.36,'iron')
for fr,base,outer in [(1,0,0),(24,0,0),(64,8,-38),(92,13,-76),(120,13,-76),(168,0,0)]:
 for part,angle in [(b1,base),(b,outer)]:
  part.rotation_euler.y=radians(angle)
  part.keyframe_insert(data_path='rotation_euler',frame=fr)

par=a
for y in [-4,4]:
 p=at(1,11.7,-y,67)
 p=V((a.location.x-p.x,a.location.y-p.y,p.z-a.location.z))
 cable('Independent bridle',[(0,y,.99),p],.075,'iron')
finish()

group('SET-28   |   Stumps and lip')
for i,(x,y,w,z,rot) in enumerate(towers):
 a=assembly('SET-28_'+str(i),(x,y,(J.RIM_Z+z)/2))
 a.rotation_euler=frames[i].to_euler()
 box('Stump',(0,0,0),(w,w,z-J.RIM_Z),'stone',bevel=.12)
 for k in range(2,int(z-J.RIM_Z),8):
  box('Level',(0,0,k-(z-J.RIM_Z)/2),(w+.38,w+.38,.31),'hair')
par=None
box('Rim',(0,J.ABYSS_Y-250,J.RIM_Z-225),(1200,500,450),'hair')
box('Floor',(0,GY,-605),(1200,1200,10),'abyss')
for k in [-1,1]:box('Gate pier',(k*45,GY,-520),(70,60,160),'stone')
for i in range(8):box('Gate tier',(0,GY,-440+i*5+2.5),(160-i*9,60-i*4,5),'slab')
group('FX-41   |   radius limit')
pole('Test disc',(0,GY,0),(0,GY,.035),dead_max,'dead',segments=128)
group('SET-27   |   surface')
box('Water',(0,GY,-.05),(4600,4600,.1),'sea')
mats['sea'].node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=1
group('Clearance marks')
for j in range(4):dummy(60,3568.9+.76*j,-1.36,1,['roof','blue','turq','sail'][j])
group('Cameras and lighting')
sun=bpy.data.lights.new('Morning','SUN')
sun.energy=3.7;sun.color=(1,.89,.75);sun.angle=.17
obj('Key',sun,(0,GY,200)).rotation_euler=(.72,-.42,-.64)
world=bpy.data.worlds.new('Water sky');world.use_nodes=True
world.node_tree.nodes.get('Background').inputs[0].default_value=(.42,.60,.78,1)
world.node_tree.nodes.get('Background').inputs[1].default_value=.7
angles=[
 ('01-station',(-194,3852,173),(0,3628,15),27),
 ('02-release',(-117,3587,4.5),(-124,3595,1),42),
 ('03-platform',(85,3551,15),(60,3570,1),35),
 ('04-pocket',(60,3546,.3),(60,3570,1),41),
 ('05-clamp',(-49,3581,-7),tuple(clamps[0]),45),
 ('06-section',(590,3640,-248),(0,3640,-248),35),
 ('07-plan',(0,3590,500),(0,3590,0),35)]
cs=[]
for i,(name,eye,target,lens) in enumerate(angles):
 cs.append(cam(name,eye,target,lens,1360 if i==5 else 390 if i==6 else 0))
def configure(sc,camera,frame=1):
 sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=False
 sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.resolution_percentage=100
 sc.world=world;sc.camera=camera;sc.unit_settings.system='METRIC'
 sc.frame_end=168;sc.frame_set(frame)
 for name,fr in [('Open',1),('Inrush',24),('Folded',92),('Lift',120),('Clear',168)]:sc.timeline_markers.new(name,frame=fr)
def viewport():
 for sc in bpy.data.screens:
  for area in sc.areas:
   if area.type=='VIEW_3D':
    v=area.spaces.active;v.clip_end=12000;v.clip_start=.04;v.overlay.show_overlays=False
    v.shading.color_type='MATERIAL';v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
    v.region_3d.view_distance=200;v.region_3d.view_perspective='CAMERA'
s.name='01-station'
allcols=list(s.collection.children)
s.collection.children.unlink(bpy.data.collections['FX-26'])
configure(s,cs[0])
for i,c in enumerate(cs[1:],1):
 sc=bpy.data.scenes.new(c.name)
 for col in allcols:
  if col.name=='FX-26':continue
  if i in (3,4,5) and col.name.startswith(('SET-27','FX-41')):continue
  if i==3 and col.name.startswith('SET-28'):continue
  sc.collection.children.link(col)
 configure(sc,c,103 if i==3 else 1)
# Isolated wall for use through File > Append > Collection.
wall=bpy.data.scenes.new('08-Held-Sea')
for key in ['FX-26','Cameras and lighting']:wall.collection.children.link(bpy.data.collections[key])
C=bpy.data.collections['Cameras and lighting'];par=None
wc=cam('Wall inspection',(60,-340,44),(900,1000,409),31)
configure(wall,wc)
viewport()
(out/'placements.json').write_text(json.dumps(dict(units='m',wall_radius=radius,centre=HELD_SEA_CENTER,tower=HELD_SEA_TOWER,crest=HELD_SEA_H,gate=[0,GY,J.ABYSS_Z],platform=[52.5,J.ABYSS_Y-30,-.37],spire_base=[0,GY,-240],spire_top=100,grey_limit=dead_max,lines=anchors),indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Jaladhi-Assets.blend'),compress=True)
