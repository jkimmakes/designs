// Native mechanism mockup. Amber is a highlight, not a separate component.
$fn=64;
scene=is_undef(scene)?"removed":scene;
module drawer(pressed=false){
 color([.20,.20,.23])import("bowl_with_reliefs.stl");
 color([.20,.20,.23])import("outer_wall.stl");
 color([.96,.62,.18])import(pressed?"springs_pressed.stl":"springs_highlight.stl");
}
module case(){color([.52,.55,.59])import("case_context.stl");}
module section(pressed=false){
 // Horizontal section through one detent and its matching case pocket.
 color([.52,.55,.59])render()intersection(){
  import("case_context.stl");translate([7,168,6.3])cube([33,11,.6]);}
 color([.20,.20,.23])render()intersection(){
  translate([pressed?-4:0,0,0])union(){import("bowl_with_reliefs.stl");import("outer_wall.stl");}
  translate([7,168,6.3])cube([33,11,.6]);}
 color([.96,.62,.18])render()intersection(){
  translate([pressed?-4:0,0,0])import(pressed?"springs_pressed.stl":"springs_highlight.stl");
  translate([7,168,6.3])cube([33,11,.6]);}
}
if(scene=="removed")drawer();
if(scene=="underside")drawer();
if(scene=="closed")section();
if(scene=="pressed")section(true);
if(scene=="section_all")intersection(){
 union(){case();drawer();}
 translate([5,130,6.3])cube([35,49,.6]);
}
if(scene=="context"){
 color([.13,.13,.15])import("case_context.stl");
 translate([-35,0,0])drawer();
 for(i=[1:7])color([.24,.24,.27])translate([4.75+(i-.5)*33.5,0,6.3])
 import(str("../../redesign-p8/exports/day_0",i,".stl"));
}
