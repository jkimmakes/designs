#!/usr/bin/env python3
"""Native inspection images from actual final exported parts."""
import json,subprocess,hashlib
from design import ROOT,command
def main():
    jobs=[('assembly','assembly_open.png',[45,0,330],0),('closed','assembly_closed.png',[65,0,330],0),('drawer_open','overflow_drawer_open.png',[35,0,305],0),('drawer_open','overflow_drawer_top.png',[0,0,0],0),('drawer_closed','overflow_drawer_closed.png',[55,0,305],0),('drawer_removed','overflow_drawer_removed.png',[50,0,115],0),('drawer_section','drawer_section_open.png',[90,0,0],0),('drawer_section_closed','drawer_section_closed.png',[90,0,0],0),('lip_section','nesting_lip_section.png',[90,0,90],0),('lip_section_open','nesting_lip_extended_section.png',[90,0,90],0),('hinge','piano_hinge.png',[62,0,205],0),('rear_clearance','rear_clearance_closed.png',[90,0,90],0),('rear_clearance','rear_clearance_15deg.png',[90,0,90],15),('fit_plate','fit_plate.png',[35,0,10],0),('scoop_plate','seven_scoops_and_drawer_plate.png',[35,0,10],0)]
    result=[]
    for scene,file,angles,angle in jobs:
        p=ROOT/'renders'/file;cmd=command()+['--colorscheme','Tomorrow','--imgsize','1600,1100','--autocenter','--viewall','--projection','o','--camera','0,0,0,'+','.join(map(str,angles))+',500','-D',f'scene="{scene}"','-D',f'angle={angle}','-o',str(p),str(ROOT/'inspection.scad')]
        r=subprocess.run(cmd,capture_output=True,text=True);p.with_suffix('.log').write_text(r.stdout+r.stderr);assert r.returncode==0 and'WARNING:'not in r.stderr,(file,r.stderr)
        result.append({'file':file,'scene':scene,'angle':angle,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'command':cmd});print(file,flush=True)
    (ROOT/'renders/manifest.json').write_text(json.dumps({'inspection_sha256':hashlib.sha256((ROOT/'inspection.scad').read_bytes()).hexdigest(),'views':result},indent=2)+'\n')
if __name__=='__main__':main()
