#!/usr/bin/env python3
"""Render the actual exported meshes with OpenSCAD's native renderer."""
import json,subprocess,hashlib
from design import ROOT,command
def main():
    jobs=[("assembly","assembly_open.png",[55,0,28]),("closed","assembly_closed.png",[65,0,24]),("closed_front","enclosed_front.png",[87,0,0]),("closed_rear","enclosed_rear.png",[65,0,200]),("enclosure_section","enclosure_section.png",[90,0,90]),("rear_section","rear_enclosure_section.png",[90,0,90]),("scoop","scoop.png",[60,0,30]),("trial","loading_trial.png",[55,0,24]),("section","loading_section.png",[90,0,90]),("hinge","hinge.png",[65,0,30]),("black_samples","black_fit_plate.png",[35,0,10]),("clear_samples","clear_fit_plate.png",[35,0,10]),("capacity","capacity.png",[55,0,28])]
    jobs.insert(10,("hinge_open","hinge_open.png",[65,0,30]))
    result=[]
    for scene,file,angles in jobs:
        path=ROOT/"renders"/file
        camera="0,0,0,"+",".join(map(str,angles))+",500"
        source=ROOT/("capacity.scad" if scene=="capacity" else "inspection.scad")
        cmd=command()+["--colorscheme","Tomorrow","--imgsize","1800,1200","--autocenter","--viewall","--projection","o","--camera",camera,"-D",f'scene="{scene}"',"-o",str(path),str(source)]
        p=subprocess.run(cmd,capture_output=True,text=True)
        (ROOT/"renders"/(file+".log")).write_text(p.stdout+p.stderr)
        if p.returncode:raise RuntimeError(p.stdout+p.stderr)
        result.append({"file":file,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"scene":scene,"scene_file":source.name,"scene_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),"command":cmd})
        print(file,flush=True)
    (ROOT/"renders"/"manifest.json").write_text(json.dumps({"source_scene_sha256":hashlib.sha256((ROOT/"inspection.scad").read_bytes()).hexdigest(),"geometry_manifest_sha256":hashlib.sha256((ROOT/"manifest.json").read_bytes()).hexdigest(),"views":result},indent=2)+"\n")
if __name__=="__main__":main()
