"""Check actual prototype meshes, receiver compatibility and prescribed motion."""
import sys,json,hashlib
import numpy as np
from build import *
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from check_revision import motion_certificate
from axis_rays import AxisRays

def main():
    report={'prototype':C['prototype'],'status':'running','checks':{},'physical_testing':'NOT RUN',
      'scope':'Geometry and prescribed deformation only; not a force, strain, fatigue, creep or manufacturing-tolerance simulation.'}
    def record(n,d):
        report['checks'][n]=d;(ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(n+': pass',flush=True)
    mft=json.loads((ROOT/'manifest.json').read_text())
    for n,sha in mft['inputs_sha256'].items():assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==sha,('changed input',n)
    for n,sha in mft['source_sha256'].items():assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==sha,('stale source',n)
    for n,sha in mft['exports_sha256'].items():assert hashlib.sha256((ROOT/'exports'/n).read_bytes()).hexdigest()==sha,('stale export',n)
    for p in (ROOT/'exports').glob('*.stl'):
        m=read(p);expected=2 if 'spring_inspection'in p.name else 1
        assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==expected,p.name
    record('export_integrity_and_fixed_receivers',{'receiver_files_unchanged':True,'material':'PETG','separate_insert_joint':False})
    B=solid(read(P9/'exports/body.stl'));L=solid(read(ROOT/'../redesign-p8/exports/lid.stl'))
    for family,name in [('daily','daily_scoop'),('overflow','overflow_drawer')]:
        rigid,leaf=components(family);part=solid(read(ROOT/'exports'/f'{name}_PETG.stl'))
        d0=required_deflection(family,True);d1=required_deflection(family,False)
        closed_leaf=flex(leaf,d0,family);closed=rigid+closed_leaf
        assert abs((B^pose(closed,family)).volume())<1e-5 and abs((L^pose(closed,family)).volume())<1e-5
        natural_collision=abs((B^pose(part,family)).volume());assert natural_collision>.1
        stop_collision=abs((B^pose(closed.translate([.25,0,0]),family)).volume());assert stop_collision>.1
        retained=abs((B^pose(closed.translate([-4,0,0]),family)).volume());assert retained>.1
        seat_gap=pose(closed_leaf,family).min_gap(B,2);assert seat_gap>=.039
        # Do not let a union conceal the deflected free leaf entering the
        # rigid pill-contact wall. Anchor overlap is intentional and omitted.
        h=C[family]['width']/2;off=C[family]['retention_offset_u']
        mask=cube([P['free_start_u']+off+.1,-h-3,-.1],[40+off,h+3,6.1])
        free=flex(leaf,d1,family)^mask
        assert abs((free^rigid).volume())<1e-5
        gap=free.min_gap(rigid,2);assert gap>.1,(family,gap)
        original=source(family);removed=original^relief_volume(family)
        cavity=cube([4,-h+2.4,2.4],[38,h-2.4,28])-original
        wall=removed.min_gap(cavity,10);assert wall>=2.4
        v=np.asarray(closed_leaf.to_mesh().vert_properties)[:,:3]
        engaged=float(np.max(np.abs(v[:,1]))-h-C[family]['clearance']);assert .40<engaged<.42
        record(family+'_seating_and_structure',{'natural_free_bump_would_interfere_mm3':natural_collision,
          'closed_preload_displacement_at_load_station_mm':d0,'sliding_displacement_at_load_station_mm':d1,
          'closed_gap_to_pocket_mm':seat_gap,'closed_effective_engagement_mm':engaged,
          'stop_blocks_overinsertion_mm3':stop_collision,'detent_blocks_unflexed_pull_mm3':retained,
          'free_leaf_to_rigid_wall_gap_at_max_prescribed_deflection_mm':gap,
          'minimum_designed_relief_to_cropped_pill_cavity_gap_mm':wall,'closed_lid_overlap_mm3':0})
        def displacement(t):
            if t<=1:return d0+(d1-d0)*t*t*(3-2*t)
            if t<=33:return d1
            if t<35:
                q=(t-33)/2;return d1*(1-q*q*(3-2*q))
            return 0.
        fixed={0.:rigid+leaf,d1:rigid+flex(leaf,d1,family)}
        def at(_,t):
            d=displacement(t)
            a=fixed[d]if d in fixed else rigid+flex(leaf,d,family)
            return pose(a.translate([-t,0,0]),family)
        maxscale=float(np.max(deflection_scale(np.asarray(leaf.to_mesh().vert_properties)[:,0],family)))
        # The stop shoulders intentionally touch the closed end stops.
        # Each shoulder is convex, so the hull of its two translated endpoint
        # vertex sets is its exact continuous swept volume for the first
        # .02 mm. This permits intended contact without treating it as a
        # positive-clearance distance certificate. Check the remainder with
        # the usual distance method against the complete body.
        if family=='daily':
            localB=B.translate([-C[family]['center'],0,-C[family]['seat_z']]).rotate([0,0,-90])
        else:localB=B.translate([0,-C[family]['center_y'],-C[family]['seat_z']])
        near_stops=[];remainder=rigid
        for shoulder in shoulders(family):
            vertices=np.asarray(shoulder.to_mesh().vert_properties)[:,:3]
            hull=solid(trimesh.convex.convex_hull(vertices))
            assert abs(hull.volume()-shoulder.volume())<1e-4
            swept=solid(trimesh.convex.convex_hull(np.vstack([vertices,vertices+[-.02,0,0]])))
            volume=abs((swept^localB).volume());assert volume<1e-5
            near_stops.append({'range_mm':[0,.02],'swept_interference_mm3':volume,'method':'Exact translation sweep of a convex shoulder; closed contact allowed.'})
            remainder=remainder-shoulder
        def near_pose(_,t):return(remainder+flex(leaf,displacement(t),family)).translate([-t,0,0])
        near_rear=motion_certificate(remainder,localB,near_pose,lambda dt:(1+maxscale*1.5*(d1-d0))*dt/2,0,.02)
        ranges=[(.02,1,1+maxscale*1.5*(d1-d0)),(1,33,1),(33,35,1+maxscale*.75*d1),(35,C[family]['length']+3,1)]
        paths=[]
        for a,b,k in ranges:
            paths.append(motion_certificate(part,B,at,lambda dt,k=k:k*dt/2,a,b))
            print(f'{family} path {a}..{b}: pass',flush=True)
        record(family+'_prescribed_removal',{'near_seated_shoulder_sweeps':near_stops,'near_seated_remainder':near_rear,
          'continuous_intervals':paths,'maximum_vertex_deflection_scale':maxscale,
          'qualification':'A collision-free imposed bend and straight pull, reversible for insertion. Actual contact-driven deformation and pull force require a PETG print.'})
        m=read(ROOT/'exports'/f'{name}_PETG.stl')
        bad=(m.face_normals[:,2]<-2**-.5-.001)&(m.triangles[:,:,2].min(axis=1)>.21)
        assert not bad.any(),(family,int(sum(bad)),sum(m.area_faces[bad]))
        record(family+'_print_orientation',{'flat_base_down':True,'unsupported_downward_faces_steeper_than_45_degrees_above_first_layer':0})
        # Test sliders must contain the exact retention geometry of the full
        # export; their deliberately open, shortened top is not a pill scoop.
        cropped=part^cube([-.1,-30,-.1],[36,30,10.5]);sample=solid(read(ROOT/'exports'/f'{family}_retention_slider_PETG.stl'))
        delta=abs((cropped-sample).volume())+abs((sample-cropped).volume());assert delta<.005
        record(family+'_small_test_is_actual_crop',{'symmetric_difference_mm3':delta,'crop_length_mm':36,'crop_height_mm':10.5})
    report['status']='pass'
    files=['config.json','build.py','prepare.py','check_geometry.py','manifest.json','layouts.json']
    report['source_sha256']={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in files}
    (ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Geometry checks passed. PETG retention feel and durability are untested.',flush=True)

if __name__=='__main__':main()
