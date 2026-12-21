import sys,subprocess,json,hashlib
from build import ROOT
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from design import command
views=[]
for name,angle in [('plate',[50,0,20]),('window',[65,0,205]),('daily',[60,0,205]),('overflow',[60,0,205])]:
    p=ROOT/'renders'/f'{name}.png'
    run=subprocess.run(command()+['--render','--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1400,1000',
      '--autocenter','--viewall','--projection','o','--camera','0,0,0,'+','.join(map(str,angle))+',500',
      '-D',f'scene="{name}"','-o',str(p),str(ROOT/'inspection.scad')],capture_output=True,text=True)
    (ROOT/'renders'/f'{name}.log').write_text(run.stdout+run.stderr)
    assert not run.returncode and'WARNING:'not in run.stderr and'ERROR:'not in run.stderr,run.stderr
    views.append({'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()});print(name,flush=True)
(ROOT/'renders/manifest.json').write_text(json.dumps(views,indent=2)+'\n')
