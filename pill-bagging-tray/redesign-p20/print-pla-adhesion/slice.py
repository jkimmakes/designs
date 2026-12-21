"""Slice the adhesion revision; audit bead bounds, brim, cooling and supports."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
import plistlib
import re
import subprocess
import tempfile
import zipfile

import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
P20=ROOT.parent
PROJECT=P20.parent
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'p20-print-mpl'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(tempfile.gettempdir())/'p20-print-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def diagnostics(log):
    # The installed release's known noncritical cache fallback was reviewed
    # against its source in P8. No other warning/error is suppressed.
    review=PROJECT/'redesign-p8/validation/prusaslicer-organic-diagnostic.json'
    assert sha(review)=='0263087cea5a29bbdb4deddb2f74b9e3c59a1390a094b38270b65b28e3875afd'
    allowed=[
        'Had to calculate Placeable Areas at radius 0 and layer 0, but precalculate was called. Performance may suffer!',
        'Error: Not precalculated Placeable areas requested, radius 0, layer 0, critical: 0']
    known=[];bad=[]
    for line in log.splitlines():
        if not re.search(r'warning|error',line,re.I):continue
        if any(line.endswith(s) for s in allowed):known.append(line)
        else:bad.append(line)
    return bad,{'count':len(known),'category':'Reviewed noncritical radius-0 cache fallback',
        'review_sha256':sha(review),'messages':sorted(set(known))}


def audit(g,job):
    cfg={k.strip():v.strip() for line in g.splitlines() if line.startswith('; ') and ' = ' in line for k,v in [line[2:].split(' = ',1)]}
    for k in ['skirts','raft_layers','raft_first_layer_expansion','wipe_tower','wipe_tower_brim_width','complete_objects','support_material_auto']:
        assert cfg[k]=='0',(k,cfg[k])
    assert cfg['filament_type']=='PLA' and cfg['filament_max_volumetric_speed']=='15'
    assert cfg['first_layer_temperature']=='215' and cfg['temperature']=='210'
    assert cfg['bed_temperature']=='65' and cfg['first_layer_bed_temperature']=='65'
    assert cfg['brim_width']=='3' and cfg['brim_type']=='outer_only' and cfg['brim_separation']=='0'
    assert cfg['first_layer_speed']=='15' and cfg['first_layer_infill_speed']=='15'
    assert cfg['first_layer_acceleration']=='500'
    assert cfg['disable_fan_first_layers']=='3' and cfg['full_fan_speed_layer']=='6'
    assert cfg['min_fan_speed']=='100' and cfg['max_fan_speed']=='100' and cfg['bridge_fan_speed']=='100'
    assert cfg['perimeters']=='4' and cfg['layer_height']=='0.2' and cfg['nozzle_diameter']=='0.4'
    assert cfg['support_material']=='1' and cfg['support_material_style']=='organic' and cfg['support_material_buildplate_only']=='1'
    assert ';TYPE:Skirt/Brim' in g
    assert 'M862.3 P "MK3S"' in g and not re.search(r'^M600\b',g,re.M)
    for t in ['M104 S150','M104 S215','M109 S215','M140 S65','M190 S65','G4 S300']:assert t in g,t
    assert g.index('M104 S150')<g.index('M190 S65')<g.index('G4 S300')<g.index('M109 S215')<g.index('G28 W')<g.index('G80 ')
    names=sorted(set(re.findall(r'^; printing object (.+)',g,re.M)))
    assert len(names)==1 and names[0].startswith('P20_FULL_TRAY_PLA'),names
    pos=dict(X=0.,Y=0.,Z=0.,E=0.);rel=False;kind='';feed=0.;points=[];support=[];maxflow=0.;purges=0
    width=.45;bead_min=np.array([np.inf,np.inf]);bead_max=-bead_min
    first_paths=[];brim=[];first_speed=[];fan=0;layer=0;layer_fans={}
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        if line.startswith(';WIDTH:'):width=float(line[7:])
        if line==';LAYER_CHANGE':layer+=1
        body=line.split(';',1)[0].strip()
        if body=='M107':fan=0
        if body.startswith('M106 '):fan=float(re.search(r'\bS([\d.]+)',body)[1])
        if body=='M83':rel=True
        if body=='M82':rel=False
        if body.startswith('G92 '):
            for k,v in re.findall(r'([XYZE])(-?\d*\.?\d+)',body):pos[k]=float(v)
            continue
        if not re.match(r'^G[01]\s',body):continue
        values={k:float(v) for k,v in re.findall(r'([XYZEF])(-?\d*\.?\d+)',body)};before=pos.copy()
        for k in pos:
            if k in values:pos[k]=pos[k]+values[k] if k=='E' and rel else values[k]
        if 'F' in values:feed=values['F']
        de=pos['E']-before['E'];length=math.hypot(pos['X']-before['X'],pos['Y']-before['Y'])
        if de<=0 or length<=1e-6 or not kind:continue
        if kind=='Custom':
            assert not points and before['Y']==-3 and pos['Y']==-3 and abs(pos['Z']-.2)<.001
            purges+=1;continue
        pair=np.array([[before[k] for k in 'XYZ'],[pos[k] for k in 'XYZ']])
        points.extend(pair)
        bead_min=np.minimum(bead_min,pair[:,:2].min(axis=0)-width/2)
        bead_max=np.maximum(bead_max,pair[:,:2].max(axis=0)+width/2)
        layer_fans.setdefault(layer,set()).add(fan)
        if abs(pos['Z']-.2)<.001:
            first_paths.append((pair[:,:2],kind))
            first_speed.append(feed/60)
        if kind=='Skirt/Brim':
            assert abs(pos['Z']-.2)<.001
            brim.append(pair[:,:2])
        if 'support material' in kind.lower():support.append(pair)
        maxflow=max(maxflow,de*math.pi*(1.75/2)**2/length*feed/60)
    p=np.array(points);bounds=np.array([p.min(axis=0),p.max(axis=0)])
    assert np.all(bounds[0]>=0) and np.all(bounds[1]<=[250,210,210]),bounds
    assert np.all(bead_min>=0) and np.all(bead_max<=[250,210]),(bead_min,bead_max)
    assert len(brim)>100 and max(first_speed)<=15.01
    for layer in [1,2,3]:assert layer_fans[layer]=={0},(layer,layer_fans[layer])
    assert max(layer_fans[4])<max(layer_fans[5])<max(layer_fans[6])==255
    # Prove actual brim lines run along the full lifted front edge and both
    # lower corners, rather than only surrounding the support roots.
    front=[pair for pair in brim if pair[:,1].max()<4.75 and abs(pair[1,0]-pair[0,0])>200]
    assert len(front)>=5,len(front)
    bp=np.array(brim)
    assert bp[:,:,0].min()<1 and bp[:,:,0].max()>249
    assert maxflow<15.1,maxflow
    assert len(support)>50,'Targeted roof supports missing'
    s=np.array(support);lo,hi=np.array(job['support_enforcer_bounds'][0])
    for x,y,z in s.reshape(-1,3):
        reach=max(0,hi[2]-z)*math.tan(math.radians(25))+3
        assert lo[0]-reach<=x<=hi[0]+reach and lo[1]-reach<=y<=hi[1]+reach and 0<=z<=hi[2]+.05,(x,y,z)
    shift=np.array(job['assembly_to_bed_translation_mm'])
    local=s-shift
    # Sample the real underside, including the P20 cove cut, instead of
    # assuming the old rectangular roof and old catch are still present.
    model=trimesh.load_mesh(P20/'exports/body_PLA_REVIEW.stl',process=True)
    spec=importlib.util.spec_from_file_location('p20_support_rays',PROJECT/'redesign-p8/axis_rays.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    rays=mod.AxisRays(model,2,(0,24))
    coverage=[]
    for x in np.linspace(12,61,18):
        for y in np.linspace(142,166,9):
            levels=rays.levels(x,y)
            # Pick the first underside over the open region. Surface
            # heights at braces/rails are excluded by the >18 mm filter.
            bottoms=[float(z) for z in levels if 18<z<22]
            if not bottoms:continue
            roof=min(bottoms)
            near=local[(local[:,:,2].mean(axis=1)>roof-.85)&(local[:,:,2].mean(axis=1)<roof-.05)]
            assert len(near)>5,(x,y,roof)
            a=near[:,0,:2];v=near[:,1,:2]-a
            t=np.clip(((np.array([x,y])-a)*v).sum(axis=1)/np.maximum((v*v).sum(axis=1),1e-12),0,1)
            gap=float(np.linalg.norm(np.array([x,y])-a-t[:,None]*v,axis=1).min())
            assert gap<2.1,(x,y,roof,gap)
            coverage.append(gap)
    assert len(coverage)>100
    roots=local[local[:,:,2].mean(axis=1)<.3]
    assert len(roots)>10
    # A vertical ray through a support-root midpoint must pass through
    # empty bed space in the actual P20 body, including its added braces.
    foot=mod.AxisRays(model,2,(0,.21))
    for x,y in roots[:,:,:2].mean(axis=1):assert len(foot.levels(x,y))==0,(x,y)
    fig,axes=plt.subplots(1,2,figsize=(12,4.5),layout='constrained')
    sec=trimesh.intersections.mesh_plane(model,[0,1,0],[0,154,0])
    sec=sec[(sec[:,:,0].min(axis=1)<67)&(sec[:,:,0].max(axis=1)>-2)]
    axes[0].add_collection(LineCollection(sec[:,:,[0,2]],colors='#22252a',linewidths=2))
    mid=local[np.abs(local[:,:,1].mean(axis=1)-154)<1.2]
    axes[0].add_collection(LineCollection(mid[:,:,[0,2]],colors='#299ac6',linewidths=.5))
    axes[0].set(xlim=(-3,67),ylim=(-.5,27),xlabel='Distance into case (mm)',ylabel='Height (mm)',title='Actual roof and tree-support paths')
    bottom=trimesh.intersections.mesh_plane(model,[0,0,1],[0,0,.2])
    bottom=bottom[(bottom[:,:,0].max(axis=1)<68)&(np.abs(bottom[:,:,1]-154).min(axis=1)<26)]
    axes[1].add_collection(LineCollection(bottom[:,:,:2]-[0,154],colors='#22252a',linewidths=2))
    axes[1].add_collection(LineCollection(roots[:,:,:2]-[0,154],colors='#299ac6',linewidths=.5))
    axes[1].set(xlim=(-3,67),ylim=(-26,26),xlabel='Distance into case (mm)',ylabel='Across drawer bay (mm)',title='Bed roots through the open cradle')
    for ax in axes:ax.set_aspect('equal');ax.grid(alpha=.15)
    preview=ROOT/'validation/overflow-support-paths.png'
    fig.savefig(preview,dpi=150);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(12,5),layout='constrained')
    ordinary=[pair for pair,kind in first_paths if kind!='Skirt/Brim']
    for ax in axes:
        ax.add_collection(LineCollection(ordinary,colors='#53585f',linewidths=.3))
        ax.add_collection(LineCollection(brim,colors='#e09825',linewidths=.7))
        ax.set_aspect('equal');ax.grid(alpha=.15)
    axes[0].plot([0,250,250,0,0],[0,0,210,210,0],color='#147998')
    axes[0].set(xlim=(-1,251),ylim=(-1,211),xlabel='Bed X (mm)',ylabel='Bed Y (mm)',title='First-layer paths: orange outer brim')
    axes[1].set(xlim=(-.5,250.5),ylim=(0,12),xlabel='Bed X (mm)',ylabel='Bed Y (mm)',title='Full front edge and both corners')
    first_preview=ROOT/'validation/first-layer-brim.png'
    fig.savefig(first_preview,dpi=170);plt.close(fig)
    return {'status':'pass','material':'PLA','object_count':1,'objects':names,
        'estimated_time':cfg.get('estimated printing time (normal mode)'),
        'filament_g':cfg.get('total filament used [g]'),'extrusion_bounds_mm':bounds.tolist(),
        'max_flow_mm3_s':maxflow,'startup_purge_segments':purges,'perimeters':4,
        'nozzle_first_later_c':[215,210],'bed_c':65,'brim_mm':3,'brim_separation_mm':0,
        'brim_type':'outer_only','skirts':0,'raft_layers':0,'bed_soak_seconds':300,
        'standby_nozzle_c':150,'first_layer_speed_mm_s':max(first_speed),
        'first_layer_acceleration_mm_s2':500,'disable_fan_first_layers':3,'full_fan_speed_layer':6,
        'actual_fan_pwm_first_six_layers':{str(k):sorted(v) for k,v in layer_fans.items() if k<=6},
        'extruded_bead_xy_bounds_mm':[bead_min.tolist(),bead_max.tolist()],
        'brim_segments':len(brim),'full_front_edge_brim_passes':len(front),
        'first_layer_preview_sha256':sha(first_preview),
        'supports':'Targeted bed-grown organic supports under overflow cradle only',
        'roof_coverage_samples':len(coverage),'max_roof_to_support_distance_mm':max(coverage),
        'support_root_segments':len(roots),'support_roots_clear_of_actual_body':True,
        'support_preview_sha256':sha(preview)}


def main():
    job=json.loads((ROOT/'layout.json').read_text());assert job['status']=='pass'
    for name,digest in job['source_sha256'].items():assert sha(name)==digest
    model=ROOT/job['model_3mf'];assert sha(model)==job['model_3mf_sha256']
    profile=ROOT/job['profile'];assert sha(profile)==job['profile_sha256']
    project=ROOT/'slice-review/P20_FULL_TRAY_BLACK_PLA_BRIM_65C_MK3S.3mf'
    gcode=project.with_suffix('.gcode')
    export=subprocess.run([EXE,'--load',str(profile),'--export-3mf','--dont-arrange','--threads','1','--output',str(project),str(model)],capture_output=True,text=True)
    assert export.returncode==0,export.stderr
    raw_version=plistlib.loads((Path(EXE).parents[1]/'Info.plist').read_bytes())['CFBundleShortVersionString']
    version=re.search(r'\d+\.\d+\.\d+',raw_version)[0]
    embedded=f'; generated by PrusaSlicer {version}\n'+''.join('; '+line+'\n' for line in profile.read_text().splitlines() if ' = ' in line and not line.startswith('#'))
    with zipfile.ZipFile(project,'a',compression=zipfile.ZIP_DEFLATED) as z:
        assert 'Metadata/Slic3r_PE.config' not in z.namelist()
        z.writestr('Metadata/Slic3r_PE.config',embedded)
    run=subprocess.run([EXE,'--export-gcode','--dont-arrange','--threads','1','--output',str(gcode),str(project)],capture_output=True,text=True)
    log=export.stdout+export.stderr+run.stdout+run.stderr
    (ROOT/'slice-review/slicer.log').write_text(log)
    bad,cache=diagnostics(log)
    assert run.returncode==0 and not bad,(run.returncode,bad)
    report=audit(gcode.read_text(),job)
    assert gcode.read_text().splitlines()[0].startswith(f'; generated by PrusaSlicer {version} ')
    report.update(gcode=str(gcode),gcode_sha256=sha(gcode),project_sha256=sha(project),
        slicer_version=version,slicer_executable_sha256=sha(EXE),
        input_model_sha256=sha(model),profile_sha256=sha(profile),
        noncritical_cache_diagnostics=cache,
        embedded_project_config_verified_by_slicing_without_external_profile=True)
    (ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':main()
