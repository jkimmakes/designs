"""Prepare seven full P20 daily scoops and the full overflow drawer in PETG."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import zipfile

import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
P20=ROOT.parent
PROJECT=P20.parent
sys.path.insert(0,str(P20))
spec=importlib.util.spec_from_file_location('p20_geometry',P20/'build.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
sys.path.insert(0,str(PROJECT/'redesign-p8'))
import layout_tools as layout
layout.ROOT=ROOT


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(a,path):
    q=a.to_mesh()
    m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=True)
    m=b.previous.conform(m)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1,path
    m.export(path)
    return b.read(path)


def main():
    manifest=json.loads((P20/'manifest.json').read_text())
    checks=json.loads((P20/'validation/geometry.json').read_text())
    assert checks['status']=='pass'
    for name,digest in checks['source_sha256'].items():assert sha(P20/name)==digest
    for name in ['daily_scoop_PETG_REVIEW.stl','overflow_drawer_PETG_REVIEW.stl']:
        assert sha(P20/'exports'/name)==manifest['exports_sha256'][name]
    for name in ['parts','validation','print-settings','slice-review']:(ROOT/name).mkdir(exist_ok=True)
    day=b.solid(b.read(P20/'exports/daily_scoop_PETG_REVIEW.stl'))
    # Change the engraved digit only. The spring roots and stops extend
    # into the front grip, so replacing the entire grip would be wrong.
    label=b.cube([0,-4.5,14.5],[10,4.5,17])
    original=b.solid(b.read(PROJECT/'redesign-p8/exports/day_04.stl')).rotate([0,0,-90])
    assert abs(((day^label)-(original^label)).volume())+abs(((original^label)-(day^label)).volume())<1e-6
    parts=[];names=[];sources={};label_errors=[]
    for i in range(1,8):
        source=PROJECT/'redesign-p8/exports'/f'day_{i:02}.stl'
        original_i=b.solid(b.read(source)).rotate([0,0,-90])
        part=(day-label)+(original_i^label)
        name=f'day_{i:02}_FULL_PETG'
        m=save(part,ROOT/'parts'/f'{name}.stl')
        actual=b.solid(m)
        delta=(actual-day)+(day-actual)
        outside=abs((delta-label).volume())
        assert outside<1e-4,(name,outside)
        label_errors.append(outside)
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))
        m=layout.place(m,10+((i-1)%4)*40,10+((i-1)//4)*96)
        parts.append(m);names.append(name);sources[str(source.resolve())]=sha(source)
    source=P20/'exports/overflow_drawer_PETG_REVIEW.stl'
    m=b.read(source)
    assert m.is_watertight and m.is_winding_consistent and len(m.split())==1
    m.export(ROOT/'parts/overflow_FULL_PETG.stl')
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,0,1]))
    parts.append(layout.place(m,185,40));names.append('overflow_FULL_PETG')
    for m in parts:assert np.all(m.bounds[0]>=0) and np.all(m.bounds[1]<=[250,210,210])
    gaps=[]
    for i,a in enumerate(parts):
        for j,other in enumerate(parts[:i]):
            # AABB separation is conservative for these arranged shapes.
            distance=np.maximum(np.maximum(a.bounds[0]-other.bounds[1],other.bounds[0]-a.bounds[1]),0)
            gap=float(np.linalg.norm(distance[:2]));assert gap>=3,(i,j,gap)
            gaps.append(gap)
    path=ROOT/'P20_7_SCOOPS_AND_OVERFLOW_PETG_NO_BRIM.stl'
    job=layout.save_job(path,parts)
    model=path.with_suffix('.3mf')
    with zipfile.ZipFile(model) as z:entries={n:z.read(n) for n in z.namelist()}
    for filename in ['3D/3dmodel.model','Metadata/Slic3r_PE_model.config']:
        for i,name in enumerate(names,1):entries[filename]=entries[filename].replace(f'part_{i:02}'.encode(),name.encode())
    with zipfile.ZipFile(model,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for n,data in entries.items():z.writestr(n,data)
    source_settings=PROJECT/'redesign-p15/print-settings/MK3S_GENERIC_PETG_NO_BRIM.ini'
    settings=source_settings.read_text()
    settings='\n'.join(line for line in settings.splitlines() if not line.startswith('notes = '))+'\n'
    settings+='notes = P20 PETG ONLY. Seven full numbered daily scoops and one full overflow drawer. No PLA receiver, brim, skirt, raft, supports or wipe tower.\n'
    settings=settings.replace('complete_objects = 1','complete_objects = 0')
    (ROOT/'print-settings/MK3S_GENERIC_PETG_NO_BRIM.ini').write_text(settings)
    sources.update({str((P20/'exports'/n).resolve()):sha(P20/'exports'/n) for n in ['daily_scoop_PETG_REVIEW.stl','overflow_drawer_PETG_REVIEW.stl']})
    sources[str(source_settings.resolve())]=sha(source_settings)
    job.update(material='PETG',labels=names,minimum_AABB_spacing_mm=min(gaps),
        model_3mf_sha256=sha(model),source_sha256=sources,
        maximum_change_outside_engraved_label_mm3=max(label_errors),
        source_script_sha256=sha(ROOT/'prepare.py'),status='pass')
    (ROOT/'layout.json').write_text(json.dumps(job,indent=2)+'\n')
    print('Eight full PETG parts arranged; 7 numbered daily scoops plus overflow. No brim.',flush=True)


if __name__=='__main__':main()
