"""Bind final CAD, cropped samples, plate, profile and audited G-code."""
from build import *
import zipfile,xml.etree.ElementTree as ET
JOB=ROOT/'../print-jobs/2026-10-30'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 g=json.loads((ROOT/'validation/geometry.json').read_text());assert g['status']=='pass'
 for n,h in g['source_sha256'].items():assert sha(ROOT/n)==h,('stale geometry check',n)
 m=json.loads((ROOT/'manifest.json').read_text())
 assert m['config_sha256']==sha(ROOT/'config.json')
 for n,h in m['inputs'].items():assert sha(Path(n))==h,n
 for n,h in m['exports'].items():assert sha(ROOT/'exports'/n)==h,n
 layout=json.loads((ROOT/'layouts.json').read_text());model=ROOT/layout['model_3mf']
 assert sha(model)==layout['model_3mf_sha256']and layout['components']==4
 assert layout['support_enforcer_objects']==[4]
 with zipfile.ZipFile(model)as z:
  config=ET.fromstring(z.read('Metadata/Slic3r_PE_model.config'))
  assert len(config.findall('object'))==4
  for i,o in enumerate(config.findall('object'),1):
   values={x.get('key'):x.get('value')for x in o.findall('metadata')}
   assert values['support_material']==('1'if i==4 else'0')
   if i==3:assert values['bridge_angle']=='90'
 B=solid(read(ROOT/'exports/body.stl'));cy=C['overflow']['center_y'];center=m['sample_day_center_x']
 samples={'daily_receiver':cube([center-18.4,-.1,0],[center+18.4,120,25.4]),
          'overflow_receiver':cube([0,cy-26,0],[38,cy+26,35.01])}
 differences={}
 for name,crop in samples.items():
  actual=solid(read(ROOT/'exports'/f'{name}.stl'));expected=B^crop
  difference=abs((actual-expected).volume())+abs((expected-actual).volume())
  # The original crop plane is rounded when its STL is stored as float32.
  # Permit at most 0.005 mm^3 total symmetric difference, while separately
  # requiring the exact float32-rounded crop bounds.
  assert difference<.005,(name,difference)
  expected_bounds=np.asarray(expected.bounding_box(),dtype=np.float32).astype(float)
  assert np.allclose(actual.bounding_box(),expected_bounds,rtol=0,atol=1e-7),(name,actual.bounding_box(),expected_bounds)
  differences[name]=difference
 pf=json.loads((JOB/'preflight.json').read_text());assert pf['status']=='pass'
 assert sha(JOB/pf['file'])==pf['sha256']and sha(model)==pf['model_sha256']
 assert sha(ROOT/'print-settings/MK3S_PLA_FIT_NO_BRIM.ini')==pf['profile_sha256']
 for v in json.loads((ROOT/'renders/manifest.json').read_text()):assert sha(ROOT/'renders'/v['file'])==v['sha256']
 result=dict(status='pass',prototype=C['prototype'],receiver_symmetric_difference_from_actual_body_crops_mm3=differences,
  gcode_sha256=pf['sha256'],model_sha256=pf['model_sha256'],
  checked_files={n:sha(ROOT/n)for n in['config.json','build.py','overflow_shape.py','prepare.py','check_geometry.py','slice_fit.py','layouts.json','manifest.json','validation/geometry.json','README.md']},
  intended_material='PLA fit test; PETG force tuning remains pending',
  no_brim=True,no_skirt=True,no_raft=True,supports='Overflow receiver roof only',
  authorization='User confirmed PLA loaded and bed clear and requested this test print.')
 (ROOT/'validation/release.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Final source/mesh/plate/G-code evidence: pass.',flush=True)
if __name__=='__main__':main()
