#!/usr/bin/env python3
"""Slice P4 plates with the known MK3S+ profiles, no brim; discard audit G-code."""
import json,subprocess,tempfile,hashlib,re
from pathlib import Path
from design import ROOT
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
def main():
    jobs=json.loads((ROOT/'layouts.json').read_text());report={'scope':'Slicing audit only. No job is uploaded or started; generated G-code is discarded.','jobs':[]}
    profiles={'black':ROOT/'../print-jobs/2026-10-26/MK3S_PLA_0.20mm_NO_BRIM.ini','clear':ROOT/'../print-jobs/2026-10-27/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini'}
    with tempfile.TemporaryDirectory(prefix='pill-p4-slice-')as td:
        for j in jobs:
            clear='CLEAR'in j['file'];profile=profiles['clear'if clear else'black'];out=Path(td)/(Path(j['file']).stem+'.gcode')
            cmd=[EXE,'--load',str(profile),'--export-gcode','--dont-arrange','--brim-width','0','--skirts','0','--raft-layers','0','--no-support-material','--output',str(out),str(ROOT/j['model_3mf'])]
            run=subprocess.run(cmd,capture_output=True,text=True);log=run.stdout+run.stderr;(ROOT/'validation'/(Path(j['file']).stem+'.slicer.log')).write_text(log)
            warnings=[l for l in log.splitlines()if'warning'in l.lower()or'error'in l.lower()];g=out.read_text()if out.exists()else''
            settings={k.strip():v.strip()for l in g.splitlines()if l.startswith('; ')and' = 'in l for k,v in[l[2:].split(' = ',1)]}
            ok=run.returncode==0 and bool(g)and not warnings and all(settings.get(k)=='0'for k in['brim_width','skirts','raft_layers','support_material'])and';TYPE:Skirt/Brim'not in g
            entry={'file':j['model_3mf'],'model_sha256':hashlib.sha256((ROOT/j['model_3mf']).read_bytes()).hexdigest(),'profile_sha256':hashlib.sha256(profile.read_bytes()).hexdigest(),'profile':str(profile.relative_to(ROOT.parent)),'status':'pass'if ok else'review_required','warnings':warnings,'estimated_time':settings.get('estimated printing time (normal mode)'),'material_g':settings.get('total filament used [g]'),'brim_mm':settings.get('brim_width'),'supports':settings.get('support_material'),'layer_height':settings.get('layer_height'),'gcode_discarded':True}
            report['jobs'].append(entry);print(Path(j['file']).name+': '+entry['status']+' '+str(warnings),flush=True)
    report['all_pass']=all(j['status']=='pass'for j in report['jobs']);(ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n');assert report['all_pass']
if __name__=='__main__':main()
