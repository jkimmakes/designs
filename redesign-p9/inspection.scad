// Actual exported meshes. No illustrative replacement geometry.
scene=is_undef(scene)?"plate":scene;
module daily(t=0){color([.24,.24,.26])translate([122,-t,6.3])rotate([0,0,90])import("exports/daily_scoop.stl");}
module overflow(t=0){color([.24,.24,.26])translate([-t,154,3.4])import("exports/overflow_drawer.stl");}
if(scene=="plate")color([.23,.23,.25])import("fit-prints/01_P9_daily_overflow_PLA_FIT_NO_BRIM.stl");
if(scene=="daily"){color([.49,.51,.54])import("exports/daily_receiver.stl");daily(15);}
if(scene=="overflow"){color([.49,.51,.54])import("exports/overflow_receiver.stl");overflow(35);}
if(scene=="closed_daily"){color([.49,.51,.54])import("exports/daily_receiver.stl");daily();}
if(scene=="closed_overflow"){color([.49,.51,.54])import("exports/overflow_receiver.stl");overflow();}
if(scene=="overflow_removed")color([.23,.23,.25])import("exports/overflow_drawer.stl");
