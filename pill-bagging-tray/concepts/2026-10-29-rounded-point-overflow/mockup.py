#!/usr/bin/env python3
"""Shape study only. P8 remains the current checked design."""
from pathlib import Path
import sys, json, math, subprocess, hashlib
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
P8 = ROOT.parents[1] / 'redesign-p8'
sys.path.insert(0, str(P8))
from surfaces import closed_loft, smooth
from design import command

PARAMS = dict(length=62., width=39.2, wall=2.4, floor=2.4,
              nominal_depth=13., taper_start=27., tip_outer_width=6.,
              tip_plan_radius=3., tip_side_depth=0.)

def bowl():
    p = PARAMS
    L, half, wt = p['length'], p['width']/2, p['wall']
    rows=[]
    for x in np.unique(np.r_[np.linspace(0,L,249),
                            6.1+6*(1-np.cos(np.linspace(0,math.pi/2,65))) ]):
        # Tangential plan taper, followed by a rounded open pouring edge.
        r=p['tip_plan_radius']
        target=p['tip_outer_width']/2+r
        ho=half+(target-half)*float(smooth((x-p['taper_start'])/(L-r-p['taper_start'])))
        if x<5: ho-=5-math.sqrt(max(0,25-(x-5)**2))
        if x>L-r: ho-=r-math.sqrt(max(0,r*r-(x-L+r)**2))
        # Near the rounded point the sides fade into an open pouring lip.
        # Pills pour over it; there is no narrow enclosed neck to pass through.
        local_wt=min(wt,ho*.45)
        hi=ho-local_wt
        u=x-6.1
        if u<=0: floor=p['floor']+6
        elif u<6: floor=p['floor']+6-math.sqrt(max(0,36-(u-6)**2))
        else: floor=p['floor']+.35*float(smooth((x-45)/17))
        # A broad flat center blends continuously into the curved sidewalls.
        dep=(6.4+(p['nominal_depth']-6.4)*float(smooth((x-6.1)/22.9)))
        dep+=(p['tip_side_depth']-dep)*float(smooth((x-37)/19))
        rim=max(p['floor']+dep,floor)
        dep=max(0,rim-floor)
        phi=math.atan2(4*dep,hi)
        rr=local_wt/(1+math.sin(phi))
        cx=hi+rr*math.sin(phi); cz=rim-rr*math.cos(phi)
        arc=[[cx+rr*math.cos(a),x,cz+rr*math.sin(a)]
             for a in np.linspace(phi+math.pi/2,0,25)]
        pts=[[-q[0],q[1],q[2]] for q in arc[::-1]]
        pts += [[hi*v,x,floor+dep*v**4] for v in np.linspace(-1,1,97)[1:]]
        pts += arc[1:]
        pts += [[ho,x,.8],[ho-.8,x,0],[-ho+.8,x,0],[-ho,x,.8]]
        rows.append(pts)
    m=closed_loft(rows)
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,[0,0,1]))
    m.apply_translation([0,154,3.4])
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    return m

def main():
    (ROOT/'renders').mkdir(exist_ok=True)
    m=bowl(); m.export(ROOT/'concept_bowl.stl')
    (ROOT/'concept.scad').write_text('''// Shape mockup, not a print release.
$fn=72;
scene=is_undef(scene)?"removed":scene;
module concept(){color([.23,.23,.25])union(){
 import("concept_bowl.stl");
 render(convexity=8)intersection(){import("../../redesign-p8/exports/overflow_drawer.stl");
 translate([-.1,130,0])cube([10.4,48,40]);}
}}
module assembly(){
 color([.13,.13,.15])import("../../redesign-p8/exports/body.stl");
 for(i=[1:7])color([.24,.24,.27])translate([4.75+(i-.5)*33.5,0,6.3])
 import(str("../../redesign-p8/exports/day_0",i,".stl"));
 translate([-20,0,0])concept();
}
if(scene=="removed"||scene=="top"||scene=="side")concept();
if(scene=="assembly")assembly();
if(scene=="local")intersection(){assembly();translate([-23,123,-1])cube([101,61,46]);}
''')
    # Keep the study as an assembly of the new closed bowl and existing wall.
    # A final union, retention redesign and printable export belong to the
    # implementation step after the user has reviewed this shape.
    for name in ['concept_drawer.stl','export.log']:
        (ROOT/name).unlink(missing_ok=True)
    (ROOT/'shape-check.json').write_text(json.dumps(dict(
        status='Shape study only; retention, fit, capsule flow and slicing not validated.',
        parameters_mm=PARAMS, bowl_watertight=bool(m.is_watertight),
        bowl_connected_components=len(m.split()), bowl_bounds_mm=m.bounds.tolist(),
        source_p8_drawer_sha256=hashlib.sha256((P8/'exports/overflow_drawer.stl').read_bytes()).hexdigest(),
        ),indent=2)+'\n')
    print('Closed shape mockup generated.',flush=True)

if __name__=='__main__': main()
