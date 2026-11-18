#!/usr/bin/env python3
"""Measure reinforced hinge sections from actual exported triangles."""
import json
import numpy as np,trimesh,manifold3d as mf
from shapely.geometry import MultiLineString
from design import ROOT,load,body_width,hinge_span,axle_length
from check_geometry import mesh,solid,sha
from check_enclosure import AxisRays

def section_wall(m,x,ay,az):
    lines=trimesh.intersections.mesh_plane(m,[1,0,0],[x,ay,az])[:,:,1:]
    near=np.linalg.norm(lines-np.array([ay,az]),axis=2).max(axis=1)<2
    assert near.any() and (~near).any()
    bore=MultiLineString(lines[near].tolist());outer=MultiLineString(lines[~near].tolist())
    return float(bore.distance(outer))

def main():
    c=load();h=c["hinge"];W=body_width(c);ay=c["depth"]+h["axis_y_offset"];az=h["axis_z"]
    Bm=mesh("body");Lm=mesh("lid");B=solid(Bm);L=solid(Lm)
    # At this rear offset, only the actual barrels/buttresses remain. Read
    # each axial interval independently from triangles, not config values.
    y=ay+.7*h["outer_r"]
    bx=AxisRays(Bm,0,(-1,W+1)).levels(y,az)
    lx=AxisRays(Lm,0,(-1,W+1)).levels(y,az)
    assert len(bx)==8 and len(lx)==4
    bw=np.diff(bx.reshape((-1,2)),axis=1).ravel();lw=np.diff(lx.reshape((-1,2)),axis=1).ravel()
    assert np.allclose(bw,h["body_knuckle_l"],atol=1e-4)
    assert np.allclose(lw,h["lid_knuckle_l"],atol=1e-4)
    walls=[]
    for g in [W/4,3*W/4]:
        for x in [g-h["lid_knuckle_l"]/2-h["gap"]-h["body_knuckle_l"]/2,g+h["lid_knuckle_l"]/2+h["gap"]+h["body_knuckle_l"]/2]:
            walls.append({"part":"body","section_x_mm":x,"minimum_bore_to_outer_boundary_mm":section_wall(Bm,x,ay,az)})
        walls.append({"part":"lid","section_x_mm":g,"minimum_bore_to_outer_boundary_mm":section_wall(Lm,g,ay,az)})
        # A small box below the old flat connector and outside the barrel
        # verifies the added tangent root blend exists in the exported part.
        probe=mf.Manifold.cube([.4,.1,.1]).translate([g-.2,ay-4.85,az-.35])
        assert (probe^L).volume()>.0039
    assert min(p["minimum_bore_to_outer_boundary_mm"]for p in walls)>2.9
    before=ROOT/"reference/p2-short-hinge";old=json.loads((before/"config.json").read_text());oh=old["hinge"]
    g=W/4
    oldwalls={"body":section_wall(trimesh.load_mesh(before/"hinge_body.stl"),g-oh["lid_knuckle_l"]/2-oh["gap"]-oh["body_knuckle_l"]/2,10,5),"lid":section_wall(trimesh.load_mesh(before/"hinge_lid.stl"),g,10,5)}
    oldspan=2*oh["body_knuckle_l"]+oh["lid_knuckle_l"]+2*oh["gap"]
    report={"prototype":c["prototype"],"status":"pass","actual_body_barrel_lengths_mm":bw.tolist(),"actual_lid_barrel_lengths_mm":lw.tolist(),"section_measurements":walls,"previous_section_minima_mm":oldwalls,"group_span_mm":{"before":oldspan,"after":hinge_span(c)},"filament_finished_between_heads_mm":axle_length(c),"tangent_root_blend_export_probes":"pass for both lid roots","scope":"Axial lengths and local mid-knuckle transverse sections, not a whole-model thickness audit or load/durability test. Actual filament fit, end retention and strength remain untested.","source_sha256":{p:sha(ROOT/p)for p in ["config.json","exports/body.stl","exports/lid.stl","reference/p2-short-hinge/config.json","reference/p2-short-hinge/hinge_body.stl","reference/p2-short-hinge/hinge_lid.stl"]}}
    (ROOT/"validation/hinge.json").write_text(json.dumps(report,indent=2)+"\n")
    print(f"Hinge: actual fixed/moving lengths {bw.tolist()} / {lw.tolist()}; minimum section wall {min(p['minimum_bore_to_outer_boundary_mm']for p in walls):.3f} mm; root blend probes pass.")
if __name__=="__main__":main()
