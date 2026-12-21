#!/usr/bin/env python3
"""Make no-brim 3MF/STL plates and native inspection scenes from actual exports."""
from layout_tools import *

def main():
    c=load();s=c['scoop'];h=c['hinge'];W=body_width(c);D=c['depth'];ay=D+h['axis_y_offset'];az=h['axis_z']
    assert c['days']==7,'Arranged plates currently qualify the seven-day default.'
    for n in ['renders','validation','fit-prints','production-preview']:(ROOT/n).mkdir(exist_ok=True)
    black=[place(read('trial_body'),2,2)]
    black += [place(read(f'day_{i:02}'),115+j*40,2)for j,i in enumerate([2,3,4])]
    black += [place(m,2+j*60,179)for j,m in enumerate(sorted(read('hinge_bores').split(),key=lambda m:m.centroid[0]))]
    black += [place(read('overflow_fit_body'),115,104),place(read('overflow_gate'),153,110),place(read('overflow_tray'),175,110)]
    clear=[place(m,2+j*60,2,True)for j,m in enumerate(sorted(read('hinge_lid_bores').split(),key=lambda m:m.centroid[0]))]
    scoop_plate=[place(read(f'day_{i+1:02}'),2+(i%4)*40,2+(i//4)*98)for i in range(7)]
    scoop_plate += [place(read('overflow_tray'),176,2),place(read('overflow_gate'),182,64)]
    jobs=[save_job(ROOT/'fit-prints/01_dock_hinge_overflow_BLACK_PLA.stl',black),
          save_job(ROOT/'fit-prints/02_hinge_samples_CLEAR_PLA.stl',clear),
          save_job(ROOT/'production-preview/01_body_BLACK_PLA.stl',[place(read('body'),2,2)]),
          save_job(ROOT/'production-preview/02_seven_scoops_and_overflow_BLACK_PLA.stl',scoop_plate),
          save_job(ROOT/'production-preview/03_lid_CLEAR_PLA.stl',[place(read('lid'),2,2,True)])]
    (ROOT/'layouts.json').write_text(json.dumps(jobs,indent=2)+'\n')
    source=f'''// Inspection only: every displayed part is an actual exported mesh.
scene=is_undef(scene)?"assembly":scene;
angle=is_undef(angle)?0:angle;
W={W}; D={D}; ay={ay}; az={az}; sz={s['z']};
function cx(i)={c['side_margin']}+(i+.5)*{c['day_pitch']};
module body(){{color([.12,.12,.13])import("exports/body.stl");}}
module scoop(i){{color([.28,.28,.3])import(str("exports/day_",i<10?"0":"",i,".stl"));}}
module lid(a=110,alpha=.25){{color([.6,.8,.88,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}}
module gate(){{color([.2,.2,.22])import("exports/overflow_gate.stl");}}
module tray(){{color([.22,.22,.24])import("exports/overflow_tray.stl");}}
module assembly(a=110,withdraw=true){{
 body();gate();for(i=[1:7])translate([cx(i-1),withdraw?(i==3?-26:i==6?-100:0):0,sz])scoop(i);
 lid(a);color([.6,.6,.62])import("exports/axles.stl");
}}
if(scene=="assembly")assembly();
if(scene=="closed")assembly(0,false);
if(scene=="top"){{body();gate();for(i=[1:7])translate([cx(i-1),0,sz])scoop(i);}}
if(scene=="overflow"){{body();tray();translate([0,0,20])gate();}}
if(scene=="overflow_open"){{body();tray();}}
if(scene=="scoop")scoop(3);
if(scene=="scoop_compare"){{color([.55,.55,.57])import("../redesign/exports/day_03.stl");translate([45,0,0])scoop(3);}}
if(scene=="recess_section"){{
 color([.2,.2,.22])render()intersection(){{import("exports/body.stl");translate([W/2-.35,-1,0])cube([.7,D+20,50]);}}
 color([.45,.45,.47])translate([cx(3),0,sz])render()intersection(){{import("exports/day_04.stl");translate([-.35,-1,0])cube([.7,100,25]);}}
}}
if(scene=="cove_section"){{body();gate();}}
if(scene=="rear_clearance"){{
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");translate([W*.65-.4,D-18,20])cube([.8,40,30]);}}
 color([.4,.65,.8])render()intersection(){{
  translate([0,ay,az])rotate([-angle,0,0])translate([0,-ay,-az])import("exports/lid.stl");
  translate([W*.65-.4,D-18,20])cube([.8,40,40]);
 }}
}}
if(scene=="hinge"){{
 color([.15,.15,.17])render()intersection(){{import("exports/body.stl");translate([-1,D-14,22])cube([W+2,34,25]);}}
 color([.4,.65,.8])render()intersection(){{import("exports/lid.stl");translate([-1,D-14,22])cube([W+2,34,25]);}}
 color([.7,.7,.72])import("exports/axles.stl");
}}
if(scene=="grip"){{
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");translate([-1,8,18])cube([22,44,26]);}}
 color([.4,.65,.8])render()intersection(){{import("exports/lid.stl");translate([-1,8,18])cube([22,44,26]);}}
}}
if(scene=="black_plate")color([.25,.25,.27])import("production-preview/02_seven_scoops_and_overflow_BLACK_PLA.stl");
if(scene=="fit_plate")color([.25,.25,.27])import("fit-prints/01_dock_hinge_overflow_BLACK_PLA.stl");
'''
    (ROOT/'inspection.scad').write_text(source)
    sources=['config.json','design.py','surfaces.py','organizer.scad','parameters.scad','prepare.py','layout_tools.py','inspection.scad','raw/scoop.stl','raw/guides.stl']
    manifest={'prototype':c['prototype'],'status':'UNPRINTED P4 PROTOTYPE','source_hashes':{n:sha(ROOT/n)for n in sources},'exports':{},'layouts':jobs,'axles':{'count':1,'nominal_d_mm':h['shaft_d'],'finished_between_head_faces_mm':axle_length(c),'rough_cut_before_forming_ends_mm':axle_length(c)+6,'hinge_groups':hinge_groups(c),'physical_fit':'UNTESTED'}}
    for p in sorted((ROOT/'exports').glob('*.stl')):
        m=trimesh.load_mesh(p,process=True);manifest['exports'][p.name]={'sha256':sha(p),'bounds_mm':m.bounds.tolist(),'components':len(m.split()),'watertight':bool(m.is_watertight),'winding_consistent':bool(m.is_winding_consistent),'volume_mm3':float(m.volume)}
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Prepared 3 production jobs and 2 optional fit plates, all with no brim.')
if __name__=='__main__':main()
