#!/usr/bin/env python3
"""Independent exported-mesh measurements and conservative motion certificates."""
from geometry import *
from axis_rays import AxisRays
from design import hinge_groups,hinge_span
from shapely.geometry import MultiLineString

def rotation_certificate(L,obstacles,ay,az,radius,end,margin=0):
    def pose(a):return L.translate([0,-ay,-az]).rotate([-a,0,0]).translate([0,ay,az])
    stack=[(0,end,0)];evaluations=0;leaves=0;minimum=1000.;start=time.time()
    while stack:
        a,b,d=stack.pop();mid=(a+b)/2;gap=float(pose(mid).min_gap(obstacles,10));minimum=min(minimum,gap);evaluations+=1
        assert gap>margin+.001,('lid interference / insufficient margin',mid,gap,margin)
        motion=2*radius*math.sin(math.radians((b-a)/4))
        if gap>margin+motion+.01:leaves+=1
        else:
            assert d<19,('unresolved interval',a,b,gap)
            stack.extend([(a,mid,d+1),(mid,b,d+1)])
    for a in [0,end]:minimum=min(minimum,float(pose(a).min_gap(obstacles,10)))
    assert minimum>margin
    return {'range_deg':[0,end],'required_combined_tolerance_margin_mm':margin,'minimum_measured_gap_mm':minimum,'evaluations':evaluations,'certified_intervals':leaves,'elapsed_s':round(time.time()-start,2),'method':'Adaptive minimum-distance intervals with a rigid-rotation Lipschitz motion bound and 0.01 mm numerical reserve. Full actual solids; no finite-pose-only pass.'}

def section_wall(m,x,ay,az):
    lines=trimesh.intersections.mesh_plane(m,[1,0,0],[x,ay,az])[:,:,1:]
    near=np.linalg.norm(lines-np.array([ay,az]),axis=2).max(axis=1)<2
    assert near.any() and (~near).any()
    return float(MultiLineString(lines[near].tolist()).distance(MultiLineString(lines[~near].tolist())))

def holding_volume(m,c):
    # Explicitly bounded holding-region metric, excluding the grip and the
    # final 22 mm pouring transition. Not capacity under arbitrary settling.
    s=c['scoop'];xs=np.linspace(-s['width']/2+s['wall_t']+.2,s['width']/2-s['wall_t']-.2,37)
    ys=np.linspace(s['grip_length']+.2,s['length']-22-.2,71);r=AxisRays(m,2,(0,40))
    a=np.array([[max(0,s['floor_t']+s['depth']-.8-r.levels(x,y)[-1])for x in xs]for y in ys])
    return float(np.trapezoid(np.trapezoid(a,xs,axis=1),ys)),[float(xs[1]-xs[0]),float(ys[1]-ys[0])]

def main():
    c=load();s=c['scoop'];h=c['hinge'];e=c['enclosure'];l=c['lid'];o=c['overflow'];W=body_width(c);D=c['depth'];ay=D+h['axis_y_offset'];az=h['axis_z'];hg=hinge_groups(c)
    (ROOT/'validation').mkdir(exist_ok=True)
    report={'prototype':c['prototype'],'physical_tests':'NOT RUN','checks':{},'limitations':['No claim of measured new loadout capacity, real pill flow, airtightness, printed forces, durability or optical clarity.','An open-lid stop/support remains outside this revision.']}
    def record(name,data):
        report['checks'][name]={'status':'pass',**data};report['status']='running'
        (ROOT/'validation/revision.json').write_text(json.dumps(report,indent=2)+'\n')
        print(name+': pass',flush=True)
    validate_config(c)
    for count in [0,3,4,8]:
        bad=json.loads(json.dumps(c));bad['days']=count
        try:validate_config(bad)
        except AssertionError:pass
        else:raise AssertionError(('unsafe/unqualified count accepted',count))
    record('configuration_guards',{'qualified_count':7,'rejected_count_cases':[0,3,4,8],'scope':'Out-of-range counts and overlapping/thin-web enlarged hinge layouts are rejected. Other nondefault configurations are not physically or geometrically qualified.'})
    baseline=json.loads((ROOT/'printed-p3-baseline.json').read_text());old=ROOT/'../redesign'
    for n,d in baseline['files'].items():assert sha(old/n)==d,('printed baseline changed',n)
    mft=json.loads((ROOT/'manifest.json').read_text())
    for n,d in mft['source_hashes'].items():assert sha(ROOT/n)==d,('stale source',n)
    for n,d in mft['exports'].items():
        m=mesh(n[:-4]);assert sha(ROOT/'exports'/n)==d['sha256']
        expected=4 if n in ['hinge_bores.stl','hinge_lid_bores.stl']else 1
        assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==expected,(n,len(m.split()))
        log=(ROOT/'exports'/n.replace('.stl','.log')).read_text();assert 'WARNING:'not in log and'ERROR:'not in log,n
    record('baseline_and_current_artifact_integrity',{'preserved_printed_p3':True,'exports_checked':len(mft['exports'])})
    Bm=mesh('body');Lm=mesh('lid');Sm=mesh('scoop_unlabelled');Gm=mesh('overflow_gate');Tm=mesh('overflow_tray')
    B,L,S,G,T=[solid(m)for m in [Bm,Lm,Sm,Gm,Tm]]
    oldc=json.loads((old/'config.json').read_text());oldS=trimesh.load_mesh(old/'exports/scoop_unlabelled.stl',process=True)
    assert abs(Sm.extents[1]-oldS.extents[1]-20)<.001
    assert s['depth']-oldc['scoop']['depth']==5 and abs(Sm.extents[0]-oldS.extents[0])<.001
    floor=float(heights(Sm,0,35)[-1]);assert floor>=2.39
    vol,step=holding_volume(Sm,c);oldvol,_=holding_volume(oldS,oldc);assert vol/oldvol>2
    dims=Sm.slice_plane([0,s['length']-10,0],[0,1,0]).extents[[0,2]];assert np.all(dims<np.array(c['assumptions']['bag_gauge_opening_mm']))
    label=mf.Manifold.cube([100,s['grip_length'],40]).translate([-50,0,-1]);common=S-label
    for i in range(1,8):
        q=solid(mesh(f'day_{i:02}'))-label;assert ((common-q)+(q-common)).volume()<.003
    record('larger_common_scoop',{'old_length_mm':float(oldS.extents[1]),'new_length_mm':float(Sm.extents[1]),'nominal_depth_increase_mm':5,'unchanged_width_mm':float(Sm.extents[0]),'actual_height_mm':float(Sm.extents[2]),'floor_thickness_sample_mm':floor,'holding_region_volume_ml':vol/1000,'old_holding_region_ml':oldvol/1000,'holding_region_ratio':vol/oldvol,'integration_grid_step_mm':step,'last_10mm_nose_width_height_mm':dims.tolist(),'bag_opening_assumption_mm':c['assumptions']['bag_gauge_opening_mm'],'scope':'Holding region excludes grip and final 22 mm nose, filled to nominal rim minus 0.8 mm. An independent mesh-grid comparison, not real loadout capacity.'})
    # Keep the flat-floor grid outside the removable gate's 0.2 mm seam.
    # Its matching curved surface is checked separately below.
    br=AxisRays(Bm,2,(0,50));nominal_floor=c['deck_z']-c['working_basin']['recess'];ys=np.linspace(123,D-e['rear_backing_setback']-e['rear_backing_t']-7,6);xs=np.linspace(14,W-14,13)
    work=[br.levels(x,y)[-1]for x in xs for y in ys];assert max(abs(z-nominal_floor)for z in work)<.03
    ridge=br.levels(W/2,c['guide']['end_y'])[-1];recess=float(ridge-np.mean(work));assert 1.5<recess<1.7
    for y in np.linspace(c['guide']['end_y'],c['guide']['end_y']+7,71):
        t=(y-c['guide']['end_y'])/7;target=nominal_floor+c['working_basin']['recess']*(1-(3*t*t-2*t*t*t));assert abs(br.levels(W/2,y)[-1]-target)<.03
    record('recess_and_smooth_front_threshold',{'measured_recess_mm':recess,'measured_floor_z_mm':float(np.mean(work)),'front_threshold_run_mm':7,'flat_work_region_sampled_mm':[W-28,float(ys[-1]-ys[0])],'surface_error_bound_mm':.03,'single_connected_fixed_body':True})
    rr=e['cove_r'];side=e['body_side_t'];back=D-e['rear_backing_setback']-e['rear_backing_t'];res=[]
    for d in np.linspace(.15,rr-.15,40):
        z=br.levels(side+d,128)[-1];res.append(abs(math.hypot(d-rr,z-(nominal_floor+rr))-rr))
        z=br.levels(W/2,back-d)[-1];res.append(abs(math.hypot(d-rr,z-(nominal_floor+rr))-rr))
    assert max(res)<.04
    record('side_and_rear_floor_wall_coves',{'radius_mm':rr,'section_samples':len(res),'max_circle_fit_residual_mm':max(res),'scope':'Exported side/rear sections; 3D rounded rear corners from a shared cavity. Complete global curvature certification is not claimed.'})
    for x in [.5,W-.5]:
        probe=mf.Manifold.cube([.3,1,1]).translate([x-.15,28,28.3]);assert (probe^B).volume()<1e-6
    left=AxisRays(Bm,0,(-.1,side+.1)).levels(28,28.8);right=AxisRays(Bm,0,(W-side-.1,W+.1)).levels(28,28.8)
    assert len(left)==2 and len(right)==2 and np.ptp(left)>2.7 and np.ptp(right)>2.7
    record('two_side_opening_grips',{'remaining_wall_sections_mm':[float(np.ptp(left)),float(np.ptp(right))],'rounded_scant_depth_mm':c['side_grips']['radius']+c['side_grips']['center_x'],'scope':'Both external scallops open under the closed lid edge. Actual fingertip comfort untested.'})
    placed=[S.translate([x,0,s['z']])for x in centers(c)];travel=s['length']+10;pad=mf.Manifold.cube([.04,.04,.04]).translate([-.02,-.02,-.02]);sweep=solid(trimesh.convex.convex_hull(np.vstack([Sm.vertices,Sm.vertices+[0,-travel,0]]))).minkowski_sum(pad)
    opened=L.translate([0,-ay,-az]).rotate([-l['open_angle'],0,0]).translate([0,ay,az])
    for i,x in enumerate(centers(c)):
        q=sweep.translate([x,0,s['z']]);assert (q^(B+G+opened)).volume()<1e-5,('scoop path',i)
        for j,n in enumerate(placed):
            if i!=j:assert (q^n).volume()<1e-5
        assert (placed[i]^L).volume()<1e-5
        assert (placed[i].translate([0,-2,0])^L).volume()>1
    record('all_seven_complete_withdrawal_paths',{'travel_mm':travel,'method':'Actual scoop endpoint convex hull padded by 0.02 mm bounds every intermediate straight translation, tested against body, gate, every neighbor and open lid. Closed apron still blocks removal.'})
    obstacle=B+G
    for p in placed:obstacle=obstacle+p
    radius=float(np.linalg.norm((Lm.vertices-[0,ay,az])[:,1:],axis=1).max())
    record('full_continuous_lid_swing',rotation_certificate(L,obstacle,ay,az,radius,l['open_angle']))
    # Isolate the raised rear backing between the side walls. Fixed bearing
    # lands and the lapped side ends have deliberate 0.6 mm running gaps;
    # those stay in the full-assembly nominal test, not this extra 0.8 mm
    # rear/roof allowance. Scope and crop are recorded without implying that
    # the larger allowance applies to those tighter interfaces.
    rear_bounds=[[e['body_side_t'],D-e['rear_backing_setback']-e['rear_backing_t'],c['wall_top']+.05],[W-e['body_side_t'],D-e['rear_backing_setback'],c['wall_top']+30.05]]
    rear=B^mf.Manifold.cube((np.array(rear_bounds[1])-rear_bounds[0]).tolist()).translate(rear_bounds[0])
    record('central_rear_backing_print_tolerance_swing',{**rotation_certificate(L,rear,ay,az,radius,l['open_angle'],.8),'backing_region_bounds_mm':rear_bounds,'scope':'Raised rear backing between the side walls only. Lapped side ends and hinge bearing lands retain nominal 0.6 mm running gaps and are covered by the full-assembly nominal swing check.'})
    oldroof=oldc['lid']['z']+oldc['lid']['rim_t']-oldc['lid']['panel_t'];oldend=oldc['depth']+oldc['hinge']['axis_y_offset']-7-oldc['lid']['seat_clearance'];oldy=oldend-oldc['enclosure']['rear_backing_t']/2
    oldBm=trimesh.load_mesh(old/'exports/body.stl',process=True);oldLm=trimesh.load_mesh(old/'exports/lid.stl',process=True)
    oldgap=float(heights(oldLm,W/2,oldy)[0]-heights(oldBm,W/2,oldy)[-1]);assert oldgap<.8
    record('negative_printed_p3_rear_gap_fails_new_allowance',{'printed_p3_nominal_roof_gap_mm':oldgap,'new_combined_clearance_allowance_mm':.8})
    walls=[]
    for g in hg:
        for x in [g-h['lid_knuckle_l']/2-h['gap']-h['body_knuckle_l']/2,g+h['lid_knuckle_l']/2+h['gap']+h['body_knuckle_l']/2]:walls.append(section_wall(Bm,x,ay,az))
        walls.append(section_wall(Lm,g,ay,az))
        probe=mf.Manifold.cube([.4,.1,.1]).translate([g-.2,ay-6.05,az-.35]);assert (probe^L).volume()>.0039
    assert min(walls)>3.5
    for m,lens,n in [(Bm,h['body_knuckle_l'],6),(Lm,h['lid_knuckle_l'],3)]:
        intervals=AxisRays(m,0,(-1,W+1)).levels(ay+.7*h['outer_r'],az);assert len(intervals)==2*n;assert np.allclose(np.diff(intervals.reshape((-1,2))).ravel(),lens,atol=1e-4)
    gauge=cylinder_x(W+500,1.0/math.cos(math.pi/64)).translate([-250,ay,az]);assert (gauge^B).volume()<1e-5 and(gauge^L).volume()<1e-5
    record('continuous_axle_and_sturdier_hinge',{'groups':len(hg),'fixed_barrels':6,'moving_barrels':3,'barrel_outer_d_mm':2*h['outer_r'],'section_wall_min_mm':min(walls),'root_radius_mm':h['root_r'],'finished_axle_between_heads_mm':axle_length(c),'axle_count':1,'straight_through_gauge_d_mm':2.0,'gauge_length_mm':W+500,'axle_retention':'Form filament heads only after inserting; physical retention and strength untested.'})
    assert (G^B).volume()<1e-6 and(T^B).volume()<1e-6 and(G^L).volume()<1e-6
    gate_sweep=G.minkowski_sum(mf.Manifold.cube([.02,.02,35]).translate([-.01,-.01,0]));assert (gate_sweep^B).volume()<1e-5
    assert (gate_sweep^L).volume()>1 and(gate_sweep^opened).volume()<1e-5
    sign=-1 if o['side']=='left'else 1
    shift=[-50,0,0]if sign<0 else[0,0,0]
    tray_sweep=T.minkowski_sum(mf.Manifold.cube([50,.02,.02]).translate([shift[0],-.01,-.01]));assert (tray_sweep^B).volume()<1e-5
    y=o['start_y']+o['opening_length']/2
    outx=lambda x:x if sign<0 else W-x
    floorout=[float(br.levels(outx(x),y)[-1])for x in [.5,6,12]];assert max(floorout)<nominal_floor and max(floorout)-min(floorout)<.03
    assert o['tray_entry_z']<min(floorout)
    record('overflow_gate_and_catch_tray',{'side':o['side'],'opening_length_mm':o['opening_length'],'gate_vertical_removal_mm':35,'gate_min_base_t_mm':nominal_floor-o['gate_bottom_z'],'removal_sweep_body_clear':True,'closed_lid_captures_gate':True,'open_lid_allows_gate_removal':True,'tray_horizontal_docking_sweep_clear':True,'keys_projection_mm':o['key_depth'],'body_material_behind_key_pocket_mm':side-o['key_depth']-.35,'overflow_exit_floor_z_mm':floorout,'catch_tray_entry_z_mm':o['tray_entry_z'],'joint_fit_and_spill_behavior':'UNTESTED'})
    for j in json.loads((ROOT/'layouts.json').read_text()):
        assert j['brim_mm']==0;m=trimesh.load_mesh(ROOT/j['file'],process=True);b=m.bounds
        assert np.all(b[0]>=-.001)and np.all(b[1]<=np.array([250,210,210])+.001),(j['file'],b)
        assert len(m.split())==j['components']
        boxes=j['part_bounds']
        for i,a in enumerate(boxes):
            for b in boxes[:i]:
                dx=max(a[0][0]-b[1][0],b[0][0]-a[1][0],0);dy=max(a[0][1]-b[1][1],b[0][1]-a[1][1],0)
                assert math.hypot(dx,dy)>=3-.01,('plate spacing',j['file'],i,dx,dy)
    record('no_brim_print_layouts',{'production_plates':3,'optional_trial_plates':2,'scoop_plate':'Seven scoops, overflow gate and overflow tray together','all_plate_bounds_mm':[250,210,210],'minimum_part_spacing_mm':3,'no_print_started':True})
    report['source_sha256']={n:sha(ROOT/n)for n in ['config.json','organizer.scad','parameters.scad','surfaces.py','design.py','prepare.py','check_revision.py','geometry.py','axis_rays.py','manifest.json']}
    report['status']='pass';(ROOT/'validation/revision.json').write_text(json.dumps(report,indent=2)+'\n')
    print('P4 revision checks passed. Physical tests remain necessary.',flush=True)
if __name__=='__main__':main()
