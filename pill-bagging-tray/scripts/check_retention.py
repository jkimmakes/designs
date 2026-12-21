#!/usr/bin/env python3
"""Measure exported latch engagement and idealized broad-cheek insertion."""
import hashlib,json,struct,subprocess,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from build import ROOT,executable,mesh_info
from check_fit import volume


def mesh_library():
    source=ROOT/'scad/pill_bagging_tray.scad';h=hashlib.sha256(source.read_bytes()).hexdigest()
    manifest=json.loads((ROOT/'validation/meshes.json').read_text());assert manifest['source_sha256']['scad/pill_bagging_tray.scad']==h
    files=['stl/01_sorting_tray_7_days_PLA.stl','stl/02_retaining_stand_PLA.stl','individual-parts/divider_insert_PETG.stl','individual-parts/wide_latch_spout_PETG.stl','optional-fit-test/spout_receiver_trial_PLA.stl']
    hashes={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest()for f in files};assert all(hashes[f]==manifest['meshes'][f]['sha256']for f in files)
    lib=source.read_text().split('if(part=="tray") tray_print();')[0];q=lambda f:json.dumps(str(ROOT/f))
    lib+='\nmodule stand_mesh(){translate([0,frame_d,rim_top])rotate([180,0,0])import('+q(files[1])+');}\n'
    lib+='module tray_mesh(){translate([frame_margin,frame_margin,floor_h])translate([-tray_print_x,tray_print_y,0])rotate([180,0,0])import('+q(files[0])+');}\n'
    lib+='module divider_mesh(){translate([liner_outer_inset,liner_end_y,comb_top])rotate([180,0,0])import('+q(files[2])+');}\n'
    lib+='module spout_mesh(d=0){translate([frame_margin,frame_margin,floor_h])pour_transform()translate([d,0,0])rotate([0,-90,0])translate([-spout_print_base,-spout_print_v,-return_spout_length])import('+q(files[3])+');}\n'
    lib+='module coupon_mesh(){translate([-1,frame_d-62,floor_h-28])translate([0,63,rim_h+28])rotate([180,0,0])import('+q(files[4])+');}\n'
    lib+='module latch_regions(){for(side=[0,1])at_mount_wall(side)translate([latch_cheek_inside+latch_seat_clearance-0.01,latch_y-6,latch_z-4])cube([3,12,8]);}\n'
    return lib,h,hashes


def main():
    lib,h,hashes=mesh_library()
    clear={
      'exported_divider_seats':'intersection(){divider_mesh();union(){stand_mesh();tray_mesh();}}',
      'exported_spout_seats':'intersection(){spout_mesh();union(){stand_mesh();tray_mesh();}}',
      'trial_receiver_fits_spout':'intersection(){spout_mesh();coupon_mesh();}',
    }
    for p in [0,.5,1,1.5,2,2.7]:clear[f'divider_pinch_{p}']=f'intersection(){{comb_native({p});union(){{stand_mesh();tray_mesh();}}}}'
    for a in range(0,21,2):clear[f'divider_tilt_{a}']=f'intersection(){{divider_release_pose({a});union(){{stand_mesh();tray_mesh();}}}}'
    for d in [.5,1,1.5,2]:clear[f'divider_clear_front_ledge_{d}']=f'intersection(){{divider_release_pose(20,divider_release_pinch,{d});union(){{stand_mesh();tray_mesh();}}}}'
    for z in [0,2,6,12]:clear[f'divider_lift_after_release_{z}']=f'intersection(){{divider_release_pose(20,divider_release_pinch,divider_release_back,{z});union(){{stand_mesh();tray_mesh();}}}}'
    for d in [0,.1,.2,.3,.4,.5,.6,.7,.8,1,1.5,2,3,4,6,8,12]:
        clear[f'broad_cheeks_deflected_insertion_{d}']=f'intersection(){{spout_insert_pose({d},latch_install_flex);union(){{stand_mesh();tray_mesh();}}}}'
    for flex in [0,.2,.4,.6,.8]:clear[f'cheeks_recover_in_seats_{flex}']=f'intersection(){{pour_spout_native({flex});union(){{stand_mesh();tray_mesh();}}}}'
    clear['trial_receiver_deflected_insertion']='intersection(){coupon_mesh();for(d=[0:.2:12])spout_insert_pose(d,latch_install_flex);}'
    blocked={
      'front_ledge_blocks_divider_lift':'intersection(){translate([0,0,.7])divider_mesh();stand_mesh();translate([0,0,floor_h])cube([frame_w,10,15]);}',
      'side_ledges_block_divider_lift':'intersection(){translate([0,0,.7])divider_mesh();stand_mesh();translate([0,50,floor_h])cube([frame_w,25,15]);}',
      'enclosed_holes_capture_latches_on_lift':'intersection(){translate([0,0,.7])spout_mesh();stand_mesh();latch_regions();}',
      'latches_obstruct_outward_path_at_0_6mm':'intersection(){spout_mesh(.6);stand_mesh();latch_regions();}',
    }
    report={'source_sha256':h,'mesh_sha256':hashes,'physical_testing':'NOT PERFORMED',
      'method':'Seated fit and obstructed lift/outward motion use exported STL triangles. Only insertion/recovery of the broad PETG spout cheeks and divider release use idealized deflected CAD against exported rigid parts. Latch overlap is measured in the actual wall-hole regions, excluding support from the rest of the rebate. This is geometric capture, not a force, fracture or elastic-recovery prediction.',
      'clearance_checks':{},'blocked_motion_checks':{},
      'motion_assumptions':{'divider_tip_inward_motion_each_side_mm':2.7,'divider_tilt_deg':20,'divider_rearward_motion_mm':2,'maximum_idealized_spout_cheek_outward_deflection_mm':.8,'spout_installation':'Stand, tray, then push spout diagonally into the wall rebates. Broad PETG cheeks deflect to pass the receiver edges and recover with integral catches in enclosed holes. One-time installation is intended.'},'all_checks_passed':False}
    with tempfile.TemporaryDirectory(prefix='pill-inset-latch-')as td:
        td=Path(td)
        def check(item):
            name,scene,expect=item;p=td/(name+'.scad');o=p.with_suffix('.stl');p.write_text(lib+scene)
            result=subprocess.run(executable()+['--backend','Manifold','--export-format','binstl','-o',str(o),str(p)],capture_output=True,text=True)
            log=result.stdout+result.stderr;vv=volume(o)if o.exists()else 0;empty='Current top level object is empty'in log
            ok=vv>(.05 if'latches_'in name else .5)if expect else vv<.0001
            if 'ERROR:'in log or(result.returncode and not empty)or not ok:raise RuntimeError(f'{name}: {vv:.7f} mm3\n'+log)
            print(name+': pass',flush=True);return name,{'pass':True,'intersection_volume_mm3':round(vv,7)},expect
        jobs=[(n,s,False)for n,s in clear.items()]+[(n,s,True)for n,s in blocked.items()]
        with ThreadPoolExecutor(max_workers=3)as pool:
            for name,result,blocked_motion in pool.map(check,jobs):report['blocked_motion_checks'if blocked_motion else'clearance_checks'][name]=result
    # The deflection model must remain a connected solid, not disconnected
    # catches moved independently through an otherwise impossible insertion.
    with tempfile.TemporaryDirectory(prefix='pill-flex-connectivity-')as td:
        p=Path(td)/'deflected.scad';out=p.with_suffix('.stl')
        p.write_text(lib+'pour_spout_native(latch_install_flex);')
        result=subprocess.run(executable()+['--backend','Manifold','--export-format','binstl','-o',str(out),str(p)],capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
        # This auxiliary, idealized bend can produce exact zero-area facets at
        # its bevel intersections after float32 STL export. Remove only faces
        # with literally identical vertices, then require a closed oriented
        # single solid with the same strict validator as the production parts.
        # Production exports are never cleaned or exempted from validation.
        data=out.read_bytes();count=struct.unpack_from('<I',data,80)[0]
        assert len(data)==84+50*count
        records=[]
        for i in range(count):
            record=data[84+i*50:84+(i+1)*50];f=struct.unpack('<12fH',record)
            if len({tuple(f[j:j+3])for j in [3,6,9]})==3:records.append(record)
        removed=count-len(records)
        out.write_bytes(data[:80]+struct.pack('<I',len(records))+b''.join(records))
        info=mesh_info(out)
        assert info['connected_components']==1,info
        report['idealized_deflected_spout_connected_components']=1
        report['idealized_diagnostic_exact_zero_area_facets_removed']=removed
    report['all_checks_passed']=True;(ROOT/'validation/retention.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':main()
