#!/usr/bin/env python3
"""Slice P6 plates with the known MK3S+ profiles, no brim; discard audit G-code."""
import json,subprocess,tempfile,hashlib,re
from pathlib import Path
from design import ROOT
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
def bridge_audit(g):
    import math
    pos={'X':0.,'Y':0.,'Z':0.};kind='';found=[]
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        if not re.match(r'^G[01]\s',line):continue
        v={k:float(n)for k,n in re.findall(r'([XYZEF])(-?\d*\.?\d+)',line)};before=pos.copy()
        for k in pos:
            if k in v:pos[k]=v[k]
        dx=pos['X']-before['X'];dy=pos['Y']-before['Y']
        if v.get('E',0)>0 and 'bridge'in kind.lower()and 18.25<pos['Z']<18.85 and abs(dx)<.1 and 25<abs(dy)<40:
            found.append({'from':[before['X'],before['Y']],'to':[pos['X'],pos['Y']],'z':pos['Z'],'span_mm':math.hypot(dx,dy)})
    assert len(found)>=10,('Expected Y-directed pocket ceiling bridge toolpaths not found',len(found))
    return {'long_y_directed_bridge_paths':len(found),'span_range_including_anchors_mm':[min(p['span_mm']for p in found),max(p['span_mm']for p in found)],'layer_z_mm':sorted(set(p['z']for p in found)),'scope':'Sliced toolpath evidence only; bridge sag and physical fit untested.'}
def support_audit(g,job):
    pos={'X':0.,'Y':0.,'Z':0.};kind='';points=[]
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        if not re.match(r'^G[01]\s',line):continue
        v={k:float(n)for k,n in re.findall(r'([XYZEF])(-?\d*\.?\d+)',line)};before=pos.copy()
        for k in pos:
            if k in v:pos[k]=v[k]
        if v.get('E',0)>0 and 'support material'in kind.lower()and (pos['X']-before['X'])**2+(pos['Y']-before['Y'])**2>.0001:points.extend([[before[k]for k in ['X','Y','Z']],[pos[k]for k in ['X','Y','Z']]])
    assert len(points)>20,'No targeted support toolpaths found'
    bounds=[[min(p[i]for p in points)for i in range(3)],[max(p[i]for p in points)for i in range(3)]]
    regions=list(zip(job['support_enforcer_bounds'],job['support_roles']))
    for x,y,z in points:
        assert any(a[0]-3<=x<=b[0]+3 and a[1]-3<=y<=b[1]+3 and (3 if role=='drawer_bay'else 0)<=z<=b[2]+.05 for (a,b),role in regions),('support outside intended regions',[x,y,z],regions)
    return {'extrusion_bounds_mm':bounds,'only_in_targeted_regions':job['support_roles'],'xy_anchor_allowance_mm':3,'type':'Removable snug supports with two interface layers, 0.2 mm top/bottom separation and 0.5 mm XY clearance.','scope':'Actual extruding XY toolpaths; retractions are excluded. Physical removal and surface finish remain untested.'}
def main():
    jobs=json.loads((ROOT/'layouts.json').read_text());report={'scope':'Slicing audit only. No job is uploaded or started; generated G-code is discarded.','jobs':[]}
    profiles={'black':ROOT/'print-settings/MK3S_BLACK_PLA_NO_BRIM.ini','clear':ROOT/'print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini','bay':ROOT/'print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini'}
    with tempfile.TemporaryDirectory(prefix='pill-p6-slice-')as td:
        for j in jobs:
            clear='CLEAR'in j['file'];bay=j.get('support_enforcers',0)>0;profile=profiles['bay'if bay else'clear'if clear else'black'];out=Path(td)/(Path(j['file']).stem+'.gcode')
            cmd=[EXE,'--load',str(profile),'--export-gcode','--dont-arrange','--brim-width','0','--skirts','0','--raft-layers','0','--support-material'if bay else'--no-support-material','--output',str(out),str(ROOT/j['model_3mf'])]
            run=subprocess.run(cmd,capture_output=True,text=True);log=run.stdout+run.stderr;(ROOT/'validation'/(Path(j['file']).stem+'.slicer.log')).write_text(log)
            warnings=[l for l in log.splitlines()if'warning'in l.lower()or'error'in l.lower()];g=out.read_text()if out.exists()else''
            settings={k.strip():v.strip()for l in g.splitlines()if l.startswith('; ')and' = 'in l for k,v in[l[2:].split(' = ',1)]}
            ok=run.returncode==0 and bool(g)and not warnings and all(settings.get(k)=='0'for k in['brim_width','skirts','raft_layers'])and settings.get('support_material')==('1'if bay else'0')and';TYPE:Skirt/Brim'not in g
            if bay:assert settings.get('raft_first_layer_expansion')=='0','No expanded support-base adhesion border is allowed.'
            entry={'file':j['model_3mf'],'model_sha256':hashlib.sha256((ROOT/j['model_3mf']).read_bytes()).hexdigest(),'profile_sha256':hashlib.sha256(profile.read_bytes()).hexdigest(),'profile':str(profile.relative_to(ROOT)),'status':'pass'if ok else'review_required','warnings':warnings,'estimated_time':settings.get('estimated printing time (normal mode)'),'material_g':settings.get('total filament used [g]'),'brim_mm':settings.get('brim_width'),'supports':settings.get('support_material'),'layer_height':settings.get('layer_height'),'gcode_discarded':True}
            if bay:
                assert settings.get('bridge_angle')=='90'
                entry['targeted_supports']=support_audit(g,j)
            report['jobs'].append(entry);print(Path(j['file']).name+': '+entry['status']+' '+str(warnings),flush=True)
    report['all_pass']=all(j['status']=='pass'for j in report['jobs']);(ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n');assert report['all_pass']
if __name__=='__main__':main()
