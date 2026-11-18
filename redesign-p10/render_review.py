from pathlib import Path
import sys,subprocess
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from design import command
for name,angle in [('closed',[55,0,300]),('removed',[55,0,115]),('interface_section',[90,0,0])]:
    args=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1400,1000',
      '--autocenter','--viewall','--projection','o','--camera','0,0,0,'+','.join(map(str,angle))+',500',
      '-D',f'scene="{name}"','-o',str(ROOT/'renders'/f'{name}.png'),str(ROOT/'inspection.scad')]
    p=subprocess.run(args,capture_output=True,text=True)
    (ROOT/'renders'/f'{name}.log').write_text(p.stdout+p.stderr)
    assert not p.returncode and 'ERROR:'not in p.stderr and 'WARNING:'not in p.stderr,p.stderr
    print(name,flush=True)
