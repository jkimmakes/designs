#!/usr/bin/env python3
"""Arrange actual exports, and make inspection scenes that import those files."""
import json,hashlib,subprocess,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
from design import ROOT,load,centers,body_width,coupon_width,axle_length
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(n):return trimesh.load_mesh(ROOT/"exports"/(n+".stl"),process=True)
def normalized(m,flip=False):
    m=m.copy()
    if flip:m.apply_transform(trimesh.transformations.rotation_matrix(np.pi,[1,0,0]))
    shift=-m.bounds[0];m.apply_translation(shift)
    return m
def place(m,x,y,flip=False):
    m=normalized(m,flip);m.apply_translation([x,y,0]);return m
def save_job(path,parts):
    path.parent.mkdir(exist_ok=True);trimesh.util.concatenate(parts).export(path)
    # Model-only core 3MF keeps disconnected parts as distinct objects at the
    # exact arranged coordinates, without embedding printer/material profiles.
    ns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"
    ET.register_namespace("",ns)
    tag=lambda name:f"{{{ns}}}{name}"
    model=ET.Element(tag("model"),unit="millimeter",attrib={"{http://www.w3.org/XML/1998/namespace}lang":"en-US"})
    resources=ET.SubElement(model,tag("resources"));build=ET.SubElement(model,tag("build"))
    for i,m in enumerate(parts,1):
        obj=ET.SubElement(resources,tag("object"),id=str(i),type="model",name=f"part_{i:02}")
        mesh=ET.SubElement(obj,tag("mesh"));vs=ET.SubElement(mesh,tag("vertices"));fs=ET.SubElement(mesh,tag("triangles"))
        for x,y,z in m.vertices:ET.SubElement(vs,tag("vertex"),x=f"{x:.8f}",y=f"{y:.8f}",z=f"{z:.8f}")
        for a,b,d in m.faces:ET.SubElement(fs,tag("triangle"),v1=str(a),v2=str(b),v3=str(d))
        ET.SubElement(build,tag("item"),objectid=str(i))
    mfpath=path.with_suffix(".3mf")
    with zipfile.ZipFile(mfpath,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml",'<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels",'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model",ET.tostring(model,encoding="utf-8",xml_declaration=True))
    return {"file":str(path.relative_to(ROOT)),"model_3mf":str(mfpath.relative_to(ROOT)),"model_3mf_sha256":sha(mfpath),"components":len(parts),"part_bounds":[p.bounds.tolist() for p in parts],"sha256":sha(path),"brim_mm":2}
def main():
    c=load();(ROOT/"renders").mkdir(exist_ok=True)
    assert c["days"]==7,"Arranged fit/production jobs and inspection scenes are currently qualified for seven days only; design.py exports other counts."
    groups=[body_width(c)/2] if c["days"]<3 else [body_width(c)/4,3*body_width(c)/4];ay=c["depth"]+c["hinge"]["axis_y_offset"];az=c["hinge"]["axis_z"]
    small=[place(read("trial_body"),2,2)]
    trial_ids=list(range(1,c["days"]+1)) if c["days"]<4 else [2,3,4]
    for j,i in enumerate(trial_ids):small.append(place(read(f"day_{i:02}"),115+j*40,2))
    sample_pitch=coupon_width(c)+7
    small+= [place(m,2+j*sample_pitch,118) for j,m in enumerate(sorted(read("hinge_bores").split(),key=lambda m:m.centroid[0]))]
    clear=[place(m,2+j*sample_pitch,2,True) for j,m in enumerate(sorted(read("hinge_lid_bores").split(),key=lambda m:m.centroid[0]))]
    jobs=[save_job(ROOT/"fit-prints"/"01_dock_scoops_hinges_BLACK_PLA.stl",small),
          save_job(ROOT/"fit-prints"/"02_hinge_samples_CLEAR_PLA.stl",clear)]
    jobs+=[save_job(ROOT/"production-preview"/"01_body_BLACK_PLA.stl",[place(read("body"),2,2)]),
           save_job(ROOT/"production-preview"/"02_seven_scoops_BLACK_PLA.stl",[place(read(f"day_{i+1:02}"),2+(i%4)*40,2+(i//4)*80)for i in range(c["days"])]),
           save_job(ROOT/"production-preview"/"03_lid_CLEAR_PLA.stl",[place(read("lid"),2,2,True)])]
    (ROOT/"layouts.json").write_text(json.dumps(jobs,indent=2)+"\n")
    # Scenes import the exact closed exported body and numbered scoops.
    source=f'''scene=is_undef(scene)?"assembly":scene;
$fn=48;
W={body_width(c)}; D={c["depth"]}; ay={ay}; az={az}; sz={c["scoop"]["z"]};
function cx(i)={c["side_margin"]}+(i+.5)*{c["day_pitch"]};
module body(){{color([.13,.13,.14])import("exports/body.stl");}}
module scoop(i){{color([.29,.29,.3])import(str("exports/day_",i<10?"0":"",i,".stl"));}}
module lid(a=110,alpha=.25){{color([.7,.82,.86,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}}
module assembly(a=110,withdraw=true,alpha=.25){{body();for(i=[1:{c["days"]}])translate([cx(i-1),withdraw?(i==3?-26:i==6?-82:0):0,sz])scoop(i);lid(a,alpha);color([.5,.5,.5])import("exports/axles.stl");}}
if(scene=="assembly")assembly();
if(scene=="closed")assembly(0,false);
if(scene=="closed_front")assembly(0,false);
if(scene=="closed_rear")assembly(0,false);
if(scene=="scoop")scoop(3);
if(scene=="trial"){{color([.13,.13,.14])import("exports/trial_body.stl");for(i=[2:4])translate([cx(i-1),i==3?-24:0,sz])scoop(i);}}
if(scene=="section"){{color([.22,.22,.25])intersection(){{import("exports/body.stl");translate([cx(2)-.4,-1,-1])cube([.8,D+10,50]);}}color([.5,.5,.5])translate([cx(2),0,sz])intersection(){{import("exports/day_03.stl");translate([-.4,-1,-1])cube([.8,70,20]);}}}}
// Evaluate each clipped part separately before assigning display color.
// OpenCSG preview of a transparent assembly-wide intersection hides faces.
module hinge_crop(){{translate([{groups[0]}-{coupon_width(c)/2},D-16,18])cube([{coupon_width(c)},32,25]);}}
module hinge_detail(a){{
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");hinge_crop();}}
 color([.55,.75,.83])render()intersection(){{
  translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");hinge_crop();
 }}
 color([.55,.55,.57])render()intersection(){{import("exports/axles.stl");hinge_crop();}}
}}
if(scene=="hinge")hinge_detail(0);
if(scene=="hinge_open")hinge_detail(35);
module enclosure_slice(x){{
 color([.18,.18,.2])intersection(){{import("exports/body.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}}
 color([.48,.48,.5])intersection(){{translate([cx(2),0,sz])import("exports/day_03.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}}
 color([.4,.7,.85])intersection(){{import("exports/lid.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}}
}}
if(scene=="enclosure_section")enclosure_slice(cx(2));
if(scene=="rear_section")intersection(){{enclosure_slice({groups[0]}-{c["hinge"]["lid_knuckle_l"]/2+c["hinge"]["gap"]+c["hinge"]["body_knuckle_l"]/2});translate([-1,D-18,15])cube([W+2,35,25]);}}
if(scene=="black_samples")color([.26,.26,.28])import("fit-prints/01_dock_scoops_hinges_BLACK_PLA.stl");
if(scene=="clear_samples")color([.5,.7,.75])import("fit-prints/02_hinge_samples_CLEAR_PLA.stl");
'''
    (ROOT/"inspection.scad").write_text(source)
    input_paths=[ROOT/"config.json",ROOT/"design.py",ROOT/"prepare.py",ROOT/"organizer.scad",ROOT/"inspection.scad",ROOT/"requirements.txt",ROOT/"raw/scoop.stl",ROOT/"raw/guides.stl"]
    manifest={"prototype":c["prototype"],"status":"FIT PROTOTYPE; physical tests not performed","source_hashes":{str(p.relative_to(ROOT)):sha(p)for p in input_paths},"exports":{},"layouts":jobs,"assembly_instances":[{"id":i+1,"file":f"exports/day_{i+1:02}.stl","seated_translation":[x,0,c["scoop"]["z"]]}for i,x in enumerate(centers(c))],"axles":{"nominal_d_mm":c["hinge"]["shaft_d"],"count":len(groups),"finished_between_head_faces_mm":axle_length(c),"retention":"formed ends; untested; do not print a thin axle"}}
    for p in sorted((ROOT/"exports").glob("*.stl")):
        if p.name=="body_cgal.stl":continue
        m=trimesh.load_mesh(p);manifest["exports"][p.name]={"sha256":sha(p),"bounds_mm":m.bounds.tolist(),"components":len(m.split()),"watertight":bool(m.is_watertight),"volume_mm3":float(m.volume)}
    (ROOT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("Two fit jobs and three production-preview jobs prepared; inspection scenes use actual numbered exports.")
if __name__=="__main__":main()
