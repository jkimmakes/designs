"""Slice only the authorized four-part PLA fit test, always without a brim."""
from pathlib import Path
import subprocess,json,re,hashlib,sys,math
from build import ROOT,C
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from slice_jobs import diagnostics
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
JOB=ROOT/'../print-jobs/2026-10-30'
def main():
 JOB.mkdir(exist_ok=True)
 model=ROOT/'fit-prints/01_P9_daily_overflow_PLA_FIT_NO_BRIM.3mf'
 profile=ROOT/'print-settings/MK3S_PLA_FIT_NO_BRIM.ini'
 out=JOB/'01_P9_daily_overflow_fit_PLA_MK3S_NO_BRIM.gcode'
 cmd=[EXE,'--load',str(profile),'--export-gcode','--dont-arrange','--threads','1',
  '--brim-width','0','--skirts','0','--raft-layers','0','--support-material','--output',str(out),str(model)]
 run=subprocess.run(cmd,capture_output=True,text=True);log=run.stdout+run.stderr
 (JOB/'slice.log').write_text(log)
 assert run.returncode==0 and out.exists()
 warnings,cache=diagnostics(log)
 if warnings:print(log[:log.find('70 =>')if '70 =>'in log else len(log)],flush=True)
 assert not warnings,warnings
 g=out.read_text();settings={k.strip():v.strip()for l in g.splitlines()if l.startswith('; ')and' = 'in l for k,v in[l[2:].split(' = ',1)]}
 for k in ['brim_width','skirts','raft_layers','raft_first_layer_expansion']:assert settings[k]=='0',(k,settings.get(k))
 assert ';TYPE:Skirt/Brim'not in g and';TYPE:Support material'in g
 assert settings['support_material']=='1'and settings['support_material_style']=='organic'and settings['support_material_buildplate_only']=='1'
 assert settings['filament_type']=='PLA'and settings['nozzle_diameter']=='0.4'
 assert settings['bed_shape']=='0x0,250x0,250x210,0x210'
 assert settings['layer_height']=='0.2'and settings['perimeters']=='3'
 assert settings['first_layer_temperature']=='215'and settings['temperature']=='210'and settings['bed_temperature']=='60'
 assert 'M862.3 P "MK3S"'in g and'M83'in g
 # Toolpath audit honors relative/absolute extrusion and G92 resets.
 pos=dict(X=0.,Y=0.,Z=0.,E=0.);relative=False;kind='';points=[];support_points=[];purge=[];counts={};maxflow=0.;feed=0.
 for l in g.splitlines():
  if l.startswith(';TYPE:'):kind=l[6:]
  body=l.split(';',1)[0].strip()
  if body=='M83':relative=True
  if body=='M82':relative=False
  if body.startswith('G92 '):
   for k,v in re.findall(r'([XYZE])(-?\d*\.?\d+)',body):pos[k]=float(v)
   continue
  if not re.match(r'^G[01]\s',body):continue
  values={k:float(v)for k,v in re.findall(r'([XYZEF])(-?\d*\.?\d+)',body)};before=pos.copy()
  for k in pos:
   if k in values:pos[k]=pos[k]+values[k]if k=='E'and relative else values[k]
  if'F'in values:feed=values['F']
  de=pos['E']-before['E'];length=math.hypot(pos['X']-before['X'],pos['Y']-before['Y'])
  if de>0 and length>1e-6 and kind:
   if kind=='Custom':
    # The official MK3S startup purges on the front apron at Y=-3.
    # It is separate from model/support bounds, and still checked exactly.
    assert not points and before['Y']==-3 and pos['Y']==-3 and abs(pos['Z']-.2)<.001
    assert 0<=before['X']<=100 and 0<=pos['X']<=100
    purge.append([before.copy(),pos.copy()]);continue
   counts[kind]=counts.get(kind,0)+1
   points.extend([[before[k]for k in'XYZ'],[pos[k]for k in'XYZ']])
   if 'support'in kind.lower():
    support_points.extend([[before[k]for k in'XYZ'],[pos[k]for k in'XYZ']])
   maxflow=max(maxflow,de*math.pi*(1.75/2)**2/length*feed/60)
 assert points
 bounds=[[min(p[i]for p in points)for i in range(3)],[max(p[i]for p in points)for i in range(3)]]
 assert all(bounds[0][i]>=-.001 for i in range(3))and all(bounds[1][i]<=[250,210,210][i]for i in range(3))
 assert maxflow<=15.1,(maxflow,'PLA flow limit')
 assert support_points
 for x,y,z in support_points:
  assert 155<x<225 and 48.5<y<130,('support outside receiver region',x,y,z)
 objects=re.findall(r'^; printing object (.+)',g,re.M)
 # Slicer labels are OctoPrint object comments; check four unique object names.
 unique=sorted(set(objects));assert len(unique)==4,(len(unique),unique[:8])
 result=dict(status='pass',file=out.name,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
  model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),profile_sha256=hashlib.sha256(profile.read_bytes()).hexdigest(),
  estimated_time=settings.get('estimated printing time (normal mode)'),filament_g=settings.get('total filament used [g]'),
  model_and_support_bounds_mm=bounds,startup_purge_segments=len(purge),object_count=len(unique),toolpath_types=counts,max_flow_mm3_s=maxflow,
  brim_mm=0,skirts=0,raft_layers=0,supports='organic, bed-only, overflow receiver only',support_extrusion_points=len(support_points),
  noncritical_cache_diagnostics=cache,material='PLA',bed_clear_confirmed_by_user=True,
  state='Sliced and checked, not uploaded',purpose=C['print']['purpose'])
 (JOB/'preflight.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
