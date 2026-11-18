#!/usr/bin/env python3
"""Deterministic checks on actual exports. Physical behavior is never inferred."""
import json,hashlib,math,time,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh,manifold3d as mf
from scipy.spatial import cKDTree
from design import ROOT,load,centers,body_width,validate_config,axle_length
def mesh(name):return trimesh.load_mesh(ROOT/"exports"/(name+".stl"),process=True)
def solid(m):
    a=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
    if str(a.status())!="Error.NoError":raise ValueError(str(a.status()))
    return a
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def volume(a):return float(a.volume())
def cylinder_x(length,r):
    return mf.Manifold.cylinder(length,r,r,64).rotate([0,90,0])
def heights(m,x,y):
    t=m.triangles
    a,b,c=t[:,0],t[:,1],t[:,2]
    den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    good=np.abs(den)>1e-10
    a,b,c,den=a[good],b[good],c[good],den[good]
    u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
    v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den
    hit=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
    z=u*a[:,2]+v*b[:,2]+(1-u-v)*c[:,2]
    return np.unique(np.round(z[hit],6))
def main():
    c=load();s=c["scoop"];h=c["hinge"];W=body_width(c);ay=c["depth"]+h["axis_y_offset"];az=h["axis_z"]
    manifest=json.loads((ROOT/"manifest.json").read_text())
    report={"prototype":c["prototype"],"scope":"Geometric engineering checks against P1 defaults and explicitly stated assumptions; not acceptance of real pill/bag/retention behavior.","source_hashes":manifest["source_hashes"],"export_hashes":{p.name:sha(p)for p in (ROOT/"exports").glob("*.stl") if p.name!="body_cgal.stl"},"checks":{},"physical_tests":"NOT RUN"}
    def record(name,data):
        report["checks"][name]={"status":"pass",**data};print(name+": pass",flush=True)
    for p,d in manifest["source_hashes"].items():assert sha(ROOT/p)==d,("stale source",p)
    for p,d in manifest["exports"].items():assert sha(ROOT/"exports"/p)==d["sha256"],("stale STL",p)
    record("artifact_hashes",{"manifest_sha256":sha(ROOT/"manifest.json")})
    for n,d in manifest["exports"].items():
        assert d["watertight"] and d["volume_mm3"]>0
        expected=2 if n=="axles.stl" else 4 if n in ["hinge_bores.stl","hinge_lid_bores.stl"] else 1
        assert d["components"]==expected,(n,d["components"],expected)
    record("closed_oriented_part_inventory",{"exports_checked":len(manifest["exports"]),"day_scoops":c["days"]})
    Bm=mesh("body");Sm=mesh("scoop_unlabelled");Lm=mesh("lid")
    B=solid(Bm);S=solid(Sm);L=solid(Lm)
    # Every numbered scoop must equal the real common body outside the dry label region.
    label=mf.Manifold.cube([100,s["grip_length"],30]).translate([-50,0,-1])
    common=S-label
    for i in range(1,c["days"]+1):
        candidate=solid(mesh(f"day_{i:02}"))-label
        assert volume((common-candidate)+(candidate-common))<.002,i
    scene=(ROOT/"inspection.scad").read_text()
    assert 'import("exports/body.stl")' in scene and 'import("exports/lid.stl")' in scene
    assert "day_" in scene and "raw_scoop" not in scene
    record("same_exported_scoop_in_all_views",{"label_exception":"dry grip only, y < 12 mm","assembly_instances":manifest["assembly_instances"]})
    mirrored=S.scale([-1,1,1])
    sym=volume((S-mirrored)+(mirrored-S))
    # Opposite diagonals on curved tessellated quads need not have identical
    # volumes. Mutual inclusion in a 0.02 mm L-infinity dilation bounds the
    # actual mirrored surface mismatch by sqrt(3)*0.02 < 0.05 mm.
    pad=mf.Manifold.cube([.04,.04,.04]).translate([-.02,-.02,-.02])
    assert volume(S-mirrored.minkowski_sum(pad))<1e-5
    assert volume(mirrored-S.minkowski_sum(pad))<1e-5
    end=Sm.vertices[np.abs(Sm.vertices[:,1]-s["length"])<1e-5]
    ratio=np.ptp(end[:,0])/Sm.extents[0]
    assert .75<ratio<.85
    floor=min(heights(Sm,0,y)[-1]for y in np.linspace(28,39,12))
    nose=heights(Sm,0,s["length"])[-1]
    max_depth=Sm.bounds[1,2]-floor
    assert max_depth<10 and 1.2<(s["length"]-s["grip_length"])/Sm.extents[0]<1.9
    record("scoop_shape_measurements",{"mirror_symmetric_difference_mm3":sym,"mouth_width_ratio":float(ratio),"max_depth_to_rim_crest_mm":float(max_depth),"centerline_nose_rise_mm":float(nose-floor),"length_width_height_mm":Sm.extents.tolist(),"criterion_status":"P1 candidate limits; physical capacity unknown"})
    work=[]
    for x in np.linspace(12,W-12,9):
        for y in np.linspace(100,158,5):work.append(float(heights(Bm,x,y)[-1]))
    assert max(abs(z-c["deck_z"])for z in work)<.01
    assert floor>=s["floor_t"]-.01
    record("continuous_rear_floor",{"sampled_rectangle_mm":[W-24,58],"sample_count":len(work),"max_plane_error_mm":max(abs(z-c["deck_z"])for z in work),"body_connected":True})
    nominal_front=s["length"]+c["guide"]["start_gap"]
    # Query the actual float32 STL edge, which may lie a few microns beyond
    # the decimal parameter. Sampling outside it would read only the base.
    edge_vertices=Bm.vertices[np.abs(Bm.vertices[:,1]-nominal_front)<1e-4]
    assert len(edge_vertices)>0
    front=float(edge_vertices[:,1].min())
    assert abs(front-nominal_front)<1e-4
    drops=[]
    for x in centers(c):
        guide=float(heights(Bm,x,front)[-1]);drop=c["deck_z"]-guide
        assert drop>3 and c["deck_z"]-(nose+s["z"])>3
        assert abs(guide-(nose+s["z"])-c["guide"]["handoff_downstep"])<.02
        drops.append(drop)
    shoulders=[float(heights(Bm,(a+b)/2,front)[-1])for a,b in zip(centers(c)[:-1],centers(c)[1:])]
    assert min(shoulders)-max(c["deck_z"]-d for d in drops)>2
    record("lowered_entrances_and_shoulders",{"entrance_drop_mm":drops,"interday_shoulder_rise_mm":min(shoulders)-max(c["deck_z"]-d for d in drops),"horizontal_handoff_gap_mm":c["guide"]["start_gap"],"downward_handoff_step_mm":c["guide"]["handoff_downstep"]})
    # A padded convex hull bounds every point in the translation path.
    length=s["length"]+10
    start=time.time()
    # The convex hull of both endpoint meshes contains every intermediate
    # translated point, including concave solids. This intentionally fills
    # the hollow bowl: a clear result is conservative; overlap can only cause
    # a false alarm, never a false clear. Pad its convex envelope by 0.02 mm.
    endverts=Sm.vertices+np.array([0,-length,0])
    envelope=trimesh.convex.convex_hull(np.vstack([Sm.vertices,endverts]))
    sweep=solid(envelope).minkowski_sum(pad)
    placed=[S.translate([x,0,s["z"]])for x in centers(c)]
    for i,x in enumerate(centers(c)):
        moving=sweep.translate([x,0,s["z"]])
        assert volume(moving^B)<1e-5,("sweep/body",i)
        for j,neighbor in enumerate(placed):
            if j!=i:assert volume(moving^neighbor)<1e-5,("sweep/neighbor",i,j)
    record("continuous_scoop_withdrawal",{"days_checked":c["days"],"travel_mm":length,"method":"Convex hull of actual mesh endpoint vertices bounds the entire straight translation; padded 0.02 mm in all axes; intersect fixed body and every neighbor. Conservative hollow-filling may false-alarm but cannot falsely clear an actual collision.","elapsed_s":round(time.time()-start,3)})
    # Negative case: seated and fully removed clear, intermediate path blocked.
    blocker=mf.Manifold.cube([6,1,1]).translate([centers(c)[0]-3,-5,s["z"]+.5])
    assert volume(placed[0]^blocker)==0
    assert volume(placed[0].translate([0,-length,0])^blocker)==0
    assert volume(sweep.translate([centers(c)[0],0,s["z"]])^blocker)>.01
    record("negative_midpath_obstruction_detected",{"seated_and_end_clear":True,"continuous_sweep_collision_mm3":volume(sweep.translate([centers(c)[0],0,s["z"]])^blocker)})
    # Conservative continuous rotational clearance certificate. At an interval
    # midpoint, every point moves <=2 R sin(half-angle/2) to either endpoint.
    # If the measured gap exceeds that bound + 0.01 mm, the whole interval is clear.
    axis=np.array([0,ay,az]);radius=float(np.linalg.norm((Lm.vertices-axis)[:,1:],axis=1).max())
    def pose(a):return L.translate([0,-ay,-az]).rotate([-a,0,0]).translate([0,ay,az])
    obstacles=B
    for p in placed:obstacles=obstacles+p
    stack=[(0,c["lid"]["open_angle"],0)];evaluations=0;leaves=0;min_gap=1.0;start=time.time()
    while stack:
        a,b,depth=stack.pop();mid=(a+b)/2
        gap=float(pose(mid).min_gap(obstacles,1))
        evaluations+=1;min_gap=min(min_gap,gap)
        assert gap>.001,("lid collision",mid)
        motion=2*radius*math.sin(math.radians((b-a)/4))
        if gap>motion+.01:leaves+=1
        else:
            assert depth<18,("unresolved lid interval",a,b,gap)
            stack.extend([(a,mid,depth+1),(mid,b,depth+1)])
    record("continuous_lid_opening",{"range_degrees":[0,c["lid"]["open_angle"]],"method":"Adaptive minimum-distance intervals with rigid-motion Lipschitz bound.","numerical_safety_margin_mm":.01,"evaluations":evaluations,"certified_intervals":leaves,"minimum_sampled_gap_mm":min_gap,"max_rotation_radius_mm":radius,"elapsed_s":round(time.time()-start,3)})
    # The continuous sweep test must reject a deliberately raised intrusion.
    # Hinge bores: verify a circumscribed maximum shaft + minimum clearance gauge.
    gd=max(h["shaft_range"])+.2
    gauge_r=(gd/2)/math.cos(math.pi/64)
    shaft_length=axle_length(c)
    gauge=cylinder_x(shaft_length,gauge_r)
    for g in [W*.25,W*.75]:
        shaft=gauge.translate([g-shaft_length/2,ay,az])
        assert volume(shaft^B)<1e-5 and volume(shaft^L)<1e-5
    record("hinge_round_shaft_gauge",{"assumed_actual_shaft_range_mm":h["shaft_range"],"clearance_gauge_diameter_mm":gd,"length_mm":shaft_length,"free_rotation_only":True,"actual_filament_and_formed_head_retention":"UNTESTED"})
    nose_mesh=Sm.slice_plane([0,s["length"]-10,0],[0,1,0])
    dims=nose_mesh.extents[[0,2]]
    assert all(dims<np.array(c["assumptions"]["bag_gauge_opening_mm"]))
    record("assumed_bag_entry_box",{"last_10mm_nose_width_height_mm":dims.tolist(),"assumed_opening_mm":c["assumptions"]["bag_gauge_opening_mm"],"real_bag_fit":"UNVERIFIED; opening assumption only"})
    for job in json.loads((ROOT/"layouts.json").read_text()):
        m=trimesh.load_mesh(ROOT/job["file"]);b=m.bounds;brim=job["brim_mm"]
        assert np.all(b[0,:2]-brim>=-.001) and np.all(b[1,:2]+brim<=np.array([250,210])+.001)
        assert b[0,2]>-.001 and b[1,2]<=210
        assert len(m.split())==job["components"]
        boxes=job["part_bounds"]
        assert sha(ROOT/job["model_3mf"])==job["model_3mf_sha256"]
        with zipfile.ZipFile(ROOT/job["model_3mf"]) as z: tree=ET.fromstring(z.read("3D/3dmodel.model"))
        ns={"c":"http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
        assert tree.attrib["unit"]=="millimeter"
        items=tree.findall("c:build/c:item",ns)
        assert len(items)==len(boxes) and all("transform" not in item.attrib for item in items)
        objects=tree.findall("c:resources/c:object",ns)
        assert len(objects)==job["components"]
        counterparts=m.split()
        for i,obj in enumerate(objects):
            vertices=[[float(v.attrib[a])for a in ["x","y","z"]] for v in obj.findall("c:mesh/c:vertices/c:vertex",ns)]
            faces=[[int(f.attrib[a])for a in ["v1","v2","v3"]]for f in obj.findall("c:mesh/c:triangles/c:triangle",ns)]
            part=trimesh.Trimesh(vertices,faces,process=True)
            assert part.is_watertight and part.is_winding_consistent and len(part.split())==1
            assert np.allclose(part.bounds,boxes[i],atol=2e-5,rtol=0)
            counterpart=min(counterparts,key=lambda p:np.linalg.norm(p.bounds-part.bounds))
            # Verify both actual triangle-center sets, not merely bounding boxes.
            assert max(cKDTree(part.triangles_center).query(counterpart.triangles_center)[0])<2e-5
            assert max(cKDTree(counterpart.triangles_center).query(part.triangles_center)[0])<2e-5
        for i,a in enumerate(boxes):
            for b in boxes[:i]:
                dx=max(a[0][0]-b[1][0],b[0][0]-a[1][0],0)
                dy=max(a[0][1]-b[1][1],b[0][1]-a[1][1],0)
                assert math.hypot(dx,dy)>=2*brim+3-.01,("packed spacing",job["file"],i,dx,dy)
    record("print_layouts_with_brims",{"jobs":len(manifest["layouts"]),"production_jobs":3,"fit_jobs":2,"minimum_gap_between_brim_envelopes_mm":3,"printer_mm":[250,210,210],"model_3mf":"Distinct watertight objects, millimeter units, identity build transforms; actual triangle centers match the arranged STL within 0.00002 mm."})
    invalid=[]
    for n in [0,-1,1.5,8,30]:
        test=json.loads(json.dumps(c));test["days"]=n
        try:validate_config(test)
        except AssertionError:invalid.append(n)
        else:raise AssertionError(("invalid count accepted",n))
    record("invalid_module_counts_rejected",{"invalid_cases":invalid,"batch_strategy":"Repeat modules of up to seven; 30 = 7+7+7+7+2. No silent oversized single part."})
    report["acceptance_status"]={
      "C01":"pass: exact current source/export hashes checked",
      "C02":"pass: exported mesh topology and declared part counts",
      "C03":"pass: numbered bodies match outside label region; render scenes import exports",
      "C04":"blocked: current floor measured, user minimum rectangle not measured",
      "C05":"blocked: candidate recess/shoulder measurements pass; physical guidance not tested",
      "C06":"blocked: P1 shape bounds pass; see conditional packing witness in capacity.json; real assortment trial pending",
      "C07":"not_run: independent global tangent/radius certification not implemented",
      "C08":"blocked: assumed gauge passes; real bag measurement absent",
      "C09":"blocked: two large pills specified; medium/small dimensions and dynamic behavior unmeasured; conditional packing in capacity.json",
      "C10":"pass: conservative continuous forward sweep for all seven days",
      "C11":"blocked: continuous collision check passes; physical open-position support not tested",
      "C12":"pass: deck and fixed body are one connected solid, no loose platform",
      "C13":"not_run: complete global thickness/root audit not implemented; sampled floor only",
      "C14":"pass: all arranged meshes and 2mm brims fit; actual component spacing checked",
      "C15":"separate_report: see current slicer.json and its artifact hashes",
      "C16":"partial: invalid cases tested; positive 1/2/7 export matrix in parameters.json; nondefault movement/layout qualification pending",
      "C17":"not_applicable: user explicitly omitted R22 corner-return spout on 2026-10-25",
      "C18":"partial: native scenes use actual hashed exports; remaining top/transverse/bag-gauge/end-axis views pending",
      "C19":"blocked: gauge passes assumed shaft range; actual fit and end retention untested"}
    report["release_status"]="FIT PROTOTYPE ONLY; not validated for routine use"
    (ROOT/"validation").mkdir(exist_ok=True)
    (ROOT/"validation"/"geometry.json").write_text(json.dumps(report,indent=2)+"\n")
    print("Geometry report saved; physical/capacity/radius limitations are explicit.",flush=True)
if __name__=="__main__":main()
