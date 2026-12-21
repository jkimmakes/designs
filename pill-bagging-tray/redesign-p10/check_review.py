"""Deterministic contour checks. Does not validate a new retention mechanism."""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
import trimesh
from shapely.geometry import box,LineString
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'../redesign-p9'))
import build as b
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from axis_rays import AxisRays

def main():
    C=json.loads((ROOT/'config.json').read_text());checks={}
    for p in (ROOT/'exports').glob('*.stl'):
        m=b.read(p);assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1
    checks['connected_positive_closed_solids']=4
    part=b.solid(b.read(ROOT/'exports/overflow_review_P9_spring_reference.stl'))
    Bm=b.read(ROOT/'../redesign-p9/exports/body.stl');B=b.solid(Bm)
    L=b.solid(b.read(ROOT/'../redesign-p8/exports/lid.stl'))
    closed=b.body_pose(part,'overflow');overlap=(B^closed).volume();lid=(L^closed).volume()
    assert abs(overlap)<1e-5 and abs(lid)<1e-5
    checks['closed_interference_mm3']={'body':overlap,'lid':lid}
    # Check actual STL cross-sections, with the case just outside the seam.
    wall=b.read(ROOT/'exports/closure.stl');wall.apply_translation([0,154,3.4])
    old=b.read(ROOT/'../redesign-p9/exports/overflow_drawer.stl');old.apply_translation([0,154,3.4])
    rays=[AxisRays(m,0,(-1,15))for m in [wall,old,Bm]]
    zs=np.r_[np.linspace(24,31.8,40),np.linspace(32.2,34.9,15)]
    errors=[];old_errors=[];outside=[]
    for y_new,y_old,y_case in [(134.2501,134.3501,133.9),(173.7499,173.6499,174.1)]:
        for z in zs:
            a,o,c=[r.levels(y,z)for r,y in zip(rays,[y_new,y_old,y_case])]
            assert len(a)==len(o)==len(c)==2,(z,a,o,c)
            outside.append(abs(a[0]-c[0]));errors.append(abs(a[1]-c[1]));old_errors.append(abs(o[1]-c[1]))
    assert max(errors)<.035 and max(outside)<1e-4
    assert max(old_errors)>3,'The old mismatched flare must fail this check'
    checks['seam_profile']={'samples':len(errors),'new_inner_max_residual_mm':max(errors),
      'old_inner_max_residual_mm':max(old_errors),'outer_max_residual_mm':max(outside),
      'side_running_seam_mm':C['closure']['side_clearance'],'scope':'Face and inner contour at both seams; not an airtight joint.'}
    # Probe the lowered diagonal sector on the actual old and new lofts.
    old_bowl=b.read(ROOT/'../redesign-p9/exports/overflow_rigid.stl')
    new_bowl=b.read(ROOT/'exports/overflow_bowl.stl')
    zrays=[AxisRays(m,2,(-1,40))for m in [old_bowl,new_bowl]]
    inner=box(0,-19.6,62,19.6).buffer(-8).buffer(8,quad_segs=32).buffer(-2.4,quad_segs=24)
    origin=np.array([24.,0.]);raises=[];points=[]
    for theta in np.linspace(.1,1.1,70):
        direction=np.array([math.cos(theta),math.sin(theta)])
        xy=np.array(LineString([origin,origin+120*direction]).intersection(inner).coords[-1])
        if (xy[0]+xy[1])/math.sqrt(2)<39.1:continue
        xy=origin+(xy-origin)*.9999
        oldz,newz=[r.levels(*xy)[-1]for r in zrays]
        raises.append(float(newz-oldz));points.append(xy.tolist())
    assert len(raises)>10 and min(raises)>3.95 and max(raises)<4.01
    checks['pour_corner_rise_mm']={'samples':len(raises),'minimum':min(raises),'maximum':max(raises),
      'nominal_new_rim_above_floor':6.2,'nominal_old_rim_above_floor':2.2}
    # Sample only: a continuous elastic/contact path is not claimed here.
    rigid=b.solid(b.read(ROOT/'exports/overflow_rigid_review.stl'))
    leaves=b.leaf_solids(b.C['overflow']['width'],offset=-4);leaves=leaves[0]+leaves[1]
    compressed=rigid+b.flex(leaves,.2,offset=-4);states=[]
    for t in [1,3,6,10,15,20,25,30,35,40,50,65]:
        pose=b.body_pose(compressed.translate([-t,0,0]),'overflow')
        v=abs((B^pose).volume());assert v<1e-5,(t,v);states.append([t,v])
    checks['sampled_removal']={'translation_mm_and_interference_mm3':states,
      'scope':'Twelve static poses using old P9 reference springs compressed 0.2 mm. No continuous path or new retention-force claim.'}
    report={'status':'pass','scope':'Overflow contour review only. Retention redesign and slicing not released.',
      'physical_testing':'NOT RUN','checks':checks,
      'sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for p in [ROOT/'config.json',ROOT/'build_review.py',ROOT/'overflow_shape.py',ROOT/'check_review.py',*(ROOT/'exports').glob('*.stl')]}}
    (ROOT/'validation/contour-review.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(checks,indent=2),flush=True)

if __name__=='__main__':main()
