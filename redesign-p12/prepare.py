"""Arrange only the two PLA receivers for the currently loaded material."""
import sys,json,zipfile
from build import *
sys.path.insert(0,str(ROOT/'../redesign-p8'))
import layout_tools as layout
layout.ROOT=ROOT

def main():
    parts=[]
    for name,xy in [('daily_receiver_PLA',[8,8]),('overflow_receiver_PLA',[65,8])]:
        m=read(ROOT/'exports'/f'{name}.stl');m.apply_translation(-m.bounds[0]);m.apply_translation([*xy,0]);parts.append(m)
        assert np.all(m.bounds[0]>=0)and np.all(m.bounds[1]<=[250,210,210])
    path=ROOT/'fit-prints/01_P12_RECEIVERS_ONLY_PLA_NO_BRIM.stl'
    job=layout.save_job(path,parts)
    model=path.with_suffix('.3mf')
    with zipfile.ZipFile(model)as z:entries={n:z.read(n)for n in z.namelist()}
    for i,name in enumerate(['daily_receiver_PLA','overflow_receiver_PLA'],1):
        for n in ['3D/3dmodel.model','Metadata/Slic3r_PE_model.config']:
            entries[n]=entries[n].replace(f'part_{i:02}'.encode(),name.encode())
    with zipfile.ZipFile(model,'w',compression=zipfile.ZIP_DEFLATED)as z:
        for n,data in entries.items():
            info=zipfile.ZipInfo(n,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    job.update(material='PLA',labels=['daily_receiver_PLA','overflow_receiver_PLA'],
      model_3mf_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),scope='Receiver-only print. No moving or PETG parts in this job.')
    (ROOT/'layouts.json').write_text(json.dumps([job],indent=2)+'\n')
    (ROOT/'inspection.scad').write_text('''scene=is_undef(scene)?"plate":scene;
if(scene=="plate")color([.16,.16,.17])import("fit-prints/01_P12_RECEIVERS_ONLY_PLA_NO_BRIM.stl");
if(scene=="daily"){
 color([.4,.41,.42])import("exports/daily_receiver_PLA.stl");
 color([.13,.13,.14])import("exports/daily_slider_PETG.stl");
}
if(scene=="overflow"){
 color([.4,.41,.42])import("exports/overflow_receiver_PLA.stl");
 color([.13,.13,.14])import("exports/overflow_slider_PETG.stl");
}
if(scene=="window")color([.22,.23,.24])import("exports/daily_receiver_PLA.stl");
''')
    print('Two PLA receivers only. Matching PETG parts are excluded.',flush=True)

if __name__=='__main__':main()
