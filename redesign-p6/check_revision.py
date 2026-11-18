#!/usr/bin/env python3
"""Independent measurements and continuous motion checks on final P6 exports."""
from geometry import *
from axis_rays import AxisRays
from design import hinge_intervals
from shapely.geometry import MultiLineString

def motion_certificate(part,obstacle,pose,bound,start,end,margin=0):
    stack=[(start,end,0)];count=0;leaves=0;minimum=1000.;t0=time.time()
    while stack:
        a,b,depth=stack.pop();mid=(a+b)/2;gap=float(pose(part,mid).min_gap(obstacle,10));count+=1;minimum=min(minimum,gap)
        assert gap>margin+.001,('motion interference / insufficient margin',mid,gap,margin)
        if gap>margin+bound(b-a)+.005:leaves+=1
        else:
            assert depth<20,('unresolved motion interval',a,b,gap)
            stack.extend([(a,mid,depth+1),(mid,b,depth+1)])
    for a in [start,end]:minimum=min(minimum,float(pose(part,a).min_gap(obstacle,10)))
    assert minimum>margin
    return {'range':[start,end],'margin_mm':margin,'minimum_sampled_gap_mm':minimum,'distance_evaluations':count,'certified_intervals':leaves,'elapsed_s':round(time.time()-t0,2),'method':'Adaptive distance intervals with a rigid-motion displacement bound and 0.005 mm numerical reserve.'}
def linear(part,obstacle,vec,start,end):
    vec=np.asarray(vec);return motion_certificate(part,obstacle,lambda p,t:p.translate((vec*t).tolist()),lambda d:float(np.linalg.norm(vec))*d/2,start,end)
def section_wall(m,x,ay,az):
    lines=trimesh.intersections.mesh_plane(m,[1,0,0],[x,ay,az])[:,:,1:];near=np.linalg.norm(lines-[ay,az],axis=2).max(axis=1)<2
    assert near.any()and (~near).any()
    return float(MultiLineString(lines[near].tolist()).distance(MultiLineString(lines[~near].tolist())))
def main():
    c=load();validate_config(c);s=c['scoop'];h=c['hinge'];e=c['enclosure'];l=c['lid'];o=c['overflow'];W=body_width(c);D=c['depth'];cy=o['start_y']+o['opening_length']/2;ay=D+h['axis_y_offset'];az=h['axis_z']
    report={'prototype':c['prototype'],'physical_tests':'NOT RUN','checks':{},'limitations':['Printed bridge quality, fit forces, wear, optical clarity, actual pill flow and bag/jar fit remain untested.','No lid-open stop/support is provided.']}
    def record(n,d):
        report['checks'][n]={'status':'pass',**d};report['status']='running';(ROOT/'validation/revision.json').write_text(json.dumps(report,indent=2)+'\n');print(n+': pass',flush=True)
    for n,d in json.loads((ROOT/'previous-p5-baseline.json').read_text())['files'].items():assert sha(ROOT/'../redesign-p5'/n)==d,('P5 changed',n)
    p4=ROOT/'../redesign-p4'
    for n,d in json.loads((ROOT/'previous-p4-baseline.json').read_text())['files'].items():assert sha(p4/n)==d,('P4 changed',n)
    for n,d in json.loads((ROOT/'printed-p3-baseline.json').read_text())['files'].items():assert sha(ROOT/'../redesign'/n)==d,('printed P3 changed',n)
    mft=json.loads((ROOT/'manifest.json').read_text())
    for n,d in mft['source_hashes'].items():assert sha(ROOT/n)==d,('stale source',n)
    for n,d in mft['exports'].items():
        m=mesh(n[:-4]);expected=4 if n in ['hinge_bores.stl','hinge_lid_bores.stl']else 1
        assert sha(ROOT/'exports'/n)==d['sha256']and m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==expected,n
        log=(ROOT/'exports'/n.replace('.stl','.log')).read_text();assert 'WARNING:'not in log and'ERROR:'not in log,n
    for i in range(1,8):assert sha(ROOT/f'exports/day_{i:02}.stl')==sha(p4/f'exports/day_{i:02}.stl')
    record('preserved_baselines_and_export_integrity',{'exports':len(mft['exports']),'seven_daily_scoops_bitwise_unchanged_from_p4':True,'p3_p4_and_p5_preserved':True})
    Bm,Lm,Dm,Sm=[mesh(n)for n in ['body','lid','overflow_drawer','scoop_unlabelled']];B,L,R,S=[solid(m)for m in [Bm,Lm,Dm,Sm]]
    assert (B^R).volume()<1e-5 and(B^L).volume()<1e-5 and(R^L).volume()<1e-5
    record('closed_matched_assembly',{'body_envelope_mm':Bm.extents.tolist(),'drawer_envelope_mm':Dm.extents.tolist(),'body_and_drawer_components':1,'nominal_interference_volume_mm3':0,'body_height_increase_from_p4_mm':3})
    br=AxisRays(Bm,2,(-1,60));floor=c['deck_z']-c['working_basin']['recess']
    levels=br.levels(25,cy);assert np.allclose(levels,[0,o['pocket_floor_z'],o['pocket_roof_z'],floor],atol=.03),levels
    for dy in np.linspace(-19.5,19.5,81):
        a=br.levels(25,cy+dy);target=o['pocket_roof_z'] if abs(dy)<o['pocket_shelf_inner_y'] else o['pocket_shelf_z']
        assert abs(a[2]-target)<.001,(dy,a,target)
    for x in np.linspace(o['entry_length']+.1,o['cap_inner_x'],41):
        a=br.levels(x,cy);t=(x-o['entry_length'])/(o['cap_inner_x']-o['entry_length']);target=o['cap_cut_floor_z']+(floor-o['cap_cut_floor_z'])*(3*t*t-2*t*t*t)
        assert abs(a[-1]-target)<.03,(x,a,target)
        assert a[-1]-a[-2]>2.4-1e-4
    record('enclosed_bay_and_fixed_spillway',{'base_under_drawer_mm':o['pocket_floor_z'],'pocket_ceiling_z_mm':o['pocket_roof_z'],'central_ceiling_bridge_mm':o['pocket_bridge_width'],'shelf_underside_z_mm':o['pocket_shelf_z'],'fixed_spillway_exit_z_mm':o['cap_cut_floor_z'],'fixed_working_floor_z_mm':floor,'minimum_nominal_floor_above_bay_mm':o['cap_cut_floor_z']-o['pocket_roof_z'],'scope':'Measured exported center/shoulder sections. Bridging and printed sag need a physical sample.'})
    rr=AxisRays(Dm,2,(-1,60));res=[];r=o['rear_cove_r'];fz=o['drawer_z']+o['drawer_floor_t']
    for x in np.linspace(o['wall_thickness']+.15,o['wall_thickness']+r-.15,60):
        z=rr.levels(x,cy)[-1];res.append(abs(math.hypot(x-(o['wall_thickness']+r),z-(fz+r))-r))
    assert max(res)<.04,('rear cove',max(res))
    assert abs(rr.levels(25,cy)[-1]-fz)<.001
    nose=Dm.slice_plane([o['drawer_length']-10,0,0],[1,0,0]);dims=nose.extents[[1,2]]
    assert dims[0]<32 and dims[1]<12
    assert o['drawer_wall_t']>=2.4 and o['drawer_floor_t']>=2.4
    sidepillars=AxisRays(Dm,1,(100,200)).levels(1,o['cap_cut_floor_z']-o['exit_tip_r']).reshape((-1,2));assert len(sidepillars)==2 and np.min(sidepillars[:,1]-sidepillars[:,0])>3.29
    raw=trimesh.load_mesh(ROOT/'raw/overflow_drawer_bowl.stl',process=True);mirror=raw.vertices.copy();mirror[:,1]=2*cy-mirror[:,1];dist=cKDTree(raw.vertices).query(mirror)[0];assert dist.max()<.0001
    record('rounded_bowl_and_pour_nose',{'rear_cove_radius_mm':r,'rear_cove_fit_residual_mm':max(res),'nominal_floor_and_wall_mm':[o['drawer_floor_t'],o['drawer_wall_t']],'wall_slot_side_pillars_mm':(sidepillars[:,1]-sidepillars[:,0]).tolist(),'bowl_floor_z_mm':fz,'nose_final_10mm_width_height_mm':dims.tolist(),'taper_ratio':o['drawer_mouth_ratio'],'mirrored_bowl_vertex_error_mm':float(dist.max()),'rim':'Same quartic transverse interior and tangent rounded rim construction as the daily scoops; rounded 0.8 mm nose/lower-edge treatment.','actual_transfer':'UNTESTED'})
    # The lip is part of the rounded bowl mesh, not an added runner/tab.
    # Measure its width and the matching solid underside shelves directly.
    widths=[];gaps=[]
    for x in np.linspace(11,30,20):
        sec=trimesh.intersections.mesh_plane(Dm,[1,0,0],[x,cy,0])
        widths.append((float(sec[:,:,1].max()-sec[:,:,1].min())-o['drawer_width'])/2)
        for dy in [-19,-18,18,19]:
            ceiling=br.levels(x,cy+dy)[2]
            top=rr.levels(x,cy+dy)[-1]
            assert abs(ceiling-o['pocket_shelf_z'])<.001
            gaps.append(ceiling-top)
    assert np.allclose(widths,o['lip_proud'],atol=.001)
    assert min(gaps)>.3 and max(gaps)<1.5
    # At working extension, a 1.2 mm upward displacement of only the
    # under-deck side rim must meet a solid shelf. This tests capture by
    # the broad lip rather than accidentally testing the tall wall slot.
    lipzones=None
    for sign in [-1,1]:
        yy=cy+o['pocket_shelf_inner_y'] if sign>0 else cy-24
        zone=mf.Manifold.cube([o['drawer_length'],24-o['pocket_shelf_inner_y'],16]).translate([o['entry_length']+.01,yy,0])
        lipzones=zone if lipzones is None else lipzones+zone
    at_work=R.translate([-o['open_travel'],0,0])^lipzones
    assert at_work.volume()>0
    upward_hit=(at_work.translate([0,0,1.2])^B).volume()
    assert upward_hit>.1,('rim must nest beneath tray at working extension',upward_hit)
    # Entire straight withdrawal is checked against the complete body;
    # there are no removed stop regions and no lift/unlatch phase.
    record('continuous_nesting_rim',{'proud_each_side_mm':widths,'rounded_rim_total_width_mm':o['drawer_wall_t']+o['lip_proud'],'shelf_width_mm':o['drawer_width']/2+o['lip_proud']+o['pocket_side_clearance']-o['pocket_shelf_inner_y'],'closed_upper_rim_gap_range_mm':[min(gaps),max(gaps)],'working_extension_mm':o['open_travel'],'working_rim_upward_capture_probe_mm':1.2,'probe_interference_volume_mm3':upward_hit,'flexible_latches_or_discrete_stop_dogs':0,'scope':'Broad bearing geometry; no strength or printed-fit claim. No positive open stop is provided.'})
    record('continuous_straight_drawer_removal',linear(R,B,[-1,0,0],0,o['drawer_length']+8))
    ay=D+h['axis_y_offset'];az=h['axis_z'];opened=L.translate([0,-ay,-az]).rotate([-l['open_angle'],0,0]).translate([0,ay,az]);radius=float(np.linalg.norm((Lm.vertices-[0,ay,az])[:,1:],axis=1).max())
    assert (R.translate([-2,0,0])^L).volume()>1
    assert (R^opened).volume()<1e-5
    record('lid_blocks_closed_drawer',{'closed_lid_blocks_2mm_withdrawal':True,'lift_lid_before_opening_drawer':True})
    kn=hinge_intervals(c);walls=[]
    for kind,m in [('body',Bm),('lid',Lm)]:
        expected=np.array([[x,x+n]for x,n,k in kn if k==kind]);intervals=AxisRays(m,0,(-1,W+1)).levels(ay+.7*h['outer_r'],az).reshape((-1,2));assert np.allclose(intervals,expected,atol=1e-4)
        for x,n in expected:walls.append(section_wall(m,(x+n)/2,ay,az))
    assert min(walls)>3.5
    gauge=cylinder_x(W+100,1/math.cos(math.pi/64)).translate([-50,ay,az]);assert(gauge^B).volume()<1e-5 and(gauge^L).volume()<1e-5
    record('near_continuous_piano_hinge',{'segments':len(kn),'fixed_segments':sum(k=='body'for x,n,k in kn),'moving_segments':sum(k=='lid'for x,n,k in kn),'barrel_span_mm':W-2*h['edge_margin'],'barrel_material_coverage_mm':sum(n for x,n,k in kn),'only_axial_gaps_mm':h['gap'],'minimum_measured_barrel_wall_mm':min(walls),'diameter_mm':2*h['outer_r'],'finished_filament_axle_between_heads_mm':axle_length(c),'axles':1,'straight_gauge_d_mm':2.0})
    cb=solid(mesh('hinge_bores'));cl=solid(mesh('hinge_lid_bores'));assert(cb^cl).volume()<1e-5
    rot=lambda p,a:p.translate([0,-ay,-az]).rotate([-a,0,0]).translate([0,ay,az]);cr=float(np.linalg.norm((mesh('hinge_lid_bores').vertices-[0,ay,az])[:,1:],axis=1).max())
    record('four_hinge_coupon_pairs',motion_certificate(cl,cb,rot,lambda d:2*cr*math.sin(math.radians(d/4)),0,l['open_angle']))
    placed=[S.translate([x,0,s['z']])for x in centers(c)];travel=s['length']+10;hull=solid(trimesh.convex.convex_hull(np.vstack([Sm.vertices,Sm.vertices+[0,-travel,0]]))).minkowski_sum(mf.Manifold.cube([.04,.04,.04]).translate([-.02,-.02,-.02]))
    for i,x in enumerate(centers(c)):
        q=hull.translate([x,0,s['z']]);assert(q^(B+R+opened)).volume()<1e-5
        for j,p in enumerate(placed):
            if j!=i:assert(q^p).volume()<1e-5
        assert(placed[i]^L).volume()<1e-5 and(placed[i].translate([0,-2,0])^L).volume()>1
    record('all_seven_scoop_paths',{'complete_continuous_straight_withdrawals':7,'padded_convex_hull_mm':.02,'scoop_seating_z_mm':s['z']})
    obstacle=B+R
    for p in placed:obstacle=obstacle+p
    rot=lambda p,a:p.translate([0,-ay,-az]).rotate([-a,0,0]).translate([0,ay,az]);bound=lambda d:2*radius*math.sin(math.radians(d/4))
    record('continuous_full_lid_swing',motion_certificate(L,obstacle,rot,bound,0,l['open_angle']))
    rear=B^mf.Manifold.cube([W-2*e['body_side_t'],e['rear_backing_t'],30]).translate([e['body_side_t'],D-e['rear_backing_setback']-e['rear_backing_t'],c['wall_top']+.05])
    record('central_rear_backing_extra_allowance',motion_certificate(L,rear,rot,bound,0,l['open_angle'],.8))
    for j in json.loads((ROOT/'layouts.json').read_text()):
        assert j['brim_mm']==0;m=trimesh.load_mesh(ROOT/j['file'],process=True);assert len(m.split())==j['components'];assert np.all(m.bounds[0]>=-.001)and np.all(m.bounds[1]<=[250.001,210.001,210.001])
        for i,a in enumerate(j['part_bounds']):
            for b in j['part_bounds'][:i]:
                dx=max(a[0][0]-b[1][0],b[0][0]-a[1][0],0);dy=max(a[0][1]-b[1][1],b[0][1]-a[1][1],0);assert math.hypot(dx,dy)>=2.99
    record('no_brim_layouts',{'production_plates':3,'fit_plates':2,'seven_scoops_and_integrated_drawer_share_one_bed':True,'minimum_part_spacing_mm':3})
    report['status']='pass';report['source_sha256']={n:sha(ROOT/n)for n in ['config.json','design.py','organizer.scad','parameters.scad','surfaces.py','geometry.py','axis_rays.py','check_revision.py','manifest.json']};(ROOT/'validation/revision.json').write_text(json.dumps(report,indent=2)+'\n');print('P6 geometry and motion checks passed. Physical tests not run.',flush=True)
if __name__=='__main__':main()
