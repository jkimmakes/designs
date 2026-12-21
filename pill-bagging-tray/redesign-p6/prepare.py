#!/usr/bin/env python3
"""Arrange final P6 exports without brims; create actual-mesh inspection views."""
from layout_tools import *
from design import hinge_intervals
def main():
    c=load();s=c['scoop'];h=c['hinge'];o=c['overflow'];W=body_width(c);D=c['depth'];ay=D+h['axis_y_offset'];az=h['axis_z']
    assert c['days']==7
    for n in ['renders','validation','fit-prints','production-preview']:(ROOT/n).mkdir(exist_ok=True)
    standing=read('overflow_drawer');standing.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0]))
    black=[place(read('overflow_fit_body'),2,2),place(standing,80,2),place(read('day_03'),154,2)]
    black += [place(m,2+j*(coupon_width(c)+3),110)for j,m in enumerate(sorted(read('hinge_bores').split(),key=lambda m:m.centroid[0]))]
    clear=[place(m,2+j*(coupon_width(c)+3),2,True)for j,m in enumerate(sorted(read('hinge_lid_bores').split(),key=lambda m:m.centroid[0]))]
    scoops=[place(read(f'day_{i+1:02}'),2+(i%4)*40,2+(i//4)*98)for i in range(7)]+[place(standing,176,2)]
    bounds=np.array([[-.1,o['start_y']+o['opening_length']/2-o['drawer_width']/2-o['lip_proud']+.1,o['pocket_floor_z']+.1],[o['pocket_end_x']-.2,o['start_y']+o['opening_length']/2+o['drawer_width']/2+o['lip_proud']-.1,o['cap_cut_floor_z']-o['exit_floor_t']+.5]])
    enforcer=trimesh.creation.box(bounds[1]-bounds[0]);enforcer.apply_translation(bounds.mean(axis=0))
    def enforcer_at(part):
        q=enforcer.copy();q.apply_translation(np.array([2,2,0])-read(part).bounds[0]);return q
    neck_bounds=np.array([[3.4,o['start_y']+.4,c['wall_top']-c['enclosure']['side_overlap']+.05],[4.1,o['start_y']+o['opening_length']-.4,c['wall_top']+.1]])
    neck=trimesh.creation.box(neck_bounds[1]-neck_bounds[0]);neck.apply_translation(neck_bounds.mean(axis=0));neck.apply_transform(trimesh.transformations.rotation_matrix(-np.pi/2,[0,1,0]))
    def neck_at(x):
        q=neck.copy();q.apply_translation(np.array([x,2,0])-standing.bounds[0]);return q
    jobs=[save_job(ROOT/'fit-prints/01_drawer_and_hinge_BLACK_PLA.stl',black,{1:[enforcer_at('overflow_fit_body')],2:[neck_at(80)]}),save_job(ROOT/'fit-prints/02_hinge_CLEAR_PLA.stl',clear),save_job(ROOT/'production-preview/01_body_BLACK_PLA.stl',[place(read('body'),2,2)],{1:[enforcer_at('body')]}),save_job(ROOT/'production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl',scoops,{8:[neck_at(176)]}),save_job(ROOT/'production-preview/03_lid_CLEAR_PLA.stl',[place(read('lid'),2,2,True)])]
    for j,roles in zip(jobs,[['drawer_bay','drawer_rebate'],[],['drawer_bay'],['drawer_rebate'],[]]):j['support_roles']=roles
    (ROOT/'layouts.json').write_text(json.dumps(jobs,indent=2)+'\n')
    scene=f'''// Inspection only: imports actual final exported meshes.
scene=is_undef(scene)?"assembly":scene; angle=is_undef(angle)?0:angle;
W={W}; D={D}; ay={ay}; az={az}; cy={o['start_y']+o['opening_length']/2};
function cx(i)={c['side_margin']}+(i+.5)*{c['day_pitch']};
module body(){{color([.13,.13,.15])import("exports/body.stl");}}
module drawer(t=0,z=0){{color([.33,.33,.36])translate([-t,0,z])import("exports/overflow_drawer.stl");}}
module lid(a=110,alpha=.25){{color([.6,.8,.88,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}}
module scoops(){{for(i=[1:7])color([.26,.26,.29])translate([cx(i-1),0,{s['z']}])import(str("exports/day_",i<10?"0":"",i,".stl"));}}
if(scene=="assembly"){{body();scoops();drawer({o['open_travel']});lid();color([.7,.7,.72])import("exports/axles.stl");}}
if(scene=="closed"){{body();scoops();drawer();lid(0);}}
if(scene=="drawer_open"){{body();scoops();drawer({o['open_travel']});}}
if(scene=="drawer_closed"){{body();scoops();drawer();}}
if(scene=="drawer_removed")drawer();
if(scene=="drawer_section"||scene=="drawer_section_closed"){{
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");translate([-1,cy-.4,0])cube([90,.8,45]);}}
 color([.45,.45,.49])render()intersection(){{translate([scene=="drawer_section"?-{o['open_travel']}:0,0,0])import("exports/overflow_drawer.stl");translate([-70,cy-.4,0])cube([150,.8,45]);}}
}}
if(scene=="lip_section"||scene=="lip_section_open"){{
 sx=scene=="lip_section"?16:7;
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");translate([sx,cy-26,0])cube([.8,52,40]);}}
 color([.45,.45,.49])render()intersection(){{translate([scene=="lip_section"?0:-{o['open_travel']},0,0])import("exports/overflow_drawer.stl");translate([sx,cy-26,0])cube([.8,52,40]);}}
}}
if(scene=="hinge"){{
 color([.15,.15,.17])render()intersection(){{import("exports/body.stl");translate([-1,D-14,22])cube([W+2,34,25]);}}
 color([.4,.65,.8])render()intersection(){{import("exports/lid.stl");translate([-1,D-14,22])cube([W+2,34,25]);}}
 color([.7,.7,.72])import("exports/axles.stl");
}}
if(scene=="rear_clearance"){{
 color([.18,.18,.2])render()intersection(){{import("exports/body.stl");translate([W*.65-.4,D-18,20])cube([.8,40,30]);}}
 color([.4,.65,.8])render()intersection(){{translate([0,ay,az])rotate([-angle,0,0])translate([0,-ay,-az])import("exports/lid.stl");translate([W*.65-.4,D-18,20])cube([.8,40,40]);}}
}}
if(scene=="fit_plate")color([.25,.25,.28])import("fit-prints/01_drawer_and_hinge_BLACK_PLA.stl");
if(scene=="scoop_plate")color([.25,.25,.28])import("production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl");
'''
    (ROOT/'inspection.scad').write_text(scene)
    sources=['config.json','design.py','surfaces.py','organizer.scad','parameters.scad','prepare.py','layout_tools.py','inspection.scad','raw/scoop.stl','raw/guides.stl','raw/overflow_drawer_bowl.stl']
    m={'prototype':c['prototype'],'status':'UNPRINTED P6 PROTOTYPE','source_hashes':{n:sha(ROOT/n)for n in sources},'exports':{},'layouts':jobs,'hinge_intervals_mm':hinge_intervals(c),'filament_axle':{'count':1,'d_mm':h['shaft_d'],'finished_between_heads_mm':axle_length(c),'rough_cut_mm':axle_length(c)+6}}
    for p in sorted((ROOT/'exports').glob('*.stl')):
        q=trimesh.load_mesh(p,process=True);m['exports'][p.name]={'sha256':sha(p),'bounds_mm':q.bounds.tolist(),'components':len(q.split()),'watertight':bool(q.is_watertight),'winding_consistent':bool(q.is_winding_consistent),'volume_mm3':float(q.volume)}
    (ROOT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n');print('Prepared three production and two fit plates, zero brim.',flush=True)
if __name__=='__main__':main()
