// Exact review meshes, with the original removable scoops.
scene=is_undef(scene)?"assembly":scene;
module body(){color([.18,.18,.19])import("exports/body_PLA_REVIEW.stl");}
module day(center){color([.24,.24,.25])translate([center,0,6.3])rotate([0,0,90])import("exports/daily_seated_REVIEW.stl");}
module assembly(){body();for(i=[0:6])day(21.5+33.5*i);color([.24,.24,.25])translate([0,154,3.4])import("exports/overflow_seated_REVIEW.stl");}
if(scene=="assembly")assembly();
if(scene=="ramps")color([.18,.18,.19])intersection(){assembly();translate([70,58,0])cube([70.5,65,35]);}
if(scene=="overflow"){
 color([.18,.18,.19])import("exports/overflow_surround_FULL_HEIGHT_REVIEW.stl");
 color([.24,.24,.25])translate([0,154,3.4])import("exports/overflow_seated_REVIEW.stl");
}
if(scene=="removed"){
 body();for(i=[0:6])translate([0,i==3?-24:0,0])day(21.5+33.5*i);
 color([.24,.24,.25])translate([-20,154,3.4])import("exports/overflow_seated_REVIEW.stl");
}
