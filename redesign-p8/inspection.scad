// Inspection only: imports actual final exported meshes.
scene=is_undef(scene)?"assembly":scene; angle=is_undef(angle)?0:angle;
W=244.0; D=188; ay=195; az=37; cy=154.0;
function cx(i)=4.75+(i+.5)*33.5;
module body(){color([.13,.13,.15])import("exports/body.stl");}
module drawer(t=0,z=0){color([.33,.33,.36])translate([-t,0,z])import("exports/overflow_drawer.stl");}
module released(t=0,a=2.8){color([.33,.33,.36])translate([38,0,3.4])rotate([0,a,0])translate([-38-t,0,-3.4])import("exports/overflow_drawer.stl");}
module lid(a=110,alpha=.25){color([.6,.8,.88,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}
module scoops(){for(i=[1:7])color([.26,.26,.29])translate([cx(i-1),0,6.3])import(str("exports/day_",i<10?"0":"",i,".stl"));}
if(scene=="assembly"){body();scoops();drawer(35);lid();color([.7,.7,.72])import("exports/axles.stl");}
if(scene=="closed"){body();scoops();drawer();lid(0);}
if(scene=="drawer_open"){body();scoops();drawer(35);}
if(scene=="drawer_closed"){body();scoops();drawer();}
if(scene=="drawer_removed")drawer();
if(scene=="drawer_section"||scene=="drawer_section_closed"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([-1,cy-.4,0])cube([90,.8,45]);}
 color([.45,.45,.49])render()intersection(){translate([scene=="drawer_section"?-35:0,0,0])import("exports/overflow_drawer.stl");translate([-70,cy-.4,0])cube([150,.8,45]);}
}
if(scene=="tip_closed"||scene=="tip_release"||scene=="tip_pulled"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([51,cy-.3,0])cube([16,.6,26]);}
 render()intersection(){if(scene=="tip_closed")drawer();else released(scene=="tip_pulled"?7.5:0);translate([51,cy-.3,0])cube([16,.6,26]);}
}
if(scene=="release_section"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([-1,cy-.3,0])cube([70,.6,43]);}
 render()intersection(){released();translate([-4,cy-.3,0])cube([74,.6,43]);}
}
if(scene=="rail_section"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([20,cy-24,0])cube([.6,48,27]);}
 render()intersection(){drawer();translate([20,cy-24,0])cube([.6,48,27]);}
}
if(scene=="cradle_underside"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([-1,cy-28,-1])cube([72,56,28]);}
}
if(scene=="hinge"){
 color([.15,.15,.17])render()intersection(){import("exports/body.stl");translate([-1,D-14,22])cube([W+2,34,25]);}
 color([.4,.65,.8])render()intersection(){import("exports/lid.stl");translate([-1,D-14,22])cube([W+2,34,25]);}
 color([.7,.7,.72])import("exports/axles.stl");
}
if(scene=="rear_clearance"){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");translate([W*.65-.4,D-18,20])cube([.8,40,30]);}
 color([.4,.65,.8])render()intersection(){translate([0,ay,az])rotate([-angle,0,0])translate([0,-ay,-az])import("exports/lid.stl");translate([W*.65-.4,D-18,20])cube([.8,40,40]);}
}
if(scene=="fit_plate")color([.25,.25,.28])import("fit-prints/01_tip_catch_and_rail_cradle_BLACK_PLA.stl");
if(scene=="scoop_plate")color([.25,.25,.28])import("production-preview/02_seven_scoops_and_drawer_BLACK_PLA.stl");
