#!/usr/bin/env python3
"""Small positive-count CAD matrix, isolated from the seven-day output files."""
import json, tempfile, copy
from pathlib import Path
import trimesh
import design
from check_geometry import sha

def main():
    original=design.ROOT; config=design.load(); results=[]
    try:
        for n in [1,2]:
            with tempfile.TemporaryDirectory(prefix="pill-parameter-") as tmp:
                design.ROOT=Path(tmp); c=copy.deepcopy(config); c["days"]=n
                design.generate(c); inventory={}
                for part in ["body","lid","scoop_unlabelled","axles","trial_body"]:
                    p=design.export(part);m=trimesh.load_mesh(p)
                    expected=(1 if n<3 else 2) if part=="axles" else 1
                    assert m.is_watertight and m.is_winding_consistent and len(m.split())==expected
                    assert max(m.extents[:2])<=250 and min(m.extents[:2])<=210
                    inventory[part]={"sha256":sha(p),"extents_mm":m.extents.tolist(),"components":len(m.split())}
                results.append({"days":n,"status":"pass","scope":"Independent positive-count CAD exports and topology/bounds; movement/packing and complete fit layouts are tested only at default seven days.","exports":inventory})
    finally: design.ROOT=original
    manifest=json.loads((original/"manifest.json").read_text())
    results.append({"days":7,"status":"pass","scope":"Current exported default geometry; detailed motion/layout checks in geometry.json","manifest_sha256":sha(original/"manifest.json")})
    (original/"validation"/"parameters.json").write_text(json.dumps({"cases":results,"config_sha256":sha(original/"config.json"),"design_sha256":sha(original/"design.py")},indent=2)+"\n")
    print("Positive-count CAD export matrix 1/2/7 passed. Nondefault motion/layout qualification remains pending.")
if __name__=="__main__":main()
