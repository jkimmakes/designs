#!/usr/bin/env python3
"""Bind the delivered geometry, reports, references and native views by hash."""
import hashlib, json, platform, subprocess, importlib.metadata
from pathlib import Path
import numpy as np, trimesh
from design import ROOT, command

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_map(mapping):
    for name,digest in mapping.items():assert sha(ROOT/name)==digest, ("stale artifact",name)
def main():
    geom=json.loads((ROOT/"manifest.json").read_text())
    verify_map(geom["source_hashes"])
    for name,d in geom["exports"].items():assert sha(ROOT/"exports"/name)==d["sha256"], name
    report=json.loads((ROOT/"validation/geometry.json").read_text())
    assert report["source_hashes"]==geom["source_hashes"]
    assert report["checks"]["artifact_hashes"]["manifest_sha256"]==sha(ROOT/"manifest.json")
    verify_map(json.loads((ROOT/"validation/capacity.json").read_text())["source_sha256"])
    enclosure=json.loads((ROOT/"validation/enclosure.json").read_text())
    verify_map(enclosure["source_sha256"])
    assert enclosure["status"]=="pass"
    hinge=json.loads((ROOT/"validation/hinge.json").read_text())
    verify_map(hinge["source_sha256"])
    assert hinge["status"]=="pass"
    params=json.loads((ROOT/"validation/parameters.json").read_text())
    assert params["config_sha256"]==sha(ROOT/"config.json")
    assert params["design_sha256"]==sha(ROOT/"design.py")
    assert params["cases"][-1]["manifest_sha256"]==sha(ROOT/"manifest.json")
    slices=json.loads((ROOT/"validation/slicer.json").read_text())
    for job in slices["jobs"]:
        assert sha(ROOT/job["file"])==job["mesh_sha256"]
        assert sha(ROOT/job["slice_input"])==job["slice_input_sha256"]
    renders=json.loads((ROOT/"renders/manifest.json").read_text())
    assert renders["geometry_manifest_sha256"]==sha(ROOT/"manifest.json")
    for view in renders["views"]:
        assert sha(ROOT/"renders"/view["file"])==view["sha256"]
        assert sha(ROOT/view["scene_file"])==view["scene_sha256"]
    paths=[]
    for p in ROOT.rglob("*"):
        if not p.is_file() or "__pycache__" in p.parts or p==ROOT/"validation/evidence.json":continue
        paths.append(p)
    version_run=subprocess.run(command()+["--version"],capture_output=True,text=True)
    versions={"python":platform.python_version(),"OpenSCAD":(version_run.stdout+version_run.stderr).strip(),"PrusaSlicer":slices["slicer"],"python_packages":{name:importlib.metadata.version(name)for name in ["numpy","trimesh","manifold3d","scipy","matplotlib","shapely"]}}
    # Envelopes are measured from the same actual part meshes, not nominal
    # footprint parameters. Keep lid and withdrawal states distinct.
    c=json.loads((ROOT/"config.json").read_text());fixed=trimesh.load_mesh(ROOT/"exports/body.stl")
    seated=[]
    for inst in geom["assembly_instances"]:
        p=trimesh.load_mesh(ROOT/inst["file"]);p.apply_translation(inst["seated_translation"]);seated.append(p)
    cover=trimesh.load_mesh(ROOT/"exports/lid.stl")
    axis=[0,c["depth"]+c["hinge"]["axis_y_offset"],c["hinge"]["axis_z"]]
    opened=cover.copy();opened.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-c["lid"]["open_angle"]),[1,0,0],axis))
    extracted=[p.copy()for p in seated];extracted[2].apply_translation([0,-72,0])
    states={"closed_all_seated":[fixed,cover,*seated],"lid_open_all_seated":[fixed,opened,*seated],"lid_open_one_scoop_withdrawn_72mm":[fixed,opened,*extracted]}
    envelopes={}
    for name,parts in states.items():
        b=trimesh.util.concatenate(parts).bounds
        envelopes[name]={"bounds_mm":b.tolist(),"width_depth_height_mm":(b[1]-b[0]).tolist()}
    payload={"prototype":c["prototype"],"artifact_consistency":"pass","release":"FIT PROTOTYPE ONLY; physical trials not run; broader acceptance incomplete","versions":versions,"all_generic_slice_jobs_without_warnings":slices["all_jobs_without_warnings"],"closed_enclosure_check":enclosure["status"],"actual_assembly_envelopes":envelopes,"files":{str(p.relative_to(ROOT)):sha(p)for p in sorted(paths)}}
    (ROOT/"validation/evidence.json").write_text(json.dumps(payload,indent=2)+"\n")
    print(f"Evidence bound: {len(paths)} files; current source/export/report/view consistency verified.")
if __name__=="__main__":main()
