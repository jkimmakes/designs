"""Preflight the receiver print and its matching, unprinted PETG latch samples."""
import sys,json,hashlib
from build import *
sys.path.insert(0,str(ROOT/'../redesign-p8'))
from axis_rays import AxisRays
from check_revision import motion_certificate

def main():
    report={'status':'running','scope':'Geometry and prescribed deflection only; pull force and PETG durability remain untested.','checks':{}}
    def record(n,d):
        report['checks'][n]=d;(ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n');print(n+': pass',flush=True)
    manifest=json.loads((ROOT/'manifest.json').read_text())
    for path,expected in manifest['inputs_sha256'].items():assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected
    for n,expected in manifest['exports_sha256'].items():
        p=ROOT/'exports'/n;m=read(p);assert hashlib.sha256(p.read_bytes()).hexdigest()==expected
        assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1,n
    body=solid(read(ROOT/'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    lid=solid(read(ROOT/'../redesign-p8/exports/lid.stl'))
    record('closed_connected_exports',{'count':len(manifest['exports_sha256']),'PLA_print_contains_only_receivers':True})
    for family in ['daily','overflow']:
        f=C[family];h=f['width']/2;off=f['retention_offset_u'];rigid,leaf=components(family)
        sample=solid(read(ROOT/'exports'/f'{family}_slider_PETG.stl'));case_mesh=read(ROOT/'exports'/f'{family}_receiver_PLA.stl');case=solid(case_mesh)
        crop=cube([-.1,-30,-.1],[39,30,12]);r=rigid^crop
        assert abs((sample-(r+leaf)).volume())+abs(((r+leaf)-sample).volume())<.005
        d0=required_deflection(family,True);d1=required_deflection(family,False);assert d0==0
        assert abs((case^sample).volume())<1e-5 and abs((body^pose(rigid+leaf,family)).volume())<1e-5
        assert abs((lid^pose(rigid+leaf,family)).volume())<1e-5
        v=np.asarray(leaf.to_mesh().vert_properties)[:,:3]
        engagement=-float(v[:,1].min())-h-f['clearance'];assert 1.199<engagement<1.201
        seated_gap=leaf.min_gap(case,5);assert seated_gap>.19
        assert abs((sample.translate([.25,0,0])^case).volume())>.1
        assert abs((sample.translate([-4,0,0])^case).volume())>.1
        original=source(family);cavity=cube([3,-h+2.4,2.4],[39,h-2.4,30])-original
        wall=(original^relief_volume(family)).min_gap(cavity,10);assert wall>=2.4
        free=flex(leaf,d1,family)^cube([P['free_start_u']+off+.2,-h-5,-1],[40,h+5,9])
        assert abs((free^rigid).volume())<1e-5
        free_gap=free.min_gap(rigid,5);assert free_gap>.15
        # Measure the real frame above the hole, and its actual full web
        # immediately ahead of the opening, from exported triangle surfaces.
        ray=AxisRays(case_mesh,2,(-10,40));station=(P['pocket_u0']+P['pocket_u1'])/2+off
        vv=-(h+f['clearance']+.5)
        levels=ray.levels(station,vv);assert len(levels)==4,levels
        crown=float(levels[-1]-levels[-2]);assert crown>=4.1
        vy=AxisRays(case_mesh,1,(-40,40));sections=vy.levels(P['pocket_u0']+off-1,3)
        segments=sections.reshape(-1,2);near=segments[segments[:,1]<0]
        frame_width=float(near[-1,1]-near[-1,0]);assert frame_width>=3.299
        if family=='daily':
            across=vy.levels(station,3);assert not any(a<vv<b for a,b in across.reshape(-1,2))
        record(family+'_interface',{'actual_engagement_mm':engagement,'closed_preload_mm':d0,'closed_spring_gap_mm':seated_gap,
          'sliding_load_station_deflection_mm':d1,'free_leaf_gap_at_full_prescribed_bend_mm':free_gap,
          'remaining_pill_wall_gap_mm':wall,'window_crown_mm':crown,'full_frame_width_ahead_of_window_mm':frame_width,
          'closed_body_and_lid_overlap_mm3':0})
        # Include a touching closed hard stop via exact convex sweeps.
        remainder=r;stop_sweeps=[]
        for shoulder in shoulders(family):
            pts=np.asarray(shoulder.to_mesh().vert_properties)[:,:3]
            hull=solid(trimesh.convex.convex_hull(pts));assert abs(hull.volume()-shoulder.volume())<1e-4
            swept=solid(trimesh.convex.convex_hull(np.vstack([pts,pts+[-.02,0,0]])))
            overlap=abs((swept^case).volume());assert overlap<1e-5
            remainder=remainder-shoulder;stop_sweeps.append(overlap)
        def disp(t):
            if t<=1:return d1*t*t*(3-2*t)
            if t<=36:return d1
            if t<38:
                q=(t-36)/2;return d1*(1-q*q*(3-2*q))
            return 0.
        maxscale=float(np.max(p11.deflection_scale(v[:,0],family)))
        near=motion_certificate(remainder,case,lambda _,t:(remainder+flex(leaf,disp(t),family)).translate([-t,0,0]),lambda dt:(1+1.5*d1*maxscale)*dt/2,0,.02)
        fixed={0.:r+leaf,d1:r+flex(leaf,d1,family)}
        def posed(_,t):
            d=disp(t);a=fixed[d]if d in fixed else r+flex(leaf,d,family)
            return a.translate([-t,0,0])
        paths=[]
        for a,b,k in [(.02,1,1+1.5*d1*maxscale),(1,36,1),(36,38,1+.75*d1*maxscale),(38,43,1)]:
            paths.append(motion_certificate(sample,case,posed,lambda dt,k=k:k*dt/2,a,b))
        record(family+'_sample_removal',{'closed_stop_sweep_overlap_mm3':stop_sweeps,'near_seat':near,'continuous_prescribed_path':paths,
          'qualification':'Imposed bending path, not a contact-force or strain solution.'})
        for n in [family+'_receiver_PLA',family+'_slider_PETG']:
            m=read(ROOT/'exports'/f'{n}.stl');z=m.bounds[0,2]
            bad=(m.face_normals[:,2]<-2**-.5-.001)&(m.triangles[:,:,2].min(axis=1)>z+.21)
            assert not bad.any(),(n,int(sum(bad)))
        record(family+'_support_free_orientation',{'downward_faces_steeper_than_45_degrees_above_first_layer':0})
    report['status']='pass';report['source_sha256']={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in ['config.json','build.py','prepare.py','check_geometry.py','manifest.json','layouts.json']}
    (ROOT/'validation/geometry.json').write_text(json.dumps(report,indent=2)+'\n');print('Matched receiver checks passed.',flush=True)

if __name__=='__main__':main()
