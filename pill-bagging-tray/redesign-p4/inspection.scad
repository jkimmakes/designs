// Inspection only: every displayed part is an actual exported mesh.
scene=is_undef(scene)?"assembly":scene;
angle=is_undef(angle)?0:angle;
W=244.0; D=188; ay=195; az=34; sz=3.3;
function cx(i)=4.75+(i+.5)*33.5;
module body(){color([.12,.12,.13])import("exports/body.stl");}
module scoop(i){color([.28,.28,.3])import(str("exports/day_",i<10?"0":"",i,".stl"));}
module lid(a=110,alpha=.25){color([.6,.8,.88,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}
module gate(){color([.2,.2,.22])import("exports/overflow_gate.stl");}
module tray(){color([.22,.22,.24])import("exports/overflow_tray.stl");}
module assembly(a=110,withdraw=true){
 body();gate();for(i=[1:7])translate([cx(i-1),withdraw?(i==3?-26:i==6?-100:0):0,sz])scoop(i);
 lid(a);color([.6,.6,.62])import("exports/axles.stl");
}
if(scene=="assembly")assembly();
if(scene=="closed")assembly(0,false);
if(scene=="top"){body();gate();for(i=[1:7])translate([cx(i-1),0,sz])scoop(i);}
if(scene=="overflow"){body();tray();translate([0,0,20])gate();}
if(scene=="overflow_open"){body();tray();}
if(scene=="scoop")scoop(3);
if(scene=="scoop_compare"){color([.55,.55,.57])import("../redesign/exports/day_03.stl");translate([45,0,0])scoop(3);}
if(scene=="recess_section"){
 color([.2,.2,.22])render()intersection(){import("exports/body.stl");translate([W/2-.35,-1,0])cube([.7,D+20,50]);}
 color([.45,.45,.47])translate([cx(3),0,sz])render()intersection(){import("exports/day_04.stl");translate([-.35,-1,0])cube([.7,100,25]);}
}
if(scene=="cove_section"){body();gate();}
if(scene=="rear_clearance"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([W*.65-.4,D-18,20])cube([.8,40,30]);}
 color([.4,.65,.8])render()intersection(){
  translate([0,ay,az])rotate([-angle,0,0])translate([0,-ay,-az])import("exports/lid.stl");
  translate([W*.65-.4,D-18,20])cube([.8,40,40]);
 }
}
if(scene=="hinge"){
 color([.15,.15,.17])render()intersection(){import("exports/body.stl");translate([-1,D-14,22])cube([W+2,34,25]);}
 color([.4,.65,.8])render()intersection(){import("exports/lid.stl");translate([-1,D-14,22])cube([W+2,34,25]);}
 color([.7,.7,.72])import("exports/axles.stl");
}
if(scene=="grip"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([-1,8,18])cube([22,44,26]);}
 color([.4,.65,.8])render()intersection(){import("exports/lid.stl");translate([-1,8,18])cube([22,44,26]);}
}
if(scene=="black_plate")color([.25,.25,.27])import("production-preview/02_seven_scoops_and_overflow_BLACK_PLA.stl");
if(scene=="fit_plate")color([.25,.25,.27])import("fit-prints/01_dock_hinge_overflow_BLACK_PLA.stl");
