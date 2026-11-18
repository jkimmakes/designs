"""Actual-mesh continuity, whole-width overflow and preserved fit checks."""
import json
import numpy as np
import trimesh
from shapely.geometry import Polygon
from build import ROOT,PROJECT,P19,C,CENTERS,DIVIDERS,read,solid,cube,sha,base,pose,AxisRays,overflow_sweep


def main():
    manifest=json.loads((ROOT/'manifest.json').read_text())
    for name,digest in manifest['inputs_sha256'].items():assert sha(name)==digest,name
    for name,digest in manifest['exports_sha256'].items():
        p=ROOT/'exports'/name;m=read(p)
        assert sha(p)==digest and m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1,name
    for name in ['daily_scoop_PETG_REVIEW.stl','daily_seated_REVIEW.stl']:
        assert sha(ROOT/'exports'/name)==sha(P19/'exports'/name)
    report={'status':'running','physical_testing':'NOT RUN','checks':{}}
    def record(name,values):
        report['checks'][name]=values
        (ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n')
        print(name+': pass',flush=True)

    bm,oldm=read(ROOT/'exports/body_PLA_REVIEW.stl'),read(P19/'exports/body_PLA_REVIEW.stl')
    body,old=solid(bm),solid(oldm)
    def ramp_rays(m):
        # Discard triangles outside every query's Y interval, without
        # changing any intersected geometry or ray results.
        t=m.triangles
        keep=(t[:,:,1].min(axis=1)<=114.01)&(t[:,:,1].max(axis=1)>=65.99)
        return AxisRays(trimesh.Trimesh(m.vertices,m.faces[keep],process=False),2,(-1,50))
    br,oldr=ramp_rays(bm),ramp_rays(oldm)
    assert np.allclose(bm.bounds,oldm.bounds,atol=.00002)
    region=cube([6.09,65.99,6.99],[237.91,114.01,25.01])+cube([0,133.99,17.39],[13.2,174.01,23.51])
    removed,added=old-body,body-old
    outside=abs((removed-region).volume())+abs((added-region).volume())
    assert outside<.002,outside
    record('scope_and_preserved_parts',{'daily_meshes_bitwise_unchanged':True,
        'body_envelope_unchanged':True,'changes_outside_dividers_and_overflow_upper_pocket_mm3':outside})

    start,end=C['divider_transition']['start_y_mm'],88.3
    tops=[];joints=[];oldsteps=[]
    for x in DIVIDERS:
        heights=np.array([br.levels(x,y)[-1] for y in np.linspace(start,114,181)])
        assert np.min(np.diff(heights))>-.003,(x,np.min(np.diff(heights)))
        assert abs(heights[0]-base.rim_crown(start))<.04
        tops.extend(abs(br.levels(x+dx,y)[-1]-25) for y in [88.5,92,100,110,114] for dx in [-2,0,2])
        for dx in np.linspace(-4.3,4.3,41):
            joints.append(abs(br.levels(x+dx,end-.005)[-1]-br.levels(x+dx,end+.005)[-1]))
        oldsteps.append(abs(oldr.levels(x,end-.005)[-1]-oldr.levels(x,end+.005)[-1]))
    assert max(tops)<.003 and max(joints)<.04,(max(tops),max(joints))
    assert min(oldsteps)>13
    record('continuous_flat_dividers',{'divider_count':6,'flat_top_max_residual_mm':float(max(tops)),
        'transition_joint_max_step_mm':float(max(joints)),
        'previous_joint_step_mm':float(max(oldsteps)),
        'connector_centerlines_monotone_without_valley':True,'start_y_mm':start})

    core=[];largest_drop=0
    edge=(33.5-6)/2
    for x in CENTERS:
        for dx in np.linspace(-9.4,9.4,41):
            core.append(abs(br.levels(x+dx,88.3001)[-1]-oldr.levels(x+dx,88.3001)[-1]))
        for y in [88.31,90,98,106]:
            for sign in [-1,1]:
                values=np.array([br.levels(x+sign*dx,y)[-1] for dx in np.linspace(0,edge,65)])
                largest_drop=max(largest_drop,float(max(0,-np.min(np.diff(values)))))
    assert max(core)<.01 and largest_drop<.005,(max(core),largest_drop)
    record('pill_path',{'central_handoff_max_change_mm':float(max(core)),
        'largest_outward_bank_drop_mm':largest_drop,'clear_lane_width_mm':27.5})

    ovm=read(ROOT/'exports/overflow_seated_REVIEW.stl')
    oldovm=read(P19/'exports/overflow_seated_REVIEW.stl')
    ov,oldov=solid(ovm),solid(oldovm)
    lower=cube([-1,-30,-1],[65,30,17.4-C['overflow_seat_z_mm']-.0001])
    lowerdiff=abs(((ov^lower)-(oldov^lower)).volume())+abs(((oldov^lower)-(ov^lower)).volume())
    assert lowerdiff<.002,lowerdiff
    posed=ovm.copy();posed.apply_translation([0,154,3.4])
    oldposed=oldovm.copy();oldposed.apply_translation([0,154,3.4])
    rays,oldrays,case=AxisRays(posed,0,(-1,14)),AxisRays(oldposed,0,(-1,14)),AxisRays(bm,0,(-1,14))
    inner,outer,previous=[],[],[]
    for y in np.linspace(134.251,173.749,21):
        for z in np.r_[np.linspace(23.43,31.9,40),np.linspace(32.1,34.9,10)]:
            a,old_a=rays.levels(y,z),oldrays.levels(y,z)
            refs=[case.levels(yr,z) for yr in [133.9,174.1]]
            assert len(a)==len(old_a)==2 and all(len(r)==2 for r in refs),(y,z,a)
            for r in refs:
                inner.append(abs(a[-1]-r[-1]));outer.append(abs(a[0]-r[0]))
                previous.append(abs(old_a[-1]-r[-1]))
    assert max(inner)<.025 and max(outer)<.0001,(max(inner),max(outer))
    assert max(previous)>4
    record('overflow_wall_full_width',{'wall_samples':1050,
        'maximum_inside_profile_residual_mm':float(max(inner)),
        'maximum_exterior_face_residual_mm':float(max(outer)),
        'previous_maximum_inner_protrusion_mm':float(max(previous)),
        'unchanged_bowl_and_opposed_springs_below_global_z_mm':17.4,
        'lower_geometry_difference_mm3':lowerdiff})

    day=solid(read(ROOT/'exports/daily_seated_REVIEW.stl'))
    lid=solid(read(PROJECT/'redesign-p8/exports/lid.stl'))
    overlaps=[abs((pose(day,'daily',x)^body).volume()) for x in CENTERS]
    overflow_overlap=abs((pose(ov,'overflow')^body).volume())
    lid_overlap=abs((lid^(body+pose(ov,'overflow'))).volume())
    assert max(overlaps)<1e-5 and overflow_overlap<1e-5 and lid_overlap<1e-5,(overlaps,overflow_overlap,lid_overlap)
    sweep=overflow_sweep()
    ov_added=pose(ov-oldov,'overflow')
    upper=cube([-70,128,17.4],[65,180,40])
    outside_sweep=abs(((ov_added^upper)-sweep).volume())
    swept_overlap=abs((sweep^body).volume())
    receiver_lower=cube([-1,128,-1],[65,180,17.3999])
    receiver_difference=abs((((body-old)+(old-body))^receiver_lower).volume())
    assert outside_sweep<.002 and swept_overlap<1e-5 and receiver_difference<.002,(outside_sweep,swept_overlap,receiver_difference)
    # For Y>=66, the scoop section narrows monotonically with local U.
    # Every later outward pose therefore fits inside the seated outline.
    stations=np.r_[66,base.PROFILE_U[base.PROFILE_U>66]]
    widths=np.interp(stations,base.PROFILE_U,base.PROFILE_WIDTH)+.0001
    assert np.all(np.diff(widths)<.00001)
    plan=Polygon([*zip(stations,-widths),*zip(stations[::-1],widths[::-1])])
    envelope=base.prior.base.extrude(plan,-.31,65)
    swept=[]
    for x in [CENTERS[0],CENTERS[3],CENTERS[-1]]:
        e=pose(envelope,'daily',x)
        overlap=abs((e^added).volume());gap=float(e.min_gap(added,10))
        assert overlap<1e-5 and gap>.10,(x,overlap,gap)
        swept.append({'center_mm':x,'overlap_mm3':overlap,'minimum_gap_mm':gap})
    record('assembly_and_withdrawal',{'daily_seated_overlap_mm3':overlaps,
        'overflow_seated_overlap_mm3':overflow_overlap,'lid_overlap_mm3':lid_overlap,
        'daily_continuous_outward_sweep':swept,
        'overflow_added_upper_wall_outside_sweep_mm3':outside_sweep,
        'overflow_continuous_upper_wall_sweep_overlap_mm3':swept_overlap,
        'overflow_lower_receiver_difference_mm3':receiver_difference,
        'overflow_lower_receiver_and_spring_geometry_unchanged':True})
    report['status']='pass'
    report['limitations']=['CAD review only. Printed fit, spring force and pill flow are untested.',
        'Sliding seams remain necessary for removable parts. No slicing or print job was created.']
    report['source_sha256']={n:sha(ROOT/n) for n in ['build.py','config.json','check_geometry.py']}
    (ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
