#!/usr/bin/env python3
"""Arrange actual exports, and make inspection scenes that import those files."""
import json,hashlib,subprocess,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh
from design import ROOT,load,centers,body_width,coupon_width,axle_length,hinge_groups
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
    return {"file":str(path.relative_to(ROOT)),"model_3mf":str(mfpath.relative_to(ROOT)),"model_3mf_sha256":sha(mfpath),"components":len(parts),"part_bounds":[p.bounds.tolist() for p in parts],"sha256":sha(path),"brim_mm":0}
