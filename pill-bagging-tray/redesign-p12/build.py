"""Matched P12 prototype: framed windows, one integral PETG spring per scoop."""
from pathlib import Path
import sys,importlib.util,json,hashlib
import numpy as np
import trimesh
from shapely.geometry import Polygon,box
from shapely import affinity
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'config.json').read_text());P=C['retention'];R=C['receiver']
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
p11=module('p11_geometry',ROOT/'../redesign-p11/build.py')
p11.C=C;p11.P=P
read,solid,cube,extrude=p11.read,p11.solid,p11.cube,p11.extrude

def leaf_polygon(family):
    f=C[family];h=f['width']/2;inside=h-P['relief_depth']
    root=Polygon([(P['root_start_u'],inside-.3),(P['root_end_u'],inside-.3),
      (P['free_start_u'],h-P['leaf_root_thickness']),(P['free_end_u'],h-P['leaf_tip_thickness']),
      (P['free_end_u'],h),(P['root_start_u'],h)])
    # Closing rounds the concave root transition without eroding the narrow
    # beam away. A smaller opening rounds its convex tip and outer corners.
    r=P['root_corner_radius'];t=P['tip_corner_radius']
    root=root.buffer(r,quad_segs=16).buffer(-r,quad_segs=16)
    root=root.buffer(-t,quad_segs=16).buffer(t,quad_segs=16)
    bump=Polygon([(P['bump_front_u'],h-.25),(P['bump_front_u'],h),
      (P['bump_crest_start_u'],h+f['bump_projection']),
      (P['bump_crest_end_u'],h+f['bump_projection']),
      (P['bump_rear_u'],h),(P['bump_rear_u'],h-.25)])
    bump=p11.rounded(bump,P['bump_corner_radius'])
    return affinity.translate(root.union(bump),xoff=f['retention_offset_u'])
p11.leaf_polygon=leaf_polygon

def negative_half(a):return a^cube([-1,-40,-1],[55,0,40])
def leaves(family):return negative_half(p11.leaves(family))
def relief_volume(family):return negative_half(p11.relief_volume(family))
def source(family):return p11.source(family)
def components(family):
    rigid=source(family)-relief_volume(family)
    for shoulder in p11.shoulders(family):rigid=rigid+shoulder
    return rigid,leaves(family)
def pose(a,family,center=None):
    if family=='daily':return a.rotate([0,0,90]).translate([C['daily']['center']if center is None else center,0,C['daily']['seat_z']])
    return a.translate([0,C['overflow']['center_y'],C['overflow']['seat_z']])
def unpose(a,family):
    if family=='daily':return a.translate([-C['daily']['center'],0,-C['daily']['seat_z']]).rotate([0,0,-90])
    return a.translate([0,-C['overflow']['center_y'],-C['overflow']['seat_z']])
def flex(a,d,family):return p11.flex(a,d,family)
def required_deflection(family,closed):return p11.required_deflection(family,closed)
def shoulders(family):return p11.shoulders(family)

def stop_cuts(family):
    f=C[family];one=p11.old.pocket(f['width']/2,f['clearance'],-.1,P['stop_u1'])
    return one+one.mirror([0,1,0])

def window(family,depth):
    f=C[family];off=f['retention_offset_u'];a=P['pocket_u0']+off;b=P['pocket_u1']+off
    z=R['window_shoulder_z'];mid=(a+b)/2
    # Both roof flanks rise 45 degrees; no horizontal roof over the window.
    poly=Polygon([(a,R['window_bottom_z']),(b,R['window_bottom_z']),(b,z),(mid,z+(b-a)/2),(a,z)])
    edge=f['width']/2+f['clearance']
    return extrude(poly,edge-.1,depth+.1).rotate([90,0,0])

def save(a,name):
    q=a.to_mesh();m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    assert len(m.split())==1,(name,len(m.split()))
    m.export(ROOT/'exports'/f'{name}.stl');print(name,flush=True);return m

def main():
    body=solid(read(ROOT/'../redesign-p8/exports/body.stl'))
    cy=C['overflow']['center_y']
    body=body-cube([55.4,cy-8.1,7.8],[63.4,cy+8.1,21])
    centers=[21.5+i*33.5 for i in range(7)]
    for i,center in enumerate(centers):
        depth=R['interior_window_depth']if i<6 else P['pocket_depth']
        body=body-pose(stop_cuts('daily')+window('daily',depth),'daily',center)
    body=body-pose(stop_cuts('overflow')+window('overflow',P['pocket_depth']),'overflow')
    # Broad, low crossbars tie the open overflow rails together. They stay
    # 0.4 mm below the drawer and leave a large open underside between them.
    for u in [0,R['overflow_sample_length']-R['overflow_brace_width']]:
        body=body+cube([u,cy-21,0],[u+R['overflow_brace_width'],cy+21,R['overflow_brace_height']])
    save(body,'body_REFERENCE_NOT_FOR_CURRENT_PRINT')
    d=unpose(body,'daily');h=R['daily_sample_half_width']
    d=d^cube([0,-h,-C['daily']['seat_z']],[R['daily_sample_length'],h,22.2-C['daily']['seat_z']])
    o=unpose(body,'overflow');h=R['overflow_sample_half_width']
    o=o^cube([0,-h,-C['overflow']['seat_z']],
      [R['overflow_sample_length'],h,R['overflow_sample_global_top_z']-C['overflow']['seat_z']])
    save(d,'daily_receiver_PLA');save(o,'overflow_receiver_PLA')
    states={}
    for family,name in [('daily','daily_scoop'),('overflow','overflow_drawer')]:
        rigid,leaf=components(family);save(rigid,family+'_rigid_INSPECTION');save(leaf,family+'_spring_INSPECTION')
        full=rigid+leaf;save(full,name+'_PETG')
        sample=full^cube([-.1,-30,-.1],[39,30,12])
        save(sample,family+'_slider_PETG')
        states[family]={'closed_preload_mm':required_deflection(family,True),
          'sliding_deflection_mm':required_deflection(family,False),
          'nominal_engagement_mm':C[family]['bump_projection']-C[family]['clearance']}
    files=['config.json','build.py']
    inputs=[ROOT/'../redesign-p8/exports/body.stl',ROOT/'../redesign-p8/exports/day_04.stl',
      ROOT/'../redesign-p8/exports/lid.stl',ROOT/'../redesign-p9/build.py',ROOT/'../redesign-p9/config.json',
      ROOT/'../redesign-p11/build.py',ROOT/'../redesign-p10/exports/overflow_bowl.stl',ROOT/'../redesign-p10/exports/closure.stl']
    data={'prototype':C['prototype'],'states':states,'print_now':'two PLA receiver sections only',
      'source_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in files},
      'inputs_sha256':{str(p.resolve()):hashlib.sha256(p.read_bytes()).hexdigest()for p in inputs},
      'exports_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'exports').glob('*.stl')}}
    (ROOT/'manifest.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(states,indent=2),flush=True)

if __name__=='__main__':main()
