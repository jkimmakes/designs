// Shape mockup, not a print release.
$fn=72;
scene=is_undef(scene)?"removed":scene;
module concept(){color([.23,.23,.25])union(){
 import("concept_bowl.stl");
 render(convexity=8)intersection(){import("../../redesign-p8/exports/overflow_drawer.stl");
 translate([-.1,130,0])cube([10.4,48,40]);}
}}
module assembly(){
 color([.13,.13,.15])import("../../redesign-p8/exports/body.stl");
 for(i=[1:7])color([.24,.24,.27])translate([4.75+(i-.5)*33.5,0,6.3])
 import(str("../../redesign-p8/exports/day_0",i,".stl"));
 translate([-20,0,0])concept();
}
module capsule(){color([.91,.86,.67])hull(){
 translate([54,154-7.7,13.2])sphere(r=5,$fn=72);
 translate([54,154+7.7,13.2])sphere(r=5,$fn=72);
}}
if(scene=="removed"||scene=="top"||scene=="side")concept();
if(scene=="capsule"){concept();capsule();}
if(scene=="assembly")assembly();
if(scene=="local")intersection(){assembly();translate([-23,123,-1])cube([101,61,46]);}
