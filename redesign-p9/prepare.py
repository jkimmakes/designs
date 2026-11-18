"""A single four-part fit plate; save exact placements as STL and 3MF."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import trimesh
from build import ROOT,C
sys.path.insert(0,str(ROOT/'../redesign-p8'))
import layout_tools as layout
layout.ROOT=ROOT

def place(name,xy,rotation=None):
 m=trimesh.load_mesh(ROOT/'exports'/f'{name}.stl',process=True)
 if rotation is not None:m.apply_transform(trimesh.transformations.rotation_matrix(rotation[0],rotation[1]))
 m.apply_translation(-m.bounds[0]);m.apply_translation([*xy,0]);return m

def main():
 out=ROOT/'fit-prints';out.mkdir(exist_ok=True)
 records=[('daily_receiver',[8,8],None),('daily_scoop',[55,8],(np.pi/2,[0,0,1])),
          ('overflow_drawer',[96,8],None),('overflow_receiver',[170,62],None)]
 parts=[place(*r)for r in records]
 for m in parts:
  assert np.all(m.bounds[0]>=-1e-6)and np.all(m.bounds[1]<=[250,210,210])
 for i,a in enumerate(parts):
  for b in parts[i+1:]:
   sep=np.maximum(b.bounds[0,:2]-a.bounds[1,:2],a.bounds[0,:2]-b.bounds[1,:2])
   assert sep.max()>=3,(a.bounds,b.bounds)
 # A single targeted bed-grown support region, on the overflow receiver.
 enforcer=trimesh.creation.box([38,39.2,21])
 enforcer.apply_translation([170+19,62+26,10.6])
 # The scoops face perpendicular directions on the plate. Bridge each
 # narrow spring relief across its width rather than along its length.
 job=layout.save_job(out/'01_P9_daily_overflow_PLA_FIT_NO_BRIM.stl',parts,{4:[enforcer]},
                     {3:{'bridge_angle':90}})
 job['parts']=[dict(name=r[0],bounds_mm=m.bounds.tolist(),orientation='flat base down',supports=r[0]=='overflow_receiver')for r,m in zip(records,parts)]
 job['scope']='Four PLA dimensional/handling samples. Reprint moving parts in PETG for final retention assessment.'
 (ROOT/'layouts.json').write_text(json.dumps(job,indent=2)+'\n')
 scene='''// Actual exported meshes. No illustrative replacement geometry.
scene=is_undef(scene)?"plate":scene;
module daily(t=0){color([.24,.24,.26])translate([122,-t,6.3])rotate([0,0,90])import("exports/daily_scoop.stl");}
module overflow(t=0){color([.24,.24,.26])translate([-t,154,3.4])import("exports/overflow_drawer.stl");}
if(scene=="plate")color([.23,.23,.25])import("fit-prints/01_P9_daily_overflow_PLA_FIT_NO_BRIM.stl");
if(scene=="daily"){color([.49,.51,.54])import("exports/daily_receiver.stl");daily(15);}
if(scene=="overflow"){color([.49,.51,.54])import("exports/overflow_receiver.stl");overflow(35);}
if(scene=="closed_daily"){color([.49,.51,.54])import("exports/daily_receiver.stl");daily();}
if(scene=="closed_overflow"){color([.49,.51,.54])import("exports/overflow_receiver.stl");overflow();}
if(scene=="overflow_removed")color([.23,.23,.25])import("exports/overflow_drawer.stl");
'''
 (ROOT/'inspection.scad').write_text(scene)
 print('Four objects arranged on one no-brim PLA bed.',flush=True)
if __name__=='__main__':main()
