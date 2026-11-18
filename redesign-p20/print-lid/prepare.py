"""Release the unchanged matching P8/P20 lid using the saved clear-PLA trial."""
from pathlib import Path
import hashlib
import json
import math
import os
import plistlib
import re
import shutil
import subprocess
import tempfile
import zipfile

import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
P20=ROOT.parent
PROJECT=P20.parent
P8=PROJECT/'redesign-p8'
EXE=Path('/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer')
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'p20-lid-mpl'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(tempfile.gettempdir())/'p20-lid-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def settings(s):
    return {k.strip():v.strip() for line in s.splitlines() if ' = ' in line and not line.startswith('#') for k,v in [line.removeprefix('; ').split(' = ',1)]}


def audit(g):
    cfg=settings('\n'.join(line for line in g.splitlines() if line.startswith('; ')))
    for k in ['brim_width','skirts','raft_layers','raft_first_layer_expansion','wipe_tower','wipe_tower_brim_width','support_material','support_material_auto','complete_objects']:
        assert cfg[k]=='0',(k,cfg[k])
    expected={'filament_type':'PLA','filament_vendor':'SUNLU','first_layer_temperature':'210','temperature':'210',
        'bed_temperature':'60','first_layer_bed_temperature':'60','layer_height':'0.3','first_layer_height':'0.3',
        'fill_density':'100%','fill_pattern':'alignedrectilinear','top_fill_pattern':'alignedrectilinear',
        'bottom_fill_pattern':'alignedrectilinear','extrusion_multiplier':'1','first_layer_speed':'15',
        'disable_fan_first_layers':'4','full_fan_speed_layer':'6','min_fan_speed':'30','max_fan_speed':'50',
        'nozzle_diameter':'0.4','perimeters':'3','max_print_speed':'20','first_layer_acceleration':'500'}
    for k,v in expected.items():assert cfg[k]==v,(k,cfg[k],v)
    for x in ['M104 S150','M190 S60','G4 S300','M109 S210','M221 S100','M862.3 P "MK3S"']:assert x in g,x
    assert g.index('M190 S60')<g.index('G4 S300')<g.index('M109 S210')<g.index('G28 W')<g.index('G80 ')
    assert ';TYPE:Skirt/Brim' not in g and ';TYPE:Support material' not in g
    assert not re.search(r'^M600\b',g,re.M)
    names=sorted(set(re.findall(r'^; printing object (.+)',g,re.M)))
    assert len(names)==1 and names[0].startswith('P20_MATCHING_LID_CLEAR_PLA'),names
    pos=dict(X=0.,Y=0.,Z=0.,E=0.);relative=False;kind='';feed=0.;fan=0.;width=.5
    points=[];view={};paths=[];maxflow=0.;purges=0;bead_lo=np.array([np.inf,np.inf]);bead_hi=-bead_lo
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        if line.startswith(';WIDTH:'):width=float(line[7:])
        body=line.split(';',1)[0].strip()
        if body=='M83':relative=True
        if body=='M82':relative=False
        if body=='M107':fan=0.
        if body.startswith('M106 '):fan=float(re.search(r'\bS([\d.]+)',body)[1])
        if body.startswith('G92 '):
            for k,v in re.findall(r'([XYZE])(-?\d*\.?\d+)',body):pos[k]=float(v)
            continue
        if not re.match(r'^G[01]\s',body):continue
        val={k:float(v) for k,v in re.findall(r'([XYZEF])(-?\d*\.?\d+)',body)};old=pos.copy()
        for k in pos:
            if k in val:pos[k]=pos[k]+val[k] if k=='E' and relative else val[k]
        if 'F' in val:feed=val['F']
        de=pos['E']-old['E'];dx=pos['X']-old['X'];dy=pos['Y']-old['Y'];length=math.hypot(dx,dy)
        if de<=0 or length<=1e-6 or not kind:continue
        if kind=='Custom':
            assert not points and old['Y']==-3 and pos['Y']==-3
            purges+=1;continue
        pair=np.array([[old[k] for k in 'XYZ'],[pos[k] for k in 'XYZ']]);points.extend(pair)
        bead_lo=np.minimum(bead_lo,pair[:,:2].min(axis=0)-width/2)
        bead_hi=np.maximum(bead_hi,pair[:,:2].max(axis=0)+width/2)
        maxflow=max(maxflow,de*math.pi*(1.75/2)**2/length*feed/60)
        if pos['Z']<=1.2001 and 'infill' in kind.lower() and length>100:
            z=round(pos['Z'],3);d=view.setdefault(z,{'directions':set(),'speeds':set(),'fans':set(),'length':0.,'segments':0})
            d['directions'].add(round(math.degrees(math.atan2(dy,dx))%180,2)%180)
            d['speeds'].add(round(feed/60,3));d['fans'].add(round(fan/255*100,2));d['length']+=length;d['segments']+=1
            if abs(z-.6)<.001:paths.append(pair[:,:2])
    bounds=np.array([np.min(points,axis=0),np.max(points,axis=0)])
    assert np.all(bounds[0]>=0) and np.all(bounds[1]<=[250,210,210]),bounds
    assert np.all(bead_lo>=0) and np.all(bead_hi<=[250,210]),(bead_lo,bead_hi)
    assert purges==2 and maxflow<4.1,(purges,maxflow)
    assert set(view)=={.3,.6,.9,1.2},view
    panel=[]
    for z,d in sorted(view.items()):
        assert d['fans']=={0} and d['directions']=={0} and max(d['speeds'])<=20.01 and d['length']>70000,(z,d)
        panel.append({'z_mm':z,'directions_degrees':sorted(d['directions']),'speed_mm_s':sorted(d['speeds']),'fan_percent':sorted(d['fans']),'long_infill_length_mm':round(d['length'],1),'long_infill_segments':d['segments']})
    fig,ax=plt.subplots(figsize=(7,6),layout='constrained')
    ax.add_collection(LineCollection(paths,colors='#5296b0',linewidths=.3))
    ax.plot([0,250,250,0,0],[0,0,210,210,0],color='#333')
    ax.set(xlim=(-2,252),ylim=(-2,212),aspect='equal',xlabel='Bed X (mm)',ylabel='Bed Y (mm)',title='Viewing panel: aligned solid fill at Z0.6')
    preview=ROOT/'validation/viewing-panel-toolpaths.png';fig.savefig(preview,dpi=150);plt.close(fig)
    return {'status':'pass','material':'SUNLU transparent PLA','object_count':1,'objects':names,'settings_verified':expected,
        'brim_mm':0,'supports':False,'bed_soak_seconds':300,'standby_nozzle_c':150,'nozzle_c':210,'bed_c':60,
        'nominal_firmware_flow_percent':100,'viewing_panel_layers':panel,'extrusion_bounds_mm':bounds.tolist(),
        'extruded_bead_xy_bounds_mm':[bead_lo.tolist(),bead_hi.tolist()],'max_model_flow_mm3_s':maxflow,
        'estimated_time':cfg['estimated printing time (normal mode)'],'filament_g':cfg['total filament used [g]'],
        'preview_sha256':sha(preview),'startup_purge_segments':purges}


def main():
    for name in ['validation','print-settings','slice-review']:(ROOT/name).mkdir(exist_ok=True)
    manifest=json.loads((P8/'manifest.json').read_text())
    source=P8/'exports/lid.stl';assert sha(source)==manifest['exports']['lid.stl']['sha256']
    jobs=json.loads((P8/'layouts.json').read_text());job=next(j for j in jobs if j['file']=='production-preview/03_lid_CLEAR_PLA.stl')
    model=P8/job['model_3mf'];plate=P8/job['file']
    assert sha(model)==job['model_3mf_sha256'] and sha(plate)==job['sha256']
    assert job['components']==1 and job['support_enforcers']==0
    mesh=trimesh.load_mesh(plate,process=True)
    assert mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1
    assert np.all(mesh.bounds[0]>=0) and np.all(mesh.bounds[1]<=[250,210,210])
    checks=json.loads((P20/'validation/geometry.json').read_text())
    assert checks['status']=='pass'
    for name,digest in checks['source_sha256'].items():assert sha(P20/name)==digest
    assert checks['checks']['assembly_and_withdrawal']['lid_overlap_mm3']<1e-5
    body=P20/'exports/body_PLA_REVIEW.stl'
    assert sha(body)==json.loads((P20/'manifest.json').read_text())['exports_sha256'][body.name]
    sources=[source,model,plate,body,P8/'manifest.json',P8/'layouts.json',P20/'validation/geometry.json',ROOT/'prepare.py']
    profile_source=P8/'print-settings/MK3S_SUNLU_CLEAR_PLA_NO_BRIM.ini';cfg=settings(profile_source.read_text());sources.append(profile_source)
    cfg.update(wipe_tower='0',wipe_tower_brim_width='0',raft_first_layer_expansion='0',first_layer_acceleration='500',
        notes='P20 matching full lid, SUNLU transparent PLA. Saved 0.3 mm / 100% aligned fill clarity trial. Fan off four window layers. 210 C nozzle / 60 C bed. Five minute bed soak at 150 C standby. No brim, skirt, raft, supports or wipe tower. Full-width 1.75 mm filament axle. Optical clarity remains a physical check.')
    old=r'M104 S[first_layer_temperature] ; set extruder temp\nM140 S[first_layer_bed_temperature] ; set bed temp\nM190 S[first_layer_bed_temperature] ; wait for bed temp\nM109 S[first_layer_temperature] ; wait for extruder temp'
    new=r'M104 S150 ; standby nozzle during bed soak\nM140 S[first_layer_bed_temperature] ; set bed temp\nM190 S[first_layer_bed_temperature] ; wait for bed temp\nM117 Bed heat soak 5 min\nG4 S300 ; allow steel sheet temperature to equalize\nM104 S[first_layer_temperature] ; set print nozzle temp\nM109 S[first_layer_temperature] ; wait for extruder temp'
    assert cfg['start_gcode'].count(old)==1;cfg['start_gcode']=cfg['start_gcode'].replace(old,new)
    profile=ROOT/'print-settings/MK3S_SUNLU_CLEAR_PLA_LID_NO_BRIM.ini'
    profile.write_text('# Matched P20 lid: saved clear PLA profile; five minute bed soak, gentle first layer.\n'+''.join(f'{k} = {v}\n' for k,v in sorted(cfg.items())))
    arranged=ROOT/'P20_MATCHING_LID_CLEAR_PLA_NO_BRIM.3mf'
    with zipfile.ZipFile(model) as z:entries={n:z.read(n) for n in z.namelist()}
    for name in ['3D/3dmodel.model','Metadata/Slic3r_PE_model.config']:
        entries[name]=entries[name].replace(b'part_01',b'P20_MATCHING_LID_CLEAR_PLA')
    with zipfile.ZipFile(arranged,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in entries.items():z.writestr(name,data)
    project=ROOT/'slice-review/P20_MATCHING_LID_CLEAR_PLA_NO_BRIM_MK3S.3mf';gcode=project.with_suffix('.gcode')
    export=subprocess.run([str(EXE),'--load',str(profile),'--export-3mf','--dont-arrange','--threads','1','--output',str(project),str(arranged)],capture_output=True,text=True)
    assert export.returncode==0,export.stderr
    raw=plistlib.loads((EXE.parents[1]/'Info.plist').read_bytes())['CFBundleShortVersionString'];version=re.search(r'\d+\.\d+\.\d+',raw)[0]
    with zipfile.ZipFile(project,'a',compression=zipfile.ZIP_DEFLATED) as z:
        assert 'Metadata/Slic3r_PE.config' not in z.namelist()
        z.writestr('Metadata/Slic3r_PE.config',f'; generated by PrusaSlicer {version}\n'+''.join('; '+line+'\n' for line in profile.read_text().splitlines() if ' = ' in line and not line.startswith('#')))
    run=subprocess.run([str(EXE),'--export-gcode','--dont-arrange','--threads','1','--output',str(gcode),str(project)],capture_output=True,text=True)
    log=export.stdout+export.stderr+run.stdout+run.stderr;(ROOT/'slice-review/slicer.log').write_text(log)
    warnings=[line for line in log.splitlines() if re.search(r'warning|error',line,re.I)]
    assert run.returncode==0 and not warnings,(run.returncode,warnings)
    report=audit(gcode.read_text())
    report.update(slicer_version=version,gcode=str(gcode),gcode_sha256=sha(gcode),project=str(project),project_sha256=sha(project),
        profile_sha256=sha(profile),source_sha256={str(p):sha(p) for p in sources},geometry_unchanged=True,
        arranged_bounds_mm=mesh.bounds.tolist(),nominal_p20_closed_lid_overlap_mm3=0.,
        filament_axle=manifest['filament_axle'],warnings=warnings,
        embedded_project_config_verified_by_slicing_without_external_profile=True,
        limitations='Clarity, plate surface, spool dryness, first-layer quality and physical hinge fit cannot be established by slicing.')
    (ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['status','estimated_time','filament_g','extrusion_bounds_mm','max_model_flow_mm3_s','viewing_panel_layers','gcode_sha256']},indent=2))


if __name__=='__main__':main()
