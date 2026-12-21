#!/usr/bin/env python3
"""Native CAD views, always importing the actual exported parts."""
import json,subprocess,hashlib
from design import ROOT,command
def main():
    jobs=[('assembly','assembly_open.png',[55,0,28],0),('closed','assembly_closed.png',[65,0,24],0),
          ('top','sorting_surface_top.png',[0,0,0],0),('scoop_compare','scoop_size_comparison.png',[58,0,25],0),
          ('recess_section','recess_section.png',[90,0,90],0),('overflow','overflow_exploded.png',[55,0,32],0),
          ('overflow_open','overflow_ready.png',[58,0,50],0),('hinge','three_group_hinge.png',[62,0,205],0),
          ('rear_clearance','rear_clearance_closed.png',[90,0,90],0),('rear_clearance','rear_clearance_15deg.png',[90,0,90],15),
          ('grip','side_finger_recess.png',[60,0,115],0),('grip','side_finger_recess_exterior.png',[65,0,290],0),
          ('black_plate','scoops_overflow_plate.png',[35,0,10],0)]
    result=[]
    for scene,file,angles,angle in jobs:
        p=ROOT/'renders'/file;camera='0,0,0,'+','.join(map(str,angles))+',500'
        cmd=command()+['--colorscheme','Tomorrow','--imgsize','1600,1100','--autocenter','--viewall','--projection','o','--camera',camera,'-D',f'scene="{scene}"','-D',f'angle={angle}','-o',str(p),str(ROOT/'inspection.scad')]
        r=subprocess.run(cmd,capture_output=True,text=True);p.with_suffix('.log').write_text(r.stdout+r.stderr)
        assert r.returncode==0 and'WARNING:'not in r.stderr,(file,r.stderr)
        result.append({'file':file,'scene':scene,'angle':angle,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'command':cmd});print(file,flush=True)
    (ROOT/'renders/manifest.json').write_text(json.dumps({'inspection_sha256':hashlib.sha256((ROOT/'inspection.scad').read_bytes()).hexdigest(),'views':result},indent=2)+'\n')
if __name__=='__main__':main()
