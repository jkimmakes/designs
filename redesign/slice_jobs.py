#!/usr/bin/env python3
"""Geometry slicing audit. Temporary generic G-code is discarded, never shipped."""
import json,hashlib,subprocess,tempfile,re,time
from pathlib import Path
from design import ROOT
EXE="/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
def main():
    (ROOT/"validation").mkdir(exist_ok=True)
    jobs=json.loads((ROOT/"layouts.json").read_text())
    report={"scope":"Generic geometry slicing only; not machine-ready G-code or a tuned transparent PLA profile.","slicer":subprocess.run([EXE,"--help"],capture_output=True,text=True).stdout.splitlines()[0],"jobs":[]}
    with tempfile.TemporaryDirectory(prefix="pill-scoop-slicing-") as td:
        for j in jobs:
            stl=ROOT/j["file"];model=ROOT/j["model_3mf"];out=Path(td)/(stl.stem+".gcode")
            fill="100%" if "CLEAR" in stl.name else "20%"
            args=[EXE,"--export-gcode","--dont-arrange","--bed-shape","0x0,250x0,250x210,0x210","--max-print-height","210","--nozzle-diameter","0.4","--filament-diameter","1.75","--layer-height","0.2","--first-layer-height","0.2","--perimeters","3","--top-solid-layers","5","--bottom-solid-layers","5","--fill-pattern","rectilinear","--fill-density",fill,"--skirts","0","--brim-width","2","--output",str(out),str(model)]
            p=subprocess.run(args,capture_output=True,text=True);log=p.stdout+p.stderr
            (ROOT/"validation"/(stl.stem+".slicer.log")).write_text(log)
            warnings=[s.strip() for s in log.splitlines()if"warning"in s.lower()]
            g=out.read_text()if out.exists()else""
            levels=[float(x)for x in re.findall(r"^;Z:(\d+(?:\.\d*)?)",g,re.M)]
            entry={"file":j["file"],"mesh_sha256":hashlib.sha256(stl.read_bytes()).hexdigest(),"slice_input":j["model_3mf"],"slice_input_sha256":hashlib.sha256(model.read_bytes()).hexdigest(),"slice_succeeded":p.returncode==0,"warnings":warnings,"loose_extrusions":"Loose extrusions"in log,"collapsing":"Collapsing"in log,"layer_count":len(levels),"max_layer_z_mm":max(levels)if levels else None,"support_enabled":"; support_material = 1"in g[-30000:],"gcode_discarded":True,"settings":args[1:]}
            entry["status"]="pass"if p.returncode==0 and levels and not warnings and not entry["support_enabled"]else"review_required"
            report["jobs"].append(entry);print(stl.name+": "+entry["status"]+(" "+str(warnings)if warnings else""),flush=True)
    report["all_jobs_without_warnings"]=all(j["status"]=="pass"for j in report["jobs"])
    (ROOT/"validation"/"slicer.json").write_text(json.dumps(report,indent=2)+"\n")
if __name__=="__main__":main()
