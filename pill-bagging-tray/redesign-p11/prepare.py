"""Two PETG-only plates: small retention sliders first, full scoops second."""
import sys,json,zipfile
import numpy as np
from build import *
sys.path.insert(0,str(ROOT/'../redesign-p8'))
import layout_tools as layout
layout.ROOT=ROOT

def normalized(m,xy):
    m=m.copy();m.apply_translation(-m.bounds[0]);m.apply_translation([*xy,0]);return m

def names(path,labels):
    # Give the imported objects explicit material names in both 3MF files.
    with zipfile.ZipFile(path)as z:entries={n:z.read(n)for n in z.namelist()}
    for i,label in enumerate(labels,1):
        for entry in ['3D/3dmodel.model','Metadata/Slic3r_PE_model.config']:
            entries[entry]=entries[entry].replace(f'part_{i:02}'.encode(),label.encode())
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED)as z:
        for n,data in entries.items():
            info=zipfile.ZipInfo(n,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)

def main():
    jobs=[]
    full=[read(ROOT/'exports/daily_scoop_PETG.stl'),read(ROOT/'exports/overflow_drawer_PETG.stl')]
    short=[]
    for family,m in zip(['daily','overflow'],full):
        # Exact crops of the actual final moving part preserve both spring
        # roots, bumps, stop shoulders, and sliding surfaces in this region.
        # The roof is at least 3.2 mm thick at the running outside face.
        cut=solid(m)^cube([-.1,-30,-.1],[36,30,10.5])
        short.append(save(cut,family+'_retention_slider_PETG'))
    for stem,parts in [('01_SMALL_retention_sliders_PETG_NO_BRIM',short),('02_FULL_daily_and_overflow_PETG_NO_BRIM',full)]:
        placed=[normalized(parts[0],[8,8]),normalized(parts[1],[8,55])]
        for m in placed:assert np.all(m.bounds[0]>=0)and np.all(m.bounds[1]<=[250,210,210])
        assert placed[1].bounds[0,1]-placed[0].bounds[1,1]>3
        path=ROOT/'fit-prints'/f'{stem}.stl'
        job=layout.save_job(path,placed)
        labels=[('daily_'if i==0 else'overflow_')+('retention_slider_'if stem.startswith('01')else'scoop_')+'PETG'for i in range(2)]
        names(path.with_suffix('.3mf'),labels)
        job['material']='PETG';job['receiver_parts_included']=False;job['support_material']=False
        job['model_3mf_sha256']=hashlib.sha256(path.with_suffix('.3mf').read_bytes()).hexdigest()
        job['labels']=labels;job['source_parts_sha256']=[hashlib.sha256((ROOT/'exports'/f'{n}.stl').read_bytes()).hexdigest()for n in (
          ['daily_retention_slider_PETG','overflow_retention_slider_PETG']if stem.startswith('01')else['daily_scoop_PETG','overflow_drawer_PETG'])]
        jobs.append(job)
    (ROOT/'layouts.json').write_text(json.dumps(jobs,indent=2)+'\n')
    (ROOT/'inspection.scad').write_text('''// Exact mesh views. Closed springs use the explicit preloaded inspection mesh.
scene=is_undef(scene)?"closed_overflow":scene;
module daily(){translate([122,0,6.3])rotate([0,0,90])import("exports/daily_closed_pose_INSPECTION.stl");}
module overflow(){translate([0,154,3.4])import("exports/overflow_closed_pose_INSPECTION.stl");}
if(scene=="closed_daily"){color([.36,.37,.38])import("../redesign-p9/exports/daily_receiver.stl");color([.12,.12,.13])daily();}
if(scene=="closed_overflow"){color([.36,.37,.38])import("../redesign-p9/exports/overflow_receiver.stl");color([.12,.12,.13])overflow();}
if(scene=="overflow_removed")color([.12,.12,.13])import("exports/overflow_drawer_PETG.stl");
if(scene=="spring_detail"){
 color([.22,.23,.24])intersection(){import("exports/daily_rigid.stl");translate([7,9,-1])cube([29,10,9.5]);}
 color([.85,.55,.15])intersection(){difference(){import("exports/daily_spring_inspection.stl");import("exports/daily_rigid.stl");}translate([7,9,-1])cube([29,10,10]);}
}
if(scene=="test_plate")color([.12,.12,.13])import("fit-prints/01_SMALL_retention_sliders_PETG_NO_BRIM.stl");
''')
    print('Two separate PETG-only test/complete-part plates; no receiver reprints.',flush=True)

if __name__=='__main__':main()
