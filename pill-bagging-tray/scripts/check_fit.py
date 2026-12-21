#!/usr/bin/env python3
"""Check gravity paths, seating, bag space, clips and the material-separated bed layouts."""
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from build import ROOT, executable, mesh_info


def volume(path):
    b=path.read_bytes(); result=0
    for i in range(struct.unpack_from("<I",b,80)[0]):
        f=struct.unpack_from("<12fH",b,84+50*i); a,c,d=f[3:6],f[6:9],f[9:12]
        result+=(a[0]*(c[1]*d[2]-c[2]*d[1])-a[1]*(c[0]*d[2]-c[2]*d[0])+a[2]*(c[0]*d[1]-c[1]*d[0]))/6
    return abs(result)


def export_checked(source, output, definitions):
    errors=[]
    for backend in ("Manifold","CGAL"):
        call=executable()+["--hardwarnings","--backend",backend,"--export-format","binstl"]
        for d in definitions: call += ["-D",d]
        p=subprocess.run(call+["-o",str(output),str(source)],capture_output=True,text=True)
        try:
            if p.returncode: raise RuntimeError(p.stdout+p.stderr)
            info=mesh_info(output)
            info["export_backend"]=backend
            return info
        except (ValueError,RuntimeError) as e: errors.append(str(e))
    raise RuntimeError("Both mesh exporters failed: "+"\n".join(errors))


def main():
    source=ROOT/"scad/pill_bagging_tray.scad"
    library=source.read_text().split('if(part=="tray") tray_print();')[0]
    report={"source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "physical_testing":"NOT PERFORMED","boolean_backend":"Manifold","empty_space_checks":{},"parameter_cases":{},
        "bag_layout_assumption":"Bags rotated front-to-back: 63.5 mm along Y and an assumed 24 mm filled thickness across X. Not flexible-film simulation.",
        "note":"Only grip pads intentionally interfere before elastic deflection. Contact checks are not FEA or a flow simulation."}
    with tempfile.TemporaryDirectory(prefix="single-edge-fit-") as td:
        td=Path(td)
        # Use the actual exported stand, which is now the whole second plate.
        stand=ROOT/"stl/02_retaining_stand_PLA.stl"
        info=mesh_info(stand)
        assert info["connected_components"]==1
        pre=library+f'\nmodule tray_mesh(){{translate([-tray_print_x,tray_print_y,0]) rotate([180,0,0]) import({json.dumps(str(ROOT/"stl/01_sorting_tray_7_days_PLA.stl"))});}}\n'
        pre+=f'module stand_mesh(){{translate([0,frame_d,rim_top]) rotate([180,0,0]) import({json.dumps(str(stand))});}}\n'
        pre+='module placed_tray(){translate([frame_margin,frame_margin,floor_h]) tray_mesh();}\n'
        pre+='module pouch_envelopes(){translate([frame_margin,frame_margin,floor_h]) for(i=[0:days-1]) at_outlet(i) translate([-bag_width/2,-bag_filled_thickness/2,-total_drop+bag_insertion-bag_height]) cube([bag_width,bag_filled_thickness,bag_height]);}\n'
        tests={
            "seven_clear_downward_flow_paths": 'intersection(){tray_mesh(); for(i=[0:days-1]) at_outlet(i) flow_void(0.4);}',
            "tray_fits_stand_bevel": 'intersection(){placed_tray(); stand_mesh();}',
            "continuous_level_sorting_area": 'intersection(){union(){placed_tray();stand_mesh();comb_native();} translate([frame_margin+18,frame_margin+row_y+mouth_w/2+2,floor_h+0.001]) cube([deck_w-23,deck_d-row_y-mouth_w/2-7,6]);}',
            "working_floor_solid_across_full_rectangle": 'difference(){translate([18,row_y+mouth_w/2+2,-0.2]) cube([deck_w-23,deck_d-row_y-mouth_w/2-7,0.2]);tray_mesh();}',
            "return_entry_floor_intact": 'difference(){pour_transform() translate([-4,-3,-0.2]) cube([2,6,0.2]);tray_mesh();}',
            "spout_fits_rim_recess": 'intersection(){pour_spout_native();union(){stand_mesh();placed_tray();comb_native();}}',
            "spout_entry_no_curb": 'intersection(){pour_spout_native();translate([frame_margin,frame_margin,floor_h]) pour_transform() translate([-0.1,-10,0.01]) cube([2,20,1]);}',
            "lower_return_corner_wall_intact": 'difference(){translate([1,frame_d-19,floor_h-pour_notch_depth-6]) cube([2,2,2]);stand_mesh();}',
            "clip_body_clear_funnels": 'intersection(){placed_tray();all_clips(false);}',
            "vertical_clip_insertion_arm_clearance": 'intersection(){placed_tray();for(d=[0:0.5:8]) translate([0,0,d]) all_clips(false);}',
            "clips_clear_stand": 'intersection(){stand_mesh();all_clips();}',
            "fore_aft_bags_clear_wall_panels": 'intersection(){stand_mesh();pouch_envelopes();}',
            "clips_and_sockets_clear_pill_paths": 'intersection(){union(){tray_mesh();translate([-frame_margin,-frame_margin,-floor_h]) all_clips();} for(i=[0:days-1]) at_outlet(i) flow_void(0.4);}',
            "blind_key_sockets_retain_solid_flow_web": 'difference(){for(i=[0:days-1]) at_outlet(i) translate([-24.2,-4.5,-8]) cube([1.2,9,5.8]);tray_mesh();}',
            "no_guides_project_into_bag_zone": 'difference(){intersection(){tray_mesh();translate([-1,-1,-total_drop+tip_chamfer+0.05])cube([deck_w+2,deck_d+2,total_drop-funnel_drop-tip_chamfer-0.1]);}for(i=[0:days-1])at_outlet(i)translate([0,0,-total_drop-1])linear_extrude(total_drop+2)capsule(neck_w+0.01,neck_d+0.01);}',
            "neck_has_no_clip_slot_in_bag_zone": 'difference(){for(i=[0:days-1])at_outlet(i)translate([0,0,-total_drop+tip_chamfer+0.1])linear_extrude(spout_length-tip_chamfer-0.2)difference(){capsule(neck_w-0.1,neck_d-0.1);capsule(throat_w+0.1,throat_d+0.1);}tray_mesh();}',
            "bag_film_insertion_sweep_clear": 'intersection(){tray_mesh();for(i=[0:days-1])at_outlet(i)translate([0,0,-total_drop-5])linear_extrude(bag_insertion+5)difference(){capsule(neck_w+1,neck_d+1);capsule(neck_w+0.12,neck_d+0.12);}}',
            "outer_wall_skin_continuous_through_collar": 'difference(){union(){translate([0.1,frame_d/2,collar_bottom-0.4])cube([0.2,8,1.2]);translate([frame_w-0.3,frame_d/2,collar_bottom-0.4])cube([0.2,8,1.2]);translate([frame_w/2,frame_d-0.3,collar_bottom-0.4])cube([8,0.2,1.2]);}stand_mesh();}',
            "side_arch_hand_access": 'intersection(){stand_mesh();translate([-1,side_arch_end_margin+14,8]) cube([frame_w+2,frame_d-2*side_arch_end_margin-28,28]);}',
            "divider_rack_clear_pockets_and_floor_grooves": 'intersection(){comb_native();union(){stand_mesh();placed_tray();}}',
            "divider_deliberate_release_path_clear": 'intersection(){union(){stand_mesh();placed_tray();}union(){for(a=[0:2:20])divider_release_pose(a);for(d=[0:0.5:divider_release_back])divider_release_pose(20,divider_release_pinch,d);}}',
        }
        def empty_check(item):
            name,scene=item; scad=td/(name+".scad"); out=td/(name+".stl")
            scad.write_text(pre+scene+"\n")
            p=subprocess.run(executable()+["--hardwarnings","--backend","Manifold","--export-format","binstl","-o",str(out),str(scad)],capture_output=True,text=True)
            log=p.stdout+p.stderr; empty="Current top level object is empty" in log
            v=volume(out) if out.exists() else 0
            if "ERROR:" in log or (not empty and (p.returncode or not out.exists())) or v>0.0001:
                raise RuntimeError(f"{name}: interference {v:.8f} mm3\n{log}")
            # Zero-volume coincident seat faces may produce a non-manifold
            # warning in the INTERSECTION artifact; production meshes are
            # checked separately and must be closed oriented solids.
            print(name+": pass",flush=True)
            return name,{"pass":True,"intersection_volume_mm3":round(v,7)}
        with ThreadPoolExecutor(max_workers=3) as pool:
            report["empty_space_checks"]=dict(pool.map(empty_check,tests.items()))
        scad=td/"clip_pad_contact.scad"; out=td/"clip_pad_contact.stl"
        scad.write_text(pre+'intersection(){placed_tray();all_clips();}\n')
        p=subprocess.run(executable()+["--hardwarnings","--backend","Manifold","--export-format","binstl","-o",str(out),str(scad)],capture_output=True,text=True)
        if p.returncode: raise RuntimeError(p.stdout+p.stderr)
        v=volume(out)
        if not 0.1<v<35: raise RuntimeError(f"Unexpected pad contact volume: {v}")
        report["unflexed_clip_pad_contact_volume_mm3"]=round(v,4)
        print(f"intentional pad contact: {v:.4f} mm3",flush=True)
        report["divider_lateral_capture"]={}
        for name,shift in [("left",[-0.7,0,0]),("right",[0.7,0,0]),("forward",[0,-0.7,0]),("backward",[0,0.7,0])]:
            scad=td/("capture_"+name+".scad"); out=scad.with_suffix(".stl")
            scad.write_text(pre+'intersection(){union(){placed_tray();stand_mesh();}translate('+json.dumps(shift)+')comb_native();}\n')
            p=subprocess.run(executable()+["--hardwarnings","--backend","Manifold","--export-format","binstl","-o",str(out),str(scad)],capture_output=True,text=True)
            if p.returncode or not out.exists():raise RuntimeError("Missing divider capture: "+name+"\n"+p.stderr)
            v=volume(out)
            if v<1:raise RuntimeError("Insufficient divider capture: "+name)
            report["divider_lateral_capture"][name]={"shift_mm":shift,"blocked_volume_mm3":round(v,4)}
        def value(name):
            return float(re.search(r"(?m)^"+re.escape(name)+r"\s*=\s*(-?[0-9.]+)\s*;",source.read_text()).group(1))
        key_gap=value("funnel_drop")+value("spout_length")-value("bag_insertion")-value("clip_head_t")-value("clip_key_depth")
        if key_gap<2:raise RuntimeError("Clip key would approach the bag mouth")
        report["clip_key_above_bag_mouth_mm"]=round(key_gap,2)
        collar_gap=value("funnel_drop")+value("spout_length")-value("bag_insertion")-value("clip_anchor_end")
        assert collar_gap>=4, "Upper anchor is too close to bag mouth"
        report["clip_anchor_above_bag_mouth_mm"]=round(collar_gap,2)
        print("divider retained in X and Y by its recessed seats: pass",flush=True)
        # Separate plates: stand/spout; divider liner/seven clips. Full XY
        # projections must leave >=3 mm between pieces, including tall pieces.
        pairs={"inserts_plate":[]}
        spout='translate([spout_layout_x,spout_layout_y,0]) pour_spout_print();'
        pairs["inserts_plate"].append(('comb_print();',spout))
        for i in range(7):
            ci=f'translate([clip_layout_x+{i}*clip_pitch_x,clip_layout_y,0]) clip_print();'
            pairs["inserts_plate"].append(('comb_print();',ci))
            pairs["inserts_plate"].append((spout,ci))
            for j in range(i):
                cj=f'translate([clip_layout_x+{j}*clip_pitch_x,clip_layout_y,0]) clip_print();'
                pairs["inserts_plate"].append((ci,cj))
        report["plate_3mm_xy_clearance"]={"rigid_plate":True}
        for name,items in pairs.items():
            scad=td/(name+'_clearance.scad'); out=scad.with_suffix('.stl')
            scenes=['intersection(){offset(delta=1.5)projection(){'+a+'}offset(delta=1.5)projection(){'+b+'}}' for a,b in items]
            scad.write_text(library+'\nlinear_extrude(1)union(){'+''.join(scenes)+'}\n')
            p=subprocess.run(executable()+["--hardwarnings","-o",str(out),str(scad)],capture_output=True,text=True)
            log=p.stdout+p.stderr
            if "Current top level object is empty" not in log or "ERROR:" in log or out.exists():
                raise RuntimeError(name+" clearance failed\n"+log)
            report["plate_3mm_xy_clearance"][name]=True
            print(name+" projected 3 mm clearance: pass",flush=True)
        for days,defs in [(1,[]),(2,["bag_width=76","bag_height=100","zipper_usable_width=70"])]:
            name=f"days_{days}"+("_larger_bag" if defs else "")
            report["parameter_cases"][name]={}
            for part in ("tray","rigid_plate","inserts_plate"):
                out=td/(name+"_"+part+".stl")
                info=export_checked(source,out,[f"days={days}",f'part="{part}"']+defs)
                expected={"tray":1,"rigid_plate":1,"inserts_plate":days+2}[part]
                if info["connected_components"]!=expected: raise RuntimeError("Unexpected parameter part count")
                report["parameter_cases"][name][part]={"pass":True,"size_mm":info["size_mm"],"export_backend":info["export_backend"]}
            print(name+": valid tray, rigid plate and insert plate meshes",flush=True)
    (ROOT/"validation/fit.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__": main()
