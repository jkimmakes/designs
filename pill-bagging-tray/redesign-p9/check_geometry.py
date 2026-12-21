"""Actual-mesh checks before a prototype is sliced. No force prediction."""
import sys,json,math,hashlib,time
import numpy as np
from build import *
sys.path.insert(0,str(P8))
from axis_rays import AxisRays
from check_revision import motion_certificate

def main():
 report={'prototype':C['prototype'],'physical_testing':'NOT RUN','checks':{},'scope':'Geometric fit and prescribed deformation/path checks only. PLA print does not establish PETG force, fatigue or final pouring reliability.'}
 def record(name,data):
  report['checks'][name]=data;(ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(name+': pass',flush=True)
 Bm=read(ROOT/'exports/body.stl');B=solid(Bm)
 mfst=json.loads((ROOT/'manifest.json').read_text())
 for name,sha in mfst['exports'].items():
  p=ROOT/'exports'/name;m=read(p)
  assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
  assert m.is_watertight and m.is_winding_consistent and len(m.split())==1
 record('closed_connected_exports',{'count':len(mfst['exports'])})
 ray=AxisRays(Bm,0,(-1,245));webs=[]
 for u in [5,28.0,29.8,31.0]:
  z=C['daily']['seat_z']+3;levels=ray.levels(u,z)
  # The six complete interior web intervals have both receiver pockets.
  widths=np.diff(levels.reshape(-1,2),axis=1).flatten()
  inner=widths[1:-1];assert len(inner)==6 and min(inner)>=2.3999,(u,levels)
  webs.extend(inner.tolist())
 record('actual_webs',{'minimum_mm':min(webs),'sampled_sections':4,'interior_webs_per_section':6})
 L=solid(read(P8/'exports/lid.stl'))
 for family,name,rname,center in [('daily','daily_scoop','daily_rigid',mfst['sample_day_center_x']),('overflow','overflow_drawer','overflow_rigid',0)]:
  f=C[family];part=solid(read(ROOT/'exports'/f'{name}.stl'));rigid=solid(read(ROOT/'exports'/f'{rname}.stl'))
  off=f.get('retention_offset_u',0);ls=leaf_solids(f['width'],offset=off);leaf=ls[0]+ls[1]
  assert abs((B^body_pose(part,family,center)).volume())<1e-5
  assert abs((L^body_pose(part,family,center)).volume())<1e-5
  assert (B^body_pose(part.translate([.25,0,0]),family,center)).volume()>.1
  assert (B^body_pose(part.translate([-4,0,0]),family,center)).volume()>.1
  gap=body_pose(leaf,family,center).min_gap(B,10);assert gap>.14
  original=daily_source()if family=='daily'else overflow_source()
  # Use the actual designed cut volume; subtracting a re-imported float32
  # STL from its higher-precision source would create numerical surface
  # slivers unrelated to the intended relief.
  relief=relief_volume(family);removed=original^relief;h=f['width']/2
  assert abs((rigid^relief).volume())<1e-4
  cavity=cube([4,-h+2.4,2.4],[38,h-2.4,28])-original
  wall=removed.min_gap(cavity,10);assert wall>=2.4,(family,wall)
  record(family+'_seating',{'closed_interference_mm3':abs((B^body_pose(part,family,center)).volume()),
   'closed_spring_gap_mm':gap,'minimum_gap_from_designed_relief_to_cropped_inner_cavity_mm':wall,
   'positive_stop_and_detent_engagement':True,'closed_lid_interference_mm3':0})
  dmax=P['bump_projection']-f['clearance']+.05
  def displacement(t):
   if t<=1:q=t;return dmax*q*q*(3-2*q)
   if t<=33:return dmax
   if t<35:q=(t-33)/2;return dmax*(1-q*q*(3-2*q))
   return 0
  def posed(_,t):
   moving=rigid+flex(leaf,displacement(t),offset=off)
   return body_pose(moving.translate([-t,0,0]),family,center)
  near=[]
  for t in [0,.002,.005,.01,.02]:
   v=abs((B^posed(None,t)).volume());assert v<1e-5;(near.append([t,v]))
  paths=[]
  for start,end,bound in [(.02,1,1+1.5*dmax),(1,33,1),(33,35,1+.75*dmax),(35,f['length']+3,1)]:
   paths.append(motion_certificate(part,B,posed,lambda dt,k=bound:k*dt/2,start,end))
  record(family+'_prescribed_removal',{'illustrated_max_deflection_mm':dmax,'near_closed_states_mm_and_overlap':near,'continuous_distance_checks':paths,'qualification':'Prescribed deformation with a vertex-displacement bound. Not an elastic force/contact solution; geometry follows the same path in reverse for insertion.'})
 # Conservative large-capsule check for the unchanged fixed spillway.
 r=5.06;probe=mf.Manifold.cylinder(15,r,r,64).rotate([90,0,0]).translate([0,7.5,0])
 probe=probe+mf.Manifold.sphere(r,32).translate([0,-7.5,0])+mf.Manifold.sphere(r,32).translate([0,7.5,0])
 drawer=solid(read(ROOT/'exports/overflow_drawer.stl'))
 obstacle=B+body_pose(drawer.translate([-35,0,0]),'overflow')
 radius=1.2+r+.15;cy=C['overflow']['center_y']
 def pos(a):return[10.4-radius*math.sin(math.radians(a)),cy,21.8+radius*math.cos(math.radians(a))]
 turn=motion_certificate(probe,obstacle,lambda p,a:p.translate(pos(a)),lambda da:2*radius*math.sin(math.radians(da/4)),0,90)
 bottom=probe.translate(pos(90))
 drop=motion_certificate(bottom,obstacle,lambda p,t:p.translate([0,0,-t]),lambda dt:dt/2,0,21.8-14.5)
 record('overflow_inward_capsule_path',{'probe_mm':[25.12,10.12],'turn':turn,'drop':drop,'qualification':'One prescribed crosswise orientation; ends above the bowl floor. No settling or arbitrary orientation claim.'})
 report['status']='pass';report['source_sha256']={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in['config.json','build.py','overflow_shape.py','check_geometry.py','manifest.json']}
 (ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':main()
