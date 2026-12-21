#!/usr/bin/env python3
"""Slice P7 plates with the known MK3S+ profiles, no brim; discard audit G-code."""
import json,subprocess,tempfile,hashlib,re,math
from pathlib import Path
from design import ROOT
from support_preview import inspect_supports,inspect_drawer_slot
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
def diagnostics(log):
    # Exact messages reviewed against the installed 2.9.6 release source.
    # A critical diagnostic, different radius/layer, path conflict or bridge
    # warning is never classified as this precomputation-cache fallback.
    known=[];warnings=[]
    first='Had to calculate Placeable Areas at radius 0 and layer 0, but precalculate was called. Performance may suffer!'
    second='Error: Not precalculated Placeable areas requested, radius 0, layer 0, critical: 0'
    for line in log.splitlines():
        if 'warning'not in line.lower()and'error'not in line.lower():continue
        if line.endswith(first)or line==second:known.append(line)
        else:warnings.append(line)
    review=ROOT/'validation/prusaslicer-organic-diagnostic.json'
    if known:assert review.exists()
    return warnings,{'category':'noncritical placeable-area cache recomputation','count':len(known),'source_review':str(review.relative_to(ROOT)),'source_review_sha256':hashlib.sha256(review.read_bytes()).hexdigest(),'messages':list(dict.fromkeys(first if x.endswith(first)else second for x in known))}
def support_audit(g,job):
    pos={'X':0.,'Y':0.,'Z':0.};kind='';points=[];segments=[]
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        if not re.match(r'^G[01]\s',line):continue
        v={k:float(n)for k,n in re.findall(r'([XYZEF])(-?\d*\.?\d+)',line)};before=pos.copy()
        for k in pos:
            if k in v:pos[k]=v[k]
        if v.get('E',0)>0 and 'support material'in kind.lower()and (pos['X']-before['X'])**2+(pos['Y']-before['Y'])**2>.0001:
            pair=[[before[k]for k in ['X','Y','Z']],[pos[k]for k in ['X','Y','Z']]];points.extend(pair);segments.append(pair)
    assert len(points)>20,'No targeted support toolpaths found'
    bounds=[[min(p[i]for p in points)for i in range(3)],[max(p[i]for p in points)for i in range(3)]]
    regions=list(zip(job['support_enforcer_bounds'],job['support_roles']))
    for x,y,z in points:
        assert 0<=x<=250 and 0<=y<=210,('Support toolpath outside print bed',[x,y,z])
        def inside(a,b):
            reach=max(0,b[2]-z)*math.tan(math.radians(25))+3
            return a[0]-reach<=x<=b[0]+reach and a[1]-reach<=y<=b[1]+reach and 0<=z<=b[2]+.05
        assert any(inside(a,b)for (a,b),role in regions),('support outside organic branch envelope',[x,y,z],regions)
    extra=inspect_supports(job,segments)
    extra.update(inspect_drawer_slot(job,segments))
    return {**extra,'extrusion_bounds_mm':bounds,'only_in_targeted_regions':job['support_roles'],'organic_branch_envelope':'25 degree maximum branch angle plus 3 mm tip/anchor allowance; all paths must fit bed','type':'Bed-grown organic supports with two interface layers, 0.2 mm top/bottom separation and 0.5 mm XY clearance.','scope':'Actual extruding XY toolpaths; retractions are excluded. Physical removal and surface finish remain untested.'}
def main():
    for bad in ['Error: gcode path conflicts found','Warning: Long bridging extrusions','Error: Not precalculated Placeable areas requested, radius 0, layer 0, critical: 1']:
        assert diagnostics(bad)[0], 'Unexpected suppression of an actual slicing problem'
    jobs=json.loads((ROOT/'layouts.json').read_text());report={'source_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in ['slice_jobs.py','support_preview.py','layouts.json','validation/prusaslicer-organic-diagnostic.json']},'scope':'Slicing audit only. No job is uploaded or started; generated G-code is discarded.','jobs':[]}
    profiles={'black':ROOT/'print-settings/MK3S_BLACK_PLA_NO_BRIM.ini','clear':ROOT/'print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini','bay':ROOT/'print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini'}
    with tempfile.TemporaryDirectory(prefix='pill-p7-slice-')as td:
        for j in jobs:
            clear='CLEAR'in j['file'];bay=j.get('support_enforcers',0)>0;profile=profiles['bay'if bay else'clear'if clear else'black'];out=Path(td)/(Path(j['file']).stem+'.gcode')
            cmd=[EXE,'--load',str(profile),'--export-gcode','--dont-arrange','--threads','1','--brim-width','0','--skirts','0','--raft-layers','0','--support-material'if bay else'--no-support-material','--output',str(out),str(ROOT/j['model_3mf'])]
            run=subprocess.run(cmd,capture_output=True,text=True);log=run.stdout+run.stderr;(ROOT/'validation'/(Path(j['file']).stem+'.slicer.log')).write_text(log)
            warnings,cache=diagnostics(log);g=out.read_text()if out.exists()else''
            settings={k.strip():v.strip()for l in g.splitlines()if l.startswith('; ')and' = 'in l for k,v in[l[2:].split(' = ',1)]}
            ok=run.returncode==0 and bool(g)and not warnings and all(settings.get(k)=='0'for k in['brim_width','skirts','raft_layers'])and settings.get('support_material')==('1'if bay else'0')and';TYPE:Skirt/Brim'not in g
            if bay:assert settings.get('raft_first_layer_expansion')=='0','No expanded support-base adhesion border is allowed.'
            entry={'file':j['model_3mf'],'model_sha256':hashlib.sha256((ROOT/j['model_3mf']).read_bytes()).hexdigest(),'profile_sha256':hashlib.sha256(profile.read_bytes()).hexdigest(),'profile':str(profile.relative_to(ROOT)),'status':'pass'if ok else'review_required','warnings':warnings,'noncritical_cache_diagnostics':cache,'slicer_returncode':run.returncode,'estimated_time':settings.get('estimated printing time (normal mode)'),'material_g':settings.get('total filament used [g]'),'brim_mm':settings.get('brim_width'),'supports':settings.get('support_material'),'layer_height':settings.get('layer_height'),'gcode_discarded':True}
            if bay:
                assert settings.get('support_material_style')=='organic'
                assert settings.get('support_material_buildplate_only')=='1'
                entry['targeted_supports']=support_audit(g,j)
                entry['support_style']=settings.get('support_material_style')
                entry['global_support_from_buildplate_only']=settings.get('support_material_buildplate_only')
                entry['object_settings']=j.get('object_settings',{})
            report['jobs'].append(entry);print(Path(j['file']).name+': '+entry['status']+' '+str(warnings)+'; cache diagnostics: '+str(cache['count']),flush=True)
    report['all_pass']=all(j['status']=='pass'for j in report['jobs']);(ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n');assert report['all_pass']
if __name__=='__main__':main()
