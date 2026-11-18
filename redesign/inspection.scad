scene=is_undef(scene)?"assembly":scene;
$fn=48;
W=244.0; D=168; ay=169; az=29; sz=3.3;
function cx(i)=4.75+(i+.5)*33.5;
module body(){color([.13,.13,.14])import("exports/body.stl");}
module scoop(i){color([.29,.29,.3])import(str("exports/day_",i<10?"0":"",i,".stl"));}
module lid(a=110,alpha=.25){color([.7,.82,.86,alpha])translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");}
module assembly(a=110,withdraw=true,alpha=.25){body();for(i=[1:7])translate([cx(i-1),withdraw?(i==3?-26:i==6?-82:0):0,sz])scoop(i);lid(a,alpha);color([.5,.5,.5])import("exports/axles.stl");}
if(scene=="assembly")assembly();
if(scene=="closed")assembly(0,false);
if(scene=="closed_front")assembly(0,false);
if(scene=="closed_rear")assembly(0,false);
if(scene=="scoop")scoop(3);
if(scene=="trial"){color([.13,.13,.14])import("exports/trial_body.stl");for(i=[2:4])translate([cx(i-1),i==3?-24:0,sz])scoop(i);}
if(scene=="section"){color([.22,.22,.25])intersection(){import("exports/body.stl");translate([cx(2)-.4,-1,-1])cube([.8,D+10,50]);}color([.5,.5,.5])translate([cx(2),0,sz])intersection(){import("exports/day_03.stl");translate([-.4,-1,-1])cube([.8,70,20]);}}
// Evaluate each clipped part separately before assigning display color.
// OpenCSG preview of a transparent assembly-wide intersection hides faces.
module hinge_crop(){translate([61.0-24.4,D-16,18])cube([48.8,32,25]);}
module hinge_detail(a){
 color([.18,.18,.2])render()intersection(){import("exports/body.stl");hinge_crop();}
 color([.55,.75,.83])render()intersection(){
  translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])import("exports/lid.stl");hinge_crop();
 }
 color([.55,.55,.57])render()intersection(){import("exports/axles.stl");hinge_crop();}
}
if(scene=="hinge")hinge_detail(0);
if(scene=="hinge_open")hinge_detail(35);
module enclosure_slice(x){
 color([.18,.18,.2])intersection(){import("exports/body.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}
 color([.48,.48,.5])intersection(){translate([cx(2),0,sz])import("exports/day_03.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}
 color([.4,.7,.85])intersection(){import("exports/lid.stl");translate([x-.5,-10,-1])cube([1,D+30,40]);}
}
if(scene=="enclosure_section")enclosure_slice(cx(2));
if(scene=="rear_section")intersection(){enclosure_slice(61.0-12.9);translate([-1,D-18,15])cube([W+2,35,25]);}
if(scene=="black_samples")color([.26,.26,.28])import("fit-prints/01_dock_scoops_hinges_BLACK_PLA.stl");
if(scene=="clear_samples")color([.5,.7,.75])import("fit-prints/02_hinge_samples_CLEAR_PLA.stl");
