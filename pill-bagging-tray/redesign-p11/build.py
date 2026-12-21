"""Integral PETG scoops with larger, preloaded detents in unchanged P9 cases."""
from pathlib import Path
import importlib.util,json,hashlib
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon,box
from shapely import affinity
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'config.json').read_text());P=C['retention']
P9=ROOT/C['baseline'];P10=ROOT/C['overflow_contour']
spec=importlib.util.spec_from_file_location('p9_geometry',P9/'build.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
read,solid,cube,extrude=old.read,old.solid,old.cube,old.extrude

def pose(a,family):
    f=C[family]
    if family=='daily':return a.rotate([0,0,90]).translate([f['center'],0,f['seat_z']])
    return a.translate([0,f['center_y'],f['seat_z']])

def rounded(poly,r):return poly.buffer(-r,quad_segs=12).buffer(r,quad_segs=12)

def relief_volume(family):
    f=C[family];h=f['width']/2;off=f['retention_offset_u']
    a=rounded(box(P['root_end_u']+off,h-P['relief_depth'],P['relief_end_u']+off,h+2),P['relief_corner_radius'])
    plan=extrude(a,-.1,P['relief_top']+2.2)
    # (v,z,u) -> (u,v,z). The negative groove roof rises at 45 degrees
    # across the entire wall thickness, rather than creating a long bridge.
    inner=h-P['relief_depth'];outer=h+2.1
    profile=Polygon([(inner-.1,-.2),(outer,-.2),
      (outer,P['relief_top']+outer-h),(inner-.1,P['relief_top']+inner-.1-h)])
    roof=extrude(profile,0,50).rotate([90,0,90]).translate([-1,0,0])
    one=plan^roof
    return one+one.mirror([0,1,0])

def leaf_polygon(family):
    f=C[family];h=f['width']/2;inside=h-P['relief_depth'];off=f['retention_offset_u']
    root=Polygon([(P['root_start_u'],inside-.3),(P['root_end_u'],inside-.3),
      (P['free_start_u'],h-P['leaf_root_thickness']),
      (P['free_end_u'],h-P['leaf_tip_thickness']),
      (P['free_end_u'],h),(P['root_start_u'],h)])
    root=rounded(root,P['root_corner_radius'])
    bump=Polygon([(P['bump_front_u'],h-.25),(P['bump_front_u'],h),
      (P['bump_crest_start_u'],h+P['bump_projection']),
      (P['bump_crest_end_u'],h+P['bump_projection']),
      (P['bump_rear_u'],h),(P['bump_rear_u'],h-.25)])
    bump=rounded(bump,P['bump_corner_radius'])
    return affinity.translate(root.union(bump),xoff=off)

def leaves(family):
    p=leaf_polygon(family)
    h=C[family]['width']/2;inside=h-P['relief_depth']-.4
    # Bevel the upper inner edge beneath the printable groove roof. The
    # outer face and bump remain six mm tall; the root keeps its wide base.
    profile=Polygon([(inside,-.1),(h+2,-.1),(h+2,P['leaf_height']),
      (h,P['leaf_height']),(inside,P['leaf_height']+inside-h)])
    ceiling=extrude(profile,0,50).rotate([90,0,90]).translate([-1,0,0])
    one=extrude(p,0,P['leaf_height'])^ceiling
    return one+one.mirror([0,1,0])

def deflection_scale(u,family):
    off=C[family]['retention_offset_u'];x=np.maximum(0,np.asarray(u)-off-P['free_start_u'])
    length=P['load_station_u']-P['free_start_u'];t=x/length
    return np.where(t<=1,t*t*(3-t)/2,1+1.5*(t-1))

def flex(a,d,family):
    q=a.to_mesh();v=np.asarray(q.vert_properties)[:,:3].astype(float)
    v[:,1]-=np.sign(v[:,1])*d*deflection_scale(v[:,0],family)
    return solid(trimesh.Trimesh(v,np.asarray(q.tri_verts),process=False))

def required_deflection(family,closed):
    # Bound every polygon vertex by the straight receiver wall. In the
    # seated pose the whole bump is within the unchanged pocket footprint.
    points=np.asarray(leaf_polygon(family).exterior.coords)
    h=C[family]['width']/2;s=deflection_scale(points[:,0],family)
    limit=h+C[family]['clearance']+(P['pocket_depth']if closed else 0)
    gap=P['closed_gap_target']if closed else P['sliding_gap_target']
    need=points[:,1]-limit+gap
    assert not np.any((s<1e-8)&(need>1e-7))
    return max(0,float(np.max(need[s>1e-8]/s[s>1e-8])))

def source(family):
    if family=='daily':return old.daily_source()
    return solid(read(P10/'exports/overflow_bowl.stl'))+solid(read(P10/'exports/closure.stl'))

def components(family):
    base=source(family)-relief_volume(family)
    for a in shoulders(family):base=base+a
    return base,leaves(family)

def shoulders(family):
    h=C[family]['width']/2
    shoulder=rounded(box(P['stop_u0'],h-P['stop_root_depth'],P['stop_u1'],h+P['stop_projection']),P['stop_corner_radius'])
    return [extrude(affinity.scale(shoulder,yfact=side,origin=(0,0)),0,P['stop_height'])for side in [-1,1]]

def save(a,name,components=1):
    q=a.to_mesh();m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    assert len(m.split())==components,(name,len(m.split()))
    m.export(ROOT/'exports'/f'{name}.stl');print(name,flush=True);return m

def main():
    (ROOT/'exports').mkdir(exist_ok=True);(ROOT/'validation').mkdir(exist_ok=True)
    states={}
    for family,name in [('daily','daily_scoop'),('overflow','overflow_drawer')]:
        rigid,leaf=components(family);save(rigid,family+'_rigid');save(leaf,family+'_spring_inspection',2)
        save(rigid+leaf,name+'_PETG')
        d0=required_deflection(family,True);d1=required_deflection(family,False)
        save(rigid+flex(leaf,d0,family),family+'_closed_pose_INSPECTION')
        states[family]={'closed_preload_displacement_mm':d0,'sliding_displacement_mm':d1,
          'free_bump_projection_mm':P['bump_projection'],'nominal_free_engagement_mm':P['bump_projection']-C[family]['clearance']}
    inputs=[P9/'build.py',P9/'config.json',P9/'exports/body.stl',P9/'exports/daily_receiver.stl',P9/'exports/overflow_receiver.stl',
      ROOT/'../redesign-p8/exports/day_04.stl',ROOT/'../redesign-p8/exports/lid.stl',P10/'exports/overflow_bowl.stl',P10/'exports/closure.stl']
    m={'prototype':C['prototype'],'material':'PETG','states':states,'receiver_changes':False,
      'source_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in ['config.json','build.py']},
      'inputs_sha256':{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest()for p in inputs},
      'exports_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'exports').glob('*.stl')}}
    (ROOT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
    print(json.dumps(states,indent=2),flush=True)

if __name__=='__main__':main()
