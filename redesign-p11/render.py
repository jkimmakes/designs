"""Native renders from actual PETG part meshes and preloaded seating meshes."""
import sys,subprocess,json,hashlib
from build import ROOT
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from design import command
jobs=[('closed_daily',[55,0,25]),('closed_overflow',[55,0,300]),('overflow_removed',[55,0,115]),
      ('spring_detail',[125,0,20]),('test_plate',[45,0,20])]
views=[]
for scene,angles in jobs:
    p=ROOT/'renders'/f'{scene}.png'
    run=subprocess.run(command()+['--render','--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1400,1000',
      '--autocenter','--viewall','--projection','o','--camera','0,0,0,'+','.join(map(str,angles))+',500',
      '-D',f'scene="{scene}"','-o',str(p),str(ROOT/'inspection.scad')],capture_output=True,text=True)
    (ROOT/'renders'/f'{scene}.log').write_text(run.stdout+run.stderr)
    assert run.returncode==0 and'ERROR:'not in run.stderr and'WARNING:'not in run.stderr,run.stderr
    views.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});print(p.name,flush=True)
(ROOT/'renders/manifest.json').write_text(json.dumps({'views':views,'note':'Amber highlights an integral spring region; it is the same PETG as the scoop, not a separate insert.'},indent=2)+'\n')
