"""Measure actual support toolpaths beneath the accessible cradle roof."""
import json, hashlib, os, tempfile
from pathlib import Path
import numpy as np
import trimesh
os.environ.setdefault('MPLCONFIGDIR',str(Path(tempfile.gettempdir())/'pill-p7-mpl-cache'))
os.environ.setdefault('XDG_CACHE_HOME',str(Path(tempfile.gettempdir())/'pill-p7-font-cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from design import ROOT,load

def distance(points,segments):
    a=segments[:,0,:2];v=segments[:,1,:2]-a;vv=(v*v).sum(axis=1)
    out=[]
    for p in points:
        t=np.clip(((p-a)*v).sum(axis=1)/np.maximum(vv,1e-12),0,1)
        out.append(float(np.linalg.norm(p-a-t[:,None]*v,axis=1).min()))
    return max(out)

def inspect_drawer_slot(job,segments):
    if 'drawer_wall_slot'not in job['support_roles']:return {}
    c=load();o=c['overflow'];cy=o['start_y']+o['opening_length']/2
    i=job['support_roles'].index('drawer_wall_slot');obj=job['support_enforcer_objects'][i]
    assert str(job['object_settings'][str(obj)]['support_material_buildplate_only'])=='0'
    model=trimesh.load_mesh(ROOT/'exports/overflow_drawer.stl',process=True)
    shift=np.asarray(job['part_bounds'][obj-1][0])-model.bounds[0]
    s=np.asarray(segments)-shift
    z=o['cap_cut_floor_z']+o['exit_slot_clearance']
    top=s[(s[:,:,2].mean(axis=1)>z-.8)&(s[:,:,2].mean(axis=1)<z-.05)]
    assert len(top)>10,'No actual support beneath the drawer wall slot roof'
    points=np.array([[x,cy+y]for x in np.linspace(.8,o['wall_thickness']-.8,5)for y in np.linspace(-14,14,15)])
    gap=distance(points,top);assert gap<2.1,('Unsupported drawer slot roof',gap)
    return {'drawer_wall_slot_support':{'roof_z_in_unplaced_drawer_mm':z,'maximum_xy_distance_to_support_path_mm':gap,'sampled_points':len(points),'support_path_z_range_mm':[float(top[:,:,2].min()),float(top[:,:,2].max())],'supports_may_start_on_slot_floor':True,'slot_depth_mm':o['wall_thickness'],'access':'The short wall slot is open at both its exterior and bowl faces.'}}

def inspect_supports(job,segments):
    if 'open_cradle'not in job['support_roles']:return {}
    c=load();o=c['overflow'];cy=o['start_y']+o['opening_length']/2
    name='body'if '/01_body_'in job['file']else'overflow_fit_body'
    model=trimesh.load_mesh(ROOT/'exports'/(name+'.stl'),process=True)
    shift=np.asarray(job['part_bounds'][0][0])-model.bounds[0]
    s=np.asarray(segments)-shift
    keep=(s[:,:,0].min(axis=1)>-7)&(s[:,:,0].max(axis=1)<o['pocket_end_x']+7)&(np.abs(s[:,:,1]-cy).max(axis=1)<25)
    s=s[keep];assert len(s)>50
    coverage={}
    regions=[('deck',np.linspace(12,50,20),np.linspace(-12,12,13),o['pocket_roof_z']),
             ('tip_catch_step',np.linspace(o['catch_front_x']+.8,o['catch_step_x']-.5,4),np.linspace(-8,8,9),o['catch_bottom_z']),
             ('tip_recess',np.linspace(o['catch_step_x']+.7,o['pocket_end_x']-.8,4),np.linspace(-8,8,9),o['catch_recess_z']),
             ('exit_lip',np.linspace(2,o['entry_length']-1,5),np.linspace(-12,12,13),o['cap_cut_floor_z']-o['exit_floor_t'])]
    for label,xs,ys,z in regions:
        top=s[(s[:,:,2].mean(axis=1)>z-.8)&(s[:,:,2].mean(axis=1)<z-.05)]
        assert len(top)>5,('No actual supports beneath',label,z)
        points=np.array([[x,cy+y]for x in xs for y in ys]);gap=distance(points,top)
        assert gap<2.1,('Unsupported roof patch',label,gap)
        coverage[label]={'underside_z_mm':z,'grid_points':len(points),'maximum_xy_distance_to_support_path_mm':gap,'support_path_z_range_mm':[float(top[:,:,2].min()),float(top[:,:,2].max())]}
    roots=s[s[:,:,2].mean(axis=1)<.3]
    assert len(roots)>10,'Organic supports must actually start on the bed'
    # At the bed, the full 28 mm central window is empty; the wider rear
    # window starts beyond the rail ends. Exterior opening roots also fit.
    for p in roots[:,:,:2].reshape((-1,2)):
        x,y=p
        assert x<.1 or (x<o['pocket_end_x']+.1 and (abs(y-cy)<o['rail_inner_y'] or (x>o['rail_end_x'] and abs(y-cy)<o['drawer_width']/2+.4))),('Support root outside open cradle',p)
    fig,ax=plt.subplots(1,2,figsize=(13,4.5),layout='constrained')
    sec=trimesh.intersections.mesh_plane(model,[0,1,0],[0,cy,0])
    sec=sec[(sec[:,:,0].min(axis=1)<68)&(sec[:,:,0].max(axis=1)>-2)]
    ax[0].add_collection(LineCollection(sec[:,:,[0,2]],colors='#25252b',linewidths=2))
    middle=s[np.abs(s[:,:,1].mean(axis=1)-cy)<1.2]
    ax[0].add_collection(LineCollection(middle[:,:,[0,2]],colors='#2f9cc9',linewidths=.4,alpha=.8))
    ax[0].set(xlim=(-3,68),ylim=(-.5,27),xlabel='Distance into case (mm)',ylabel='Height (mm)',title='Side section: actual support paths near center')
    foot=trimesh.intersections.mesh_plane(model,[0,0,1],[0,0,.25])
    foot=foot[(foot[:,:,0].min(axis=1)<68)&(foot[:,:,0].max(axis=1)>-2)&(np.abs(foot[:,:,1]-cy).min(axis=1)<25)]
    ax[1].add_collection(LineCollection(foot[:,:,:2]-[0,cy],colors='#25252b',linewidths=2))
    ax[1].add_collection(LineCollection(roots[:,:,:2]-[0,cy],colors='#2f9cc9',linewidths=.6))
    ax[1].set(xlim=(-3,68),ylim=(-25,25),xlabel='Distance into case (mm)',ylabel='Across cradle (mm)',title='Bottom opening: actual first-layer tree roots')
    for a in ax:a.set_aspect('equal');a.grid(alpha=.12)
    file='validation/'+Path(job['file']).stem+'_support_paths.png'
    fig.savefig(ROOT/file,dpi=160);plt.close(fig)
    return {'roof_support_coverage':coverage,'bed_roots_in_open_cradle':True,'preview':file,'preview_sha256':hashlib.sha256((ROOT/file).read_bytes()).hexdigest(),'support_preview_source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'limitations':'Toolpaths confirm support placement and access geometry; printed finish and removal forces are untested.'}
