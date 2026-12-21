"""Tie the printable PETG files to geometry, material, slicing and render checks."""
import json,hashlib,zipfile
from build import ROOT

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    geometry=json.loads((ROOT/'validation/geometry.json').read_text());assert geometry['status']=='pass'
    for n,d in geometry['source_sha256'].items():assert sha(ROOT/n)==d,('stale geometry source',n)
    manifest=json.loads((ROOT/'manifest.json').read_text())
    for p,d in manifest['inputs_sha256'].items():assert sha(__import__('pathlib').Path(p))==d,('changed baseline',p)
    for n,d in manifest['exports_sha256'].items():assert sha(ROOT/'exports'/n)==d,('changed export',n)
    sliced=json.loads((ROOT/'validation/slicer.json').read_text());assert sliced['status']=='pass'
    assert sliced['embedded_project_config_verified_by_slicing_without_external_profile']
    assert sliced['source_sha256']==sha(ROOT/'slice_review.py')
    assert sliced['profile_sha256']==sha(ROOT/'print-settings/MK3S_GENERIC_PETG_NO_BRIM.ini')
    jobs=json.loads((ROOT/'layouts.json').read_text())
    for j,s in zip(jobs,sliced['jobs']):
        assert sha(ROOT/j['model_3mf'])==j['model_3mf_sha256']==s['input_model_sha256']
        assert sha(ROOT/s['file'])==s['project_sha256']and sha(ROOT/s['gcode'])==s['gcode_sha256']
        assert s['material']=='PETG'and s['brim_mm']==0 and not s['supports']
        with zipfile.ZipFile(ROOT/s['file'])as z:
            assert z.namelist().count('Metadata/Slic3r_PE.config')==1
            cfg=z.read('Metadata/Slic3r_PE.config').decode()
            for line in ['; filament_type = PETG','; brim_width = 0','; skirts = 0','; support_material = 0','; temperature = 240']:
                assert line+'\n'in cfg,line
    views=json.loads((ROOT/'renders/manifest.json').read_text())
    for v in views['views']:assert sha(ROOT/'renders'/v['file'])==v['sha256']
    files=['config.json','build.py','prepare.py','check_geometry.py','slice_review.py','render.py','evidence.py','README.md','manifest.json','layouts.json','inspection.scad',
      'validation/geometry.json','validation/slicer.json','renders/manifest.json','print-settings/MK3S_GENERIC_PETG_NO_BRIM.ini']
    files += [str(p.relative_to(ROOT))for p in (ROOT/'exports').glob('*.stl')]
    files += [s[k]for s in sliced['jobs']for k in ['file','gcode']]
    out={'status':'pass','scope':'Unprinted PETG prototype, local artifacts only. No upload or printer start.',
      'material_assignment':{'moving_parts':'PETG','receivers':'existing PLA'},'receiver_geometry_unchanged':True,
      'integral_springs':True,'brim_mm':0,'supports':False,'geometry_checks':'pass','slice_checks':'pass',
      'embedded_material_settings_verified':True,'physical_force_and_durability':'NOT TESTED','views_inspected':len(views['views']),
      'sha256':{n:sha(ROOT/n)for n in files}}
    (ROOT/'validation/release.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Release evidence passed: PETG-only prototype test files, existing PLA cases, no brim/supports; nothing started.',flush=True)

if __name__=='__main__':main()
