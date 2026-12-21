"""Prepare an adhesion revision of the exact P20 body, without changing fit."""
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
spec=importlib.util.spec_from_file_location('p20_body_source',P20/'build.py')
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
sys.path.insert(0,str(PROJECT/'redesign-p8'))
import layout_tools as layout
layout.ROOT=ROOT


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def config(path):
    return {k:v for line in Path(path).read_text().splitlines() if ' = ' in line and not line.startswith('#') for k,v in [line.split(' = ',1)]}


def main():
    for folder in ['validation','print-settings','slice-review']:(ROOT/folder).mkdir(exist_ok=True)
    manifest=json.loads((P20/'manifest.json').read_text())
    checked=json.loads((P20/'validation/geometry.json').read_text())
    assert checked['status']=='pass'
    for name,digest in checked['source_sha256'].items():assert sha(P20/name)==digest
    source=P20/'exports/body_PLA_REVIEW.stl'
    assert sha(source)==manifest['exports_sha256'][source.name]
    m=b.read(source)
    assert m.is_watertight and m.is_winding_consistent and len(m.split())==1
    shift=np.array([3.,4.75,0.])-m.bounds[0]
    m.apply_translation(shift)
    assert np.all(m.bounds[0]>=0) and np.all(m.bounds[1]<=[250,210,210])
    # Organic support is restricted to the original accessible overflow
    # cradle. The P20 roof clearance cut remains inside this same region.
    bounds=np.array([[-.1,134.4,.1],[63.0,173.6,21.7]])
    enforcer=trimesh.creation.box(bounds[1]-bounds[0])
    enforcer.apply_translation(bounds.mean(axis=0)+shift)
    path=ROOT/'P20_FULL_TRAY_BLACK_PLA_BRIM_65C.stl'
    job=layout.save_job(path,[m],{1:[enforcer]})
    model=path.with_suffix('.3mf')
    with zipfile.ZipFile(model) as z:entries={n:z.read(n) for n in z.namelist()}
    for name in ['3D/3dmodel.model','Metadata/Slic3r_PE_model.config']:
        entries[name]=entries[name].replace(b'part_01',b'P20_FULL_TRAY_PLA')
    with zipfile.ZipFile(model,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in entries.items():z.writestr(name,data)
    base=PROJECT/'redesign-p15/print-settings/MK3S_GENERIC_PLA_NO_BRIM.ini'
    supports=PROJECT/'redesign-p8/print-settings/MK3S_BLACK_PLA_DRAWER_BAY_SUPPORTS_NO_BRIM.ini'
    cfg=config(base);support_cfg=config(supports)
    cfg.update({k:v for k,v in support_cfg.items() if k.startswith('support_')})
    cfg.update(support_material='1',support_material_auto='0',support_material_style='organic',
        support_material_buildplate_only='1',support_material_contact_distance='0.2',
        support_material_bottom_contact_distance='0.2',raft_first_layer_expansion='0',
        brim_width='3',brim_separation='0',brim_type='outer_only',
        skirts='0',raft_layers='0',wipe_tower='0',wipe_tower_brim_width='0',
        first_layer_bed_temperature='65',bed_temperature='65',
        first_layer_speed='15',first_layer_infill_speed='15',first_layer_acceleration='500',
        disable_fan_first_layers='3',full_fan_speed_layer='6',
        perimeters='4',fill_density='15%',fill_pattern='gyroid',bridge_angle='90',
        filament_colour='#202020',notes='P20 full main tray, black PLA, adhesion revision requested November 14. 65 C bed throughout, 5 minute bed soak with nozzle at 150 C, 3 mm outer brim, 15 mm/s first layer at 500 mm/s^2, fan off first 3 layers and ramp to normal by layer 6. Original fit and targeted overflow supports preserved. No skirt, raft or wipe tower. Repair bed thermistor before printing.')
    # Keep the stock MK3S checks, homing, mesh levelling and purge. Heat the
    # bed before the soak, keeping the nozzle below PLA extrusion temperature
    # until just before printing to limit the extra ooze during this delay.
    start=cfg['start_gcode']
    old=r'M104 S[first_layer_temperature] ; set extruder temp\nM140 S[first_layer_bed_temperature] ; set bed temp\nM190 S[first_layer_bed_temperature] ; wait for bed temp\nM109 S[first_layer_temperature] ; wait for extruder temp'
    new=r'M104 S150 ; standby nozzle during bed soak\nM140 S[first_layer_bed_temperature] ; set bed temp\nM190 S[first_layer_bed_temperature] ; wait for bed temp\nM117 Bed heat soak 5 min\nG4 S300 ; allow steel sheet temperature to equalize\nM104 S[first_layer_temperature] ; set print nozzle temp\nM109 S[first_layer_temperature] ; wait for extruder temp'
    assert start.count(old)==1
    cfg['start_gcode']=start.replace(old,new)
    profile=ROOT/'print-settings/MK3S_BLACK_PLA_TARGETED_SUPPORTS_BRIM_65C.ini'
    profile.write_text('# P20 body: adhesion trial, user-authorized brim; same validated body and overflow supports.\n'+''.join(f'{k} = {v}\n' for k,v in sorted(cfg.items())))
    job.update(status='pass',material='PLA',labels=['P20_FULL_TRAY_PLA'],
        brim_mm=3,bed_c=65,bed_soak_seconds=300,geometry_unchanged=True,
        geometry_source_sha256=sha(source),
        model_3mf_sha256=sha(model),assembly_to_bed_translation_mm=shift.tolist(),
        support_roles=['open_cradle'],source_sha256={str(p.resolve()):sha(p) for p in [source,base,supports,P20/'validation/geometry.json',ROOT/'prepare.py']},
        profile=str(profile.relative_to(ROOT)),profile_sha256=sha(profile))
    (ROOT/'layout.json').write_text(json.dumps(job,indent=2)+'\n')
    print('Full P20 tray arranged: 65 C bed, 3 mm outer brim, slower first layer; geometry unchanged.',flush=True)


if __name__=='__main__':main()
