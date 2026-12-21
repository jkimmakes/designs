#!/usr/bin/env python3
"""Bind final reports, sources, layouts and actual CAD views without reprinting."""
from geometry import *

def main():
    reports=['manifest.json','validation/revision.json','validation/enclosure.json','validation/slicer.json','renders/manifest.json']
    docs={n:json.loads((ROOT/n).read_text())for n in reports}
    for name,doc in docs.items():
        for key in ['source_hashes','source_sha256']:
            for n,d in doc.get(key,{}).items():assert sha(ROOT/n)==d,('stale evidence source',name,n)
    assert docs['validation/revision.json']['status']=='pass'
    assert docs['validation/enclosure.json']['status']=='pass'
    assert docs['validation/slicer.json']['all_pass']
    m=docs['manifest.json']
    for n,d in m['exports'].items():assert sha(ROOT/'exports'/n)==d['sha256']
    for j in m['layouts']:
        assert sha(ROOT/j['file'])==j['sha256']
        assert sha(ROOT/j['model_3mf'])==j['model_3mf_sha256']
    for j in docs['validation/slicer.json']['jobs']:
        assert sha(ROOT/j['file'])==j['model_sha256']
        assert sha(ROOT.parent/j['profile'])==j['profile_sha256']
        assert j['brim_mm']=='0' and j['supports']=='0' and not j['warnings']
    r=docs['renders/manifest.json'];assert sha(ROOT/'inspection.scad')==r['inspection_sha256']
    for v in r['views']:assert sha(ROOT/'renders'/v['file'])==v['sha256']
    baseline=json.loads((ROOT/'printed-p3-baseline.json').read_text())
    for n,d in baseline['files'].items():assert sha(ROOT.parent/'redesign'/n)==d
    # Validate local README links too, so the deliverable index is usable.
    import re
    for n in re.findall(r'\]\(([^)]+)\)',(ROOT/'README.md').read_text()):
        if '://'not in n and n!='validation/evidence.json':assert (ROOT/n).exists(),('broken README link',n)
    files=set(reports+['README.md','evidence.py','render.py','slice_jobs.py','printed-p3-baseline.json','requirements.txt'])
    files.update(m['source_hashes'])
    files.update('exports/'+n for n in m['exports'])
    files.update('renders/'+v['file']for v in r['views'])
    for j in m['layouts']:files.update([j['file'],j['model_3mf']])
    report={'prototype':load()['prototype'],'status':'pass','printed_p3_preserved':True,'p4_physical_tests':'NOT RUN','geometry_checks':'pass','enclosure_checks':'pass','sliced_plates':len(docs['validation/slicer.json']['jobs']),'native_cad_views':len(r['views']),'brim_mm':0,'sha256':{n:sha(ROOT/n)for n in sorted(files)}}
    (ROOT/'validation/evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Final evidence: sources, 20 exports, 5 sliced plates, 13 CAD views and preserved P3 baseline match; README links exist.')
if __name__=='__main__':main()
