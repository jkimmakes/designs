#!/usr/bin/env python3
"""Native CAD views that show the one-edge workflow and fore-aft bag layout."""
import argparse
import subprocess
import tempfile
from pathlib import Path
from build import ROOT, executable


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--view",action="append",help="Render only a named view; may be repeated")
    args=parser.parse_args()
    source=ROOT/"scad/pill_bagging_tray.scad"
    library=source.read_text().split('if(part=="tray") tray_print();')[0]
    (ROOT/"renders").mkdir(exist_ok=True)
    spout_scene='color([0.30,0.49,0.53])intersection(){stand_native();translate([-12,deck_d-65,floor_h-29])cube([90,95,44]);}color([0.84,0.87,0.81])intersection(){tray_in_stand();translate([-12,deck_d-65,floor_h-29])cube([90,95,44]);}color([0.18,0.48,0.62])pour_spout_native();'
    views=[
        ("assembly","assembly();","380,-460,330,121,83,65"),
        ("working_surface","assembly();","121,-180,850,121,83,70"),
        ("bag_orientation","assembly();","420,-320,230,121,65,60"),
        ("second_print",'color([0.30,0.49,0.53]) rigid_plate();',"300,420,500,121,83,50"),
        ("third_print",'color([0.40,0.62,0.64]) comb_print();color([0.18,0.48,0.62]) translate([clip_layout_x,clip_layout_y,0])clip_plate();color([0.18,0.48,0.62])translate([spout_layout_x,spout_layout_y,0])pour_spout_print();',"300,360,440,119,59,6"),
        ("divider_insert",'color([0.40,0.62,0.64]) comb_native();',"340,-340,390,121,50,125"),
        ("clip_attachment",'color([0.84,0.87,0.81]) fit_sample();color([0.18,0.48,0.62]) translate([0,0,12]) clip_native();',"-120,-180,60,-10,0,-18"),
        ("clip_seated",'color([0.84,0.87,0.81]) fit_sample();color([0.18,0.48,0.62]) clip_native();',"-120,-180,30,-10,0,-18"),
        ("loose_clip",'color([0.18,0.48,0.62]) clip_print();',"60,-85,65,0,21,6"),
        ("spout_print",'color([0.18,0.48,0.62])pour_spout_print();',"100,-100,90,21,47,25"),
        ("receiver_print",'color([0.30,0.49,0.53])spout_receiver_fit_sample();',"120,-130,100,32,32,18"),
        ("spout_outlet",'color([0.18,0.48,0.62]) pour_spout_local();',"120,-110,75,20,20,5"),
        ("clip_side",'color([0.84,0.87,0.81]) fit_sample();color([0.18,0.48,0.62]) clip_native();',"0,-220,-5,-15,0,-20"),
        ("bare_neck",'color([0.84,0.87,0.81]) fit_sample();',"-120,-180,-80,-10,0,-18"),
        ("spout_top",spout_scene,"5,150,500,5,150,120"),
        ("spout_left",spout_scene,"-220,200,145,5,150,120"),
        ("spout_right",spout_scene,"-50,400,145,5,150,120"),
        ("return_lip",'assembly();',"-160,340,250,25,150,110"),
        ("spout_detail",spout_scene,"-100,300,250,5,150,120"),
        ("divider_seating",'color([0.30,0.49,0.53]) intersection(){stand_native();translate([-1,-1,floor_h-8])cube([frame_w+2,frame_d+2,22]);}color([0.84,0.87,0.81]) intersection(){tray_in_stand();translate([-1,-1,floor_h-8])cube([frame_w+2,frame_d+2,22]);}color([0.40,0.62,0.64])divider_release_pose(20,divider_release_pinch,divider_release_back,12);',"340,-340,390,121,50,125"),
        ("rim_section",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-1,45,floor_h-5])cube([30,25,18]);}intersection(){color([0.84,0.87,0.81])tray_in_stand();translate([-1,45,floor_h-5])cube([30,25,18]);}intersection(){color([0.40,0.62,0.64])comb_native();translate([-1,45,floor_h-5])cube([30,25,18]);}',"-60,-10,175,8,55,125"),
        ("border_end",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-1,liner_end_y-14,floor_h-4])cube([35,35,17]);}color([0.84,0.87,0.81])intersection(){tray_in_stand();translate([-1,liner_end_y-14,floor_h-4])cube([35,35,17]);}color([0.40,0.62,0.64])intersection(){comb_native();translate([-1,liner_end_y-14,floor_h-4])cube([35,35,17]);}',"70,-50,180,12,70,126"),
        ("lip_section",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,40,floor_h-3])cube([14,16,17]);}color([0.88,0.65,0.28])intersection(){comb_native();translate([-2,40,floor_h-3])cube([14,16,17]);}',"-55,-10,165,4,48,128"),
        ("front_retainer",'color([0.30,0.49,0.53])intersection(){stand_native();translate([frame_w/2-10,-2,floor_h-1])cube([20,14,15]);}color([0.88,0.65,0.28])intersection(){comb_native();translate([frame_w/2-10,-2,floor_h-1])cube([20,14,15]);}',"260,-40,165,121,5,128"),
        ("side_retainer",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,63,floor_h-2])cube([14,4,16]);}color([0.88,0.65,0.28])intersection(){comb_native();translate([-2,63,floor_h-2])cube([14,4,16]);}',"45,15,150,4,65,128"),
        ("divider_release",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,-2,floor_h-4])cube([frame_w+4,frame_d+4,18]);}color([0.84,0.87,0.81])tray_in_stand();color([0.40,0.62,0.64])divider_release_pose(20,divider_release_pinch,0,0);',"340,-340,390,121,65,130"),
        ("spout_underside",'color([0.18,0.48,0.62])pour_spout_local();',"-70,-110,-100,0,0,-5"),
        ("wall_rebate",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,latch_y-15,floor_h-22])cube([20,38,27]);}',"-130,75,145,4,122,113"),
        ("inset_cheeks",'color([0.18,0.48,0.62])pour_spout_native();',"-100,210,50,4,145,112"),
        ("latch_section",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-4,latch_y-0.4,latch_z-10])cube([19,0.8,22]);}color([0.18,0.48,0.62])intersection(){pour_spout_native();translate([-4,latch_y-0.4,latch_z-10])cube([19,0.8,22]);}',"5,0,112,5,118,112"),
        ("spout_install",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,deck_d-65,floor_h-29])cube([75,80,44]);}color([0.84,0.87,0.81])intersection(){tray_in_stand();translate([-2,deck_d-65,floor_h-29])cube([75,80,44]);}color([0.18,0.48,0.62])spout_insert_pose(7,latch_install_flex);',"-120,330,240,18,142,112"),
        ("latch_inside",'color([0.30,0.49,0.53])intersection(){stand_native();translate([-2,latch_y-15,floor_h-22])cube([20,35,27]);}color([0.18,0.48,0.62])pour_spout_native();',"100,80,100,5,122,113"),
        ("assembly_step_1_walls",'color([0.30,0.49,0.53])stand_native();',"380,-460,330,121,83,65"),
        ("assembly_step_2_tray",'color([0.30,0.49,0.53])stand_native();color([0.84,0.87,0.81])tray_in_stand();',"380,-460,330,121,83,65"),
        ("assembly_step_3_spout",'color([0.30,0.49,0.53])stand_native();color([0.84,0.87,0.81])tray_in_stand();color([0.18,0.48,0.62])pour_spout_native();',"-160,340,250,25,150,110"),
        ("spout_fit_sample",'color([0.30,0.49,0.53])spout_trial_native();color([0.18,0.48,0.62])pour_spout_native();',"-100,300,230,15,140,115"),

        ("tray_only_top",'color([0.84,0.87,0.81])tray_native();',"350,-300,300,116,78,-12"),
        ("tray_only_underside",'color([0.84,0.87,0.81])tray_native();',"350,-300,-290,116,78,-12"),
        ("receiver_top",'color([0.84,0.87,0.81])intersection(){tray_native();translate([6,-1,-28])cube([28,80,30]);}',"-60,-100,60,20,30,-8"),
        ("receiver_section",'color([0.84,0.87,0.81])intersection(){fit_sample();translate([-50,-0.3,-26])cube([90,0.6,30]);}',"-12,-200,5,-12,0,-11"),
        ("return_corner_underside",'color([0.84,0.87,0.81])intersection(){tray_native();translate([-1,deck_d-50,-floor_t-1])cube([65,55,12]);}',"-80,250,-80,20,145,-1"),
    ]
    if args.view:
        unknown=set(args.view)-{v[0] for v in views}
        if unknown: parser.error("Unknown view: "+", ".join(sorted(unknown)))
        views=[v for v in views if v[0] in args.view]
    with tempfile.TemporaryDirectory(prefix="single-edge-render-") as td:
        for name,scene,camera in views:
            view=Path(td)/(name+".scad");view.write_text(library+"\n"+scene+"\n")
            call=executable()+["--hardwarnings","--backend","Manifold","--imgsize","1800,1300","--viewall","--autocenter",
                "--projection","o","--camera",camera,"--colorscheme","Tomorrow","--render","true"]
            if name=="working_surface":call += ["-D","show_bags=false"]
            subprocess.run(call+["-o",str(ROOT/"renders"/(name+".png")),str(view)],check=True)
            print("Rendered "+name,flush=True)


if __name__=="__main__":main()
