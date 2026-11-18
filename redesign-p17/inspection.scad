// All views use actual review meshes; no cosmetic geometry is added.
scene=is_undef(scene)?"assembly":scene;
$fn=48;
module body(){color([.18,.18,.19])import("exports/body_PLA_REVIEW.stl");}
module day(center=122,travel=0){color([.24,.24,.25])translate([center,-travel,6.3])rotate([0,0,90])import("exports/daily_seated_REVIEW.stl");}
module overflow(travel=0){color([.24,.24,.25])translate([-travel,154,3.4])import("exports/overflow_seated_REVIEW.stl");}
module all(){body();for(i=[0:6])day(21.5+33.5*i);overflow();}
if(scene=="assembly")all();
if(scene=="entry"){
  color([.18,.18,.19])import("exports/daily_entry_surround_REVIEW.stl");
  color([.24,.24,.25])import("exports/daily_entry_scoop_REVIEW.stl");
}
if(scene=="overflow"){
  color([.18,.18,.19])import("exports/overflow_surround_FULL_HEIGHT_REVIEW.stl");overflow();
}
if(scene=="removed"){
  body();for(i=[0:6])day(21.5+33.5*i,i==3?24:0);overflow(20);
}

if(scene=="scoop")color([.24,.24,.25])rotate([0,0,90])import("exports/daily_scoop_PETG_REVIEW.stl");
