#!/usr/bin/env python3
"""Bind final reports, sources, layouts and actual CAD views without reprinting."""
from geometry import *

def main():
    reports=['manifest.json','validation/revision.json','validation/enclosure.json','validation/flow.json','validation/slicer.json','renders/manifest.json']
    docs={n:json.loads((ROOT/n).read_text())for n in reports}
    for name,doc in docs.items():
        for key in ['source_hashes','source_sha256']:
            for n,d in doc.get(key,{}).items():assert sha(ROOT/n)==d,('stale evidence source',name,n)
    assert docs['validation/revision.json']['status']=='pass'
    assert docs['validation/enclosure.json']['status']=='pass'
    assert docs['validation/flow.json']['status']=='pass'
    assert docs['validation/slicer.json']['all_pass']
    m=docs['manifest.json']
    for n,d in m['exports'].items():assert sha(ROOT/'exports'/n)==d['sha256']
    for j in m['layouts']:
        assert sha(ROOT/j['file'])==j['sha256']
        assert sha(ROOT/j['model_3mf'])==j['model_3mf_sha256']
    for j in docs['validation/slicer.json']['jobs']:
        assert sha(ROOT/j['file'])==j['model_sha256']
        assert sha(ROOT/j['profile'])==j['profile_sha256']
        assert j['brim_mm']=='0' and not j['warnings'] and j['slicer_returncode']==0
        d=j['noncritical_cache_diagnostics'];assert sha(ROOT/d['source_review'])==d['source_review_sha256']
        assert j['supports']==('1' if 'targeted_supports' in j else '0')
        extra=j.get('targeted_supports',{})
        if 'preview'in extra:
            assert sha(ROOT/extra['preview'])==extra['preview_sha256']
            assert sha(ROOT/'support_preview.py')==extra['support_preview_source_sha256']
    drawer=mesh('overflow_drawer')
    steep=(drawer.face_normals[:,2]<-math.sqrt(.5)-.001)&(drawer.triangles[:,:,2].min(axis=1)>drawer.bounds[0,2]+.2)
    assert not steep.any(), 'Unsupported downward faces over 45 degrees on the drawer'
    r=docs['renders/manifest.json'];assert sha(ROOT/'inspection.scad')==r['inspection_sha256']
    for v in r['views']:assert sha(ROOT/'renders'/v['file'])==v['sha256']
    baseline=json.loads((ROOT/'printed-p3-baseline.json').read_text())
    for n,d in baseline['files'].items():assert sha(ROOT.parent/'redesign'/n)==d
    # Validate local README links too, so the deliverable index is usable.
    import re
    for n in re.findall(r'\]\(([^)]+)\)',(ROOT/'README.md').read_text()):
        if '://'not in n and n!='validation/evidence.json':assert (ROOT/n).exists(),('broken README link',n)
    for n,d in json.loads((ROOT/'previous-p4-baseline.json').read_text())['files'].items():assert sha(ROOT.parent/'redesign-p4'/n)==d
    for n,d in json.loads((ROOT/'previous-p5-baseline.json').read_text())['files'].items():assert sha(ROOT.parent/'redesign-p5'/n)==d
    for n,d in json.loads((ROOT/'previous-p6-baseline.json').read_text())['files'].items():assert sha(ROOT.parent/'redesign-p6'/n)==d
    for n,d in json.loads((ROOT/'previous-p7-baseline.json').read_text())['files'].items():assert sha(ROOT.parent/'redesign-p7'/n)==d
    changed={'body.stl','overflow_drawer.stl','overflow_fit_body.stl'}
    unchanged=[n for n in m['exports'] if n not in changed]
    for n in unchanged:assert sha(ROOT/'exports'/n)==sha(ROOT.parent/'redesign-p5/exports'/n),('unexpected change outside overflow joint',n)
    files=set(reports+['README.md','evidence.py','render.py','slice_jobs.py','support_preview.py','printed-p3-baseline.json','previous-p4-baseline.json','previous-p5-baseline.json','previous-p6-baseline.json','previous-p7-baseline.json','requirements.txt','validation/prusaslicer-organic-diagnostic.json'])
    for j in docs['validation/slicer.json']['jobs']:
        if 'preview'in j.get('targeted_supports',{}):files.add(j['targeted_supports']['preview'])
    files.update(m['source_hashes']);files.update(str(p.relative_to(ROOT))for p in (ROOT/'print-settings').glob('*.ini'))
    files.update('exports/'+n for n in m['exports'])
    files.update('renders/'+v['file']for v in r['views'])
    for j in m['layouts']:files.update([j['file'],j['model_3mf']])
    report={'prototype':load()['prototype'],'status':'pass','printed_p3_preserved':True,'p4_preserved':True,'p5_preserved':True,'p6_preserved':True,'p7_preserved':True,'unchanged_p5_exports':unchanged,'p8_physical_tests':'NOT RUN','geometry_checks':'pass','drawer_downward_faces_steeper_than_45deg_above_first_layer':int(steep.sum()),'enclosure_checks':'pass','sliced_plates':len(docs['validation/slicer.json']['jobs']),'native_cad_views':len(r['views']),'brim_mm':0,'sha256':{n:sha(ROOT/n)for n in sorted(files)}}
    (ROOT/'validation/evidence.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Final P8 evidence: current sources, exports, 5 slicing audits, 15 native CAD views, and preserved P3/P4/P5/P6/P7 baselines match. README links exist.')
if __name__=='__main__':main()
