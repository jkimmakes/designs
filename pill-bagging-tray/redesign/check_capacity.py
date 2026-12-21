#!/usr/bin/env python3
"""Static packing witness, not a simulation of random loading or spill behavior."""
import json, math
import numpy as np
from design import ROOT, load, centers
from check_geometry import mesh, solid, sha
import manifold3d as mf

def capsule(length, diameter, angle):
    r=diameter/2; stem=length-diameter
    a=mf.Manifold.cylinder(stem,r,r,40)
    a=a+mf.Manifold.sphere(r,40)+mf.Manifold.sphere(r,40).translate([0,0,stem])
    return a.translate([0,0,-stem/2]).rotate([90,0,angle])

def main():
    c=load(); S=solid(mesh("scoop_unlabelled")); obstacles=S
    # Positions are fixed, repeatable candidates inside the open scoop.
    # Two measured-size capsules rest low; the smaller proxies can stack.
    placements=[("large",-5.5,34,0),("large",5.5,34,0),
                ("medium",-8.2,57,0),("medium",0,57,0),("medium",8.2,57,0),
                ("small",0,29,0),("small",0,39,0)]
    probes=[]; record=[]
    for kind,x,y,a in placements:
        length,diameter=c["assumptions"]["packing_probe_mm"][kind]
        p=capsule(length,diameter,a).translate([x,y,0])
        # Drop only from above, with a conservative fine-step search so an
        # enclosed floating gap cannot be mistaken for a supported position.
        z=30.0
        while z>0 and (p.translate([0,0,z-.1])^obstacles).volume()<1e-6:z-=.1
        z+=.05
        q=p.translate([0,0,z]); assert (q^obstacles).volume()<1e-5
        obstacles=obstacles+q; probes.append(q)
        record.append({"kind":kind,"length_diameter_mm":[length,diameter],"center_mm":[x,y,round(z,4)],"rotation_z_deg":a,"bounds_mm":q.bounding_box()})
    # Compare against actual full body and closed cover in seated coordinates.
    x=centers(c)[2]; dz=c["scoop"]["z"]
    B=solid(mesh("body")); L=solid(mesh("lid"))
    for p in probes:
        q=p.translate([x,0,dz]); assert (q^B).volume()<1e-5 and (q^L).volume()<1e-5
    roof=c["lid"]["z"]+c["lid"]["rim_t"]-c["lid"]["panel_t"]
    top=max(p.bounding_box()[5] for p in probes)+dz
    assert top<roof
    payload={"status":"conditional_static_witness", "assortment_count":len(probes),
        "measured_by_user":{"large_count":2,"largest_length_diameter_mm":[25,10]},
        "assumed_proxies":{"medium_count":3,"medium_mm":[18,8],"small_count":2,"small_mm":[10,5]},
        "placements":record,"closed_lid_vertical_clearance_mm":roof-top,
        "limitations":"Medium/small dimensions and thickness are unmeasured. Capsule proxies are manually arranged, partly stacked. This proves only an interference-free static arrangement; it does not prove spontaneous settling, stability, retention, real capacity or dispensing.",
        "source_sha256":{"config.json":sha(ROOT/"config.json"),"exports/scoop_unlabelled.stl":sha(ROOT/"exports/scoop_unlabelled.stl"),"exports/body.stl":sha(ROOT/"exports/body.stl"),"exports/lid.stl":sha(ROOT/"exports/lid.stl")}}
    (ROOT/"validation"/"capacity.json").write_text(json.dumps(payload,indent=2)+"\n")
    palette={"large":[.7,.5,.25],"medium":[.8,.75,.55],"small":[.85,.85,.85]}
    lines=['// Actual exported scoop and deterministic capsule proxies.','color([.22,.22,.23])import("exports/day_03.stl");']
    for i,(p,r) in enumerate(zip(probes,record)):
        path=ROOT/"raw"/f"capacity_{i}.stl";m=p.to_mesh()
        import trimesh
        trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts),process=False).export(path)
        lines.append(f'color({palette[r["kind"]]})import("raw/capacity_{i}.stl");')
    (ROOT/"capacity.scad").write_text("\n".join(lines)+"\n")
    print(f"Seven capsule proxies fit without body/lid overlap; lid clearance {roof-top:.2f} mm. Physical behavior untested.")
if __name__=="__main__":main()
