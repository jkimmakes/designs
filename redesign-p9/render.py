"""Native inspection renders of the exact fit parts and arranged plate."""
import sys,subprocess,json,hashlib
from build import ROOT
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from design import command
def main():
 jobs=[('plate',[40,0,20]),('daily',[55,0,25]),('overflow',[55,0,300]),('overflow_removed',[55,0,115]),('closed_daily',[55,0,25]),('closed_overflow',[55,0,300])]
 out=[]
 for scene,angles in jobs:
  p=ROOT/'renders'/f'{scene}.png'
  cmd=command()+['--backend','Manifold','--colorscheme','Tomorrow','--imgsize','1600,1100',
   '--autocenter','--viewall','--projection','o','--camera','0,0,0,'+','.join(map(str,angles))+',500',
   '-D',f'scene="{scene}"','-o',str(p),str(ROOT/'inspection.scad')]
  r=subprocess.run(cmd,capture_output=True,text=True);p.with_suffix('.log').write_text(r.stdout+r.stderr)
  assert not r.returncode and'ERROR:'not in r.stderr and'WARNING:'not in r.stderr,r.stderr
  out.append(dict(file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()));print(p.name,flush=True)
 (ROOT/'renders/manifest.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
