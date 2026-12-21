#!/usr/bin/env python3
"""Slice the actual three production plates and record geometry warnings."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from build import ROOT


def support_summary(gcode):
    """Measure support extrusion from temporary G-code, without retaining it."""
    e=x=y=z=0.0; relative=False; kind=""; used=0.0; count=0
    low=[float("inf")]*3; high=[float("-inf")]*3
    for line in gcode.splitlines():
        if line.startswith(";TYPE:"):kind=line[6:].lower()
        body=line.split(";",1)[0].strip()
        if body=="M83":relative=True
        if body=="M82":relative=False
        if not body.startswith(("G0 ","G1 ","G92 ")):continue
        vals={k:float(v) for k,v in re.findall(r"([XYZE])(-?\d+(?:\.\d*)?)",body)}
        if body.startswith("G92"):
            e=vals.get("E",e);continue
        nx,ny,nz=vals.get("X",x),vals.get("Y",y),vals.get("Z",z)
        de=vals.get("E",0) if relative else vals.get("E",e)-e
        if "support material" in kind and de>0 and (nx!=x or ny!=y):
            used+=de;count+=1
            for pt in [(x,y,z),(nx,ny,nz)]:
                for j in range(3):low[j]=min(low[j],pt[j]);high[j]=max(high[j],pt[j])
        if "E" in vals:e=e+vals["E"] if relative else vals["E"]
        x,y,z=nx,ny,nz
    return {"extrusion_moves":count,"filament_length_mm":round(used,2),
            "extrusion_volume_cm3":round(used*3.141592653589793*(1.75/2)**2/1000,3),
            "bounds_min_mm":[round(v,3) for v in low] if count else None,
            "bounds_max_mm":[round(v,3) for v in high] if count else None}


def main():
    executable=os.environ.get("PRUSASLICER") or shutil.which("prusa-slicer") or shutil.which("PrusaSlicer")
    mac=Path("/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer")
    if not executable and mac.exists():executable=str(mac)
    if not executable:raise SystemExit("Install PrusaSlicer or set PRUSASLICER to its executable.")
    help_result=subprocess.run([executable,"--help"],capture_output=True,text=True)
    version=re.search(r"PrusaSlicer[^\n]*",help_result.stdout+help_result.stderr)
    manifest=json.loads((ROOT/"validation/meshes.json").read_text())
    source_sha=hashlib.sha256((ROOT/"scad/pill_bagging_tray.scad").read_bytes()).hexdigest()
    if source_sha!=manifest["source_sha256"]["scad/pill_bagging_tray.scad"]:
        raise RuntimeError("CAD changed: regenerate meshes before slicing.")
    common=["--export-gcode","--bed-shape","0x0,250x0,250x210,0x210","--max-print-height","210",
        "--nozzle-diameter","0.4","--layer-height","0.2","--first-layer-height","0.2","--perimeters","3",
        "--fill-pattern","rectilinear","--top-solid-layers","5","--bottom-solid-layers","5",
        "--skirts","0","--center","125,105"]
    report={"slicer":version.group(0) if version else "PrusaSlicer",
        "source_sha256":source_sha,"bed_mm":[250,210,210],"nozzle_mm":0.4,"layer_height_mm":0.2,
        "first_layer_height_mm":0.2,"perimeters":3,"top_bottom_solid_layers":5,"supports":"snug build-plate supports for stand and rim-down corner trial only, threshold 40 degrees and bridges left unsupported; PETG bed supports off","skirts":0,
        "physical_testing":"NOT PERFORMED",
        "note":"Generic geometry check. Use an established MK3S+ material profile. Temporary G-code is discarded.",
        "plates":{},"optional_fit_samples":{},"all_plates_passed":False}
    jobs=[("01_sorting_tray_7_days_PLA.stl",15,0,"PLA"),("02_retaining_stand_PLA.stl",20,2,"PLA"),("03_dividers_spout_and_7_clips_PETG.stl",100,5,"PETG"),("../optional-fit-test/spout_receiver_trial_PLA.stl",20,2,"PLA"),("../optional-fit-test/narrow_funnel_fit_sample.stl",15,0,"PLA"),("../optional-fit-test/single_petg_clip.stl",100,2,"PETG")]
    with tempfile.TemporaryDirectory(prefix="pill-wide-tabs-v20-slicing-") as tmp:
        for name,fill,brim,material in jobs:
            mesh=(ROOT/"stl"/name).resolve()
            rel=str(mesh.relative_to(ROOT))
            optional=name.startswith("../")
            bucket=report["optional_fit_samples" if optional else "plates"]
            label=mesh.name
            sha=hashlib.sha256(mesh.read_bytes()).hexdigest()
            if sha!=manifest["meshes"][rel]["sha256"]:raise RuntimeError("STL changed: "+name)
            output=Path(tmp)/(label+".gcode")
            supports=label in ["02_retaining_stand_PLA.stl","spout_receiver_trial_PLA.stl"]
            args=common+["--fill-density",str(fill)+"%","--brim-width",str(brim)]
            if supports:args += ["--support-material","--support-material-style","snug","--dont-support-bridges","--support-material-threshold","40"]
            if supports:args += ["--support-material-buildplate-only"]
            p=subprocess.run([executable]+args+["--output",str(output),str(mesh)],capture_output=True,text=True)
            log=p.stdout+p.stderr
            warnings=[s.strip() for s in log.splitlines() if "warning" in s.lower()]
            # Retain the known small-footprint advisory rather than hiding it
            # by enabling automatic supports (which generates none for the
            # spout). Every other warning remains a failure. A brim is included;
            # adhesion and printed strength still require the physical trial.
            adhesion_advisory=(label=='03_dividers_spout_and_7_clips_PETG.stl'
                and warnings==['print warning: Detected print stability issues:']
                and 'Low bed adhesion'in log and'Loose extrusions'not in log
                and'Collapsing'not in log)
            bucket[label]={"slice_succeeded":p.returncode==0,"mesh_sha256":sha,"warnings":warnings,
                "bed_adhesion_advisory":adhesion_advisory,
                "warning_details":log[log.find('print warning:'):log.find('89 =>')]if warnings else'',
                "suggested_material":material,"supports":supports,"support_buildplate_only":supports,"support_bridges":False,"infill_percent":fill,"brim_mm":brim,"gcode_included":False,"geometry_settings":args}
            if p.returncode or(warnings and not adhesion_advisory):
                (ROOT/"validation/slicer.json").write_text(json.dumps(report,indent=2)+"\n")
                raise RuntimeError(log)
            gcode=output.read_text()
            heights=[float(v)for v in re.findall(r'^;Z:(\d+(?:\.\d*)?)',gcode,re.M)]
            expected_height=manifest['meshes'][rel]['size_mm'][2]
            assert heights and abs(max(heights)-expected_height)<.21,(label,'incomplete height',heights[-1:]if heights else[],expected_height)
            bucket[label]['maximum_printed_layer_z_mm']=max(heights)
            tail=gcode[-25000:]
            bucket[label]["support_extrusion"]=support_summary(gcode)
            if (bucket[label]["support_extrusion"]["extrusion_moves"]>0)!=supports:
                raise RuntimeError("Unexpected presence or absence of actual support extrusion: "+label)
            if supports:
                for expected in ["; dont_support_bridges = 1", "; support_material_auto = 1", "; support_material_buildplate_only = "+str(int(supports))]:
                    if expected not in tail:raise RuntimeError("Unexpected support configuration: "+expected)
            for expected in ["; support_material = "+str(int(supports)),"; complete_objects = 0","; fill_density = "+str(fill)+"%"]:
                if expected not in tail:raise RuntimeError("Unexpected slice configuration: "+expected)
            bucket[label]["gcode_bytes"]=output.stat().st_size
            print(label+": pass, supports "+("on, snug; bridges unsupported" if supports else "off")+("; bed-adhesion advisory retained, 5 mm brim"if adhesion_advisory else", no warnings"),flush=True)
    report["all_plates_passed"]=True
    (ROOT/"validation/slicer.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":main()
