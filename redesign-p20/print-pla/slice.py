"""Slice the P20 full PLA tray and audit actual extrusion/support paths."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import os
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
    for k in ['brim_width','skirts','raft_layers','raft_first_layer_expansion','wipe_tower','wipe_tower_brim_width','complete_objects','support_material_auto']:
        assert cfg[k]=='0',(k,cfg[k])
    assert cfg['filament_type']=='PLA' and cfg['filament_max_volumetric_speed']=='15'
    assert cfg['first_layer_temperature']=='215' and cfg['temperature']=='210'
    assert cfg['bed_temperature']=='60' and cfg['first_layer_bed_temperature']=='60'
    assert cfg['perimeters']=='4' and cfg['layer_height']=='0.2' and cfg['nozzle_diameter']=='0.4'
    assert cfg['support_material']=='1' and cfg['support_material_style']=='organic' and cfg['support_material_buildplate_only']=='1'
    assert ';TYPE:Skirt/Brim' not in g
    assert 'M862.3 P "MK3S"' in g and not re.search(r'^M600\b',g,re.M)
    for t in ['M104 S215','M109 S215','M140 S60','M190 S60']:assert t in g,t
    names=sorted(set(re.findall(r'^; printing object (.+)',g,re.M)))
    assert len(names)==1 and names[0].startswith('P20_FULL_TRAY_PLA'),names
    pos=dict(X=0.,Y=0.,Z=0.,E=0.);rel=False;kind='';feed=0.;points=[];support=[];maxflow=0.;purges=0
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        body=line.split(';',1)[0].strip()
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
        if 'support material' in kind.lower():support.append(pair)
        maxflow=max(maxflow,de*math.pi*(1.75/2)**2/length*feed/60)
    p=np.array(points);bounds=np.array([p.min(axis=0),p.max(axis=0)])
    assert np.all(bounds[0]>=0) and np.all(bounds[1]<=[250,210,210]),bounds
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
    return {'status':'pass','material':'PLA','object_count':1,'objects':names,
        'estimated_time':cfg.get('estimated printing time (normal mode)'),
        'filament_g':cfg.get('total filament used [g]'),'extrusion_bounds_mm':bounds.tolist(),
        'max_flow_mm3_s':maxflow,'startup_purge_segments':purges,'perimeters':4,
        'nozzle_first_later_c':[215,210],'bed_c':60,'brim_mm':0,'skirts':0,'raft_layers':0,
        'supports':'Targeted bed-grown organic supports under overflow cradle only',
        'roof_coverage_samples':len(coverage),'max_roof_to_support_distance_mm':max(coverage),
        'support_root_segments':len(roots),'support_roots_clear_of_actual_body':True,
        'support_preview_sha256':sha(preview)}


def main():
    job=json.loads((ROOT/'layout.json').read_text());assert job['status']=='pass'
    for name,digest in job['source_sha256'].items():assert sha(name)==digest
    model=ROOT/job['model_3mf'];assert sha(model)==job['model_3mf_sha256']
    profile=ROOT/job['profile'];assert sha(profile)==job['profile_sha256']
    project=ROOT/'slice-review/P20_FULL_TRAY_BLACK_PLA_NO_BRIM_MK3S.3mf'
    gcode=project.with_suffix('.gcode')
    export=subprocess.run([EXE,'--load',str(profile),'--export-3mf','--dont-arrange','--threads','1','--output',str(project),str(model)],capture_output=True,text=True)
    assert export.returncode==0,export.stderr
    embedded='; generated by PrusaSlicer 2.9.6\n'+''.join('; '+line+'\n' for line in profile.read_text().splitlines() if ' = ' in line and not line.startswith('#'))
    with zipfile.ZipFile(project,'a',compression=zipfile.ZIP_DEFLATED) as z:
        assert 'Metadata/Slic3r_PE.config' not in z.namelist()
        z.writestr('Metadata/Slic3r_PE.config',embedded)
    run=subprocess.run([EXE,'--export-gcode','--dont-arrange','--threads','1','--output',str(gcode),str(project)],capture_output=True,text=True)
    log=export.stdout+export.stderr+run.stdout+run.stderr
    (ROOT/'slice-review/slicer.log').write_text(log)
    bad,cache=diagnostics(log)
    assert run.returncode==0 and not bad,(run.returncode,bad)
    report=audit(gcode.read_text(),job)
    report.update(gcode=str(gcode),gcode_sha256=sha(gcode),project_sha256=sha(project),
        input_model_sha256=sha(model),profile_sha256=sha(profile),
        noncritical_cache_diagnostics=cache,
        embedded_project_config_verified_by_slicing_without_external_profile=True)
    (ROOT/'validation/slicer.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':main()
