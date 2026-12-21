#!/usr/bin/env python3
"""Native shape/mechanism study; not a production or fatigue-qualified design."""
from pathlib import Path
import importlib.util, sys, json, hashlib
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely import affinity

ROOT=Path(__file__).resolve().parent
P8=ROOT.parents[1]/'redesign-p8'
WIDE=ROOT.parent/'2026-10-29-wide-overflow-spout'
sys.path.insert(0,str(P8))
spec=importlib.util.spec_from_file_location('wide_shape',WIDE/'mockup.py')
wide=importlib.util.module_from_spec(spec);spec.loader.exec_module(wide)
CY=154.
P=dict(leaf_t=1.4,leaf_height=6.,leaf_z=3.4,slot_inner_y=17.4,
       leaf_inner_y=18.2,leaf_outer_y=19.6,root_x=11.,free_start_x=15.,
       free_end_x=32.3,bump_start_x=27.8,bump_end_x=31.8,bump_projection=.8,
       running_case_half_width=20.,pocket_outer_y=20.7,
       pocket_x0=27.,pocket_x1=32.6,nominal_deflection=.45)

def solid(m):
    s=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
    assert str(s.status())=='Error.NoError',s.status()
    return s
def extrude(poly,z,h):
    points=np.asarray(orient(poly,sign=1).exterior.coords[:-1],dtype=np.float64)
    return mf.CrossSection([points]).extrude(h).translate([0,0,z])
def mirror_poly(poly,side):
    return affinity.translate(affinity.scale(poly,xfact=1,yfact=side,origin=(0,0)),yoff=CY)
def save(s,name):
    assert str(s.status())=='Error.NoError', (name,s.status())
    a=s.to_mesh()
    m=trimesh.Trimesh(np.asarray(a.vert_properties)[:,:3],np.asarray(a.tri_verts),process=False)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0,name
    m.export(ROOT/(name+'.stl'))
    return m
def flex(s):
    a=s.to_mesh();v=np.asarray(a.vert_properties)[:,:3].astype(float)
    u=np.clip((v[:,0]-P['root_x'])/(29.8-P['root_x']),0,1)
    v[:,1]-=np.sign(v[:,1]-CY)*P['nominal_deflection']*(u*u*(3-u)/2)
    return solid(trimesh.Trimesh(v,np.asarray(a.tri_verts),process=False))

def main():
    ROOT.mkdir(exist_ok=True);(ROOT/'renders').mkdir(exist_ok=True)
    original=wide.bowl(); base=solid(original)
    cut=box(11,17.4,33.2,21.2).buffer(-.55).buffer(.55,quad_segs=12)
    root=Polygon([(9,17.1),(12.1,17.1),(15,18.2),(32.3,18.2),(32.3,19.6),(9,19.6)])
    root=root.buffer(-.28).buffer(.28,quad_segs=12)
    xs=np.linspace(P['bump_start_x'],P['bump_end_x'],81)
    ys=P['leaf_outer_y']+P['bump_projection']*np.sin(np.pi*(xs-xs[0])/(xs[-1]-xs[0]))**2
    bump=Polygon([(xs[0],19.35),*zip(xs,ys),(xs[-1],19.35)])
    leaf_poly=root.union(bump)
    leaves=[]
    for side in [-1,1]:
        base=base-extrude(mirror_poly(cut,side),3.2,6.8)
        leaves.append(extrude(mirror_poly(leaf_poly,side),P['leaf_z'],P['leaf_height']))
    springs=leaves[0]+leaves[1]
    pressed=flex(springs)
    bowl=base+springs
    save(base,'bowl_with_reliefs');save(springs,'springs_highlight');save(pressed,'springs_pressed')
    bm=save(bowl,'bowl_with_detents')
    # Keep the previous solid outer wall for context. The bowl and its
    # spring roots are one connected solid; the complete drawer is still
    # a concept assembly, not an approved final production union.
    old_drawer=solid(trimesh.load_mesh(P8/'exports/overflow_drawer.stl'))
    wall=old_drawer ^ mf.Manifold.cube([10.4,48,40]).translate([-.1,130,0])
    save(wall,'outer_wall')
    body=solid(trimesh.load_mesh(P8/'exports/body.stl'))
    # Retire the rigid pouring-tip catch for straight withdrawal.
    body=body-mf.Manifold.cube([8.0,16.2,13.2]).translate([55.4,CY-8.1,7.8])
    pocket=box(P['pocket_x0'],19.9,P['pocket_x1'],P['pocket_outer_y'])
    pocket=pocket.buffer(-.25).buffer(.25,quad_segs=12)
    for side in [-1,1]:
        body=body-extrude(mirror_poly(pocket,side),3.2,6.8)
    save(body,'case_context')
    full=bowl+wall
    closed_intersection=abs((body^full).volume())
    assert closed_intersection<1e-5,('closed interference',closed_intersection)
    pressed_intersection=abs((body^((base+pressed+wall).translate([-4,0,0]))).volume())
    assert pressed_intersection<1e-5,('pressed interference',pressed_intersection)
    # Without spring movement the detents must actually catch the case.
    unflexed_intersection=abs((body^full.translate([-4,0,0])).volume())
    assert unflexed_intersection>.05,('no detent engagement',unflexed_intersection)
    root_components=len(bm.split())
    assert root_components==1
    # Verify that lower-wall reliefs leave the original pill-contact surface
    # intact over the spring region; they remain outside the 30 mm-wide core.
    removed=solid(original)-base
    core=mf.Manifold.cube([24,30,25]).translate([10,CY-15,3.3])
    assert abs((removed^core).volume())<1e-6
    report=dict(status='Concept geometry checks passed; not a print release.',parameters_mm=P,
        bowl_connected_components=root_components,closed_interference_mm3=closed_intersection,
        four_mm_pull_with_flex_interference_mm3=pressed_intersection,
        four_mm_pull_without_flex_interference_mm3=unflexed_intersection,
        illustrated_spring_travel_mm=P['nominal_deflection'],nominal_free_gap_behind_leaf_mm=.8,
        closed_pocket_clearance_at_bump_mm=.3,usable_pour_width_mm=30.,
        scope='Two stationary states and engagement check. No continuous elastic/contact simulation, load rating, force prediction, fatigue test or slice verification.',
        previous_sources={str(p.relative_to(ROOT.parents[1])):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in [WIDE/'mockup.py',P8/'exports/body.stl',P8/'exports/overflow_drawer.stl']})
    (ROOT/'geometry-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Spring concept: connected bowl; closed and pressed poses clear; detents engage.',flush=True)

if __name__=='__main__':main()
