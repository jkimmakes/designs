// Exact mesh views. Closed springs use the explicit preloaded inspection mesh.
scene=is_undef(scene)?"closed_overflow":scene;
module daily(){translate([122,0,6.3])rotate([0,0,90])import("exports/daily_closed_pose_INSPECTION.stl");}
module overflow(){translate([0,154,3.4])import("exports/overflow_closed_pose_INSPECTION.stl");}
if(scene=="closed_daily"){color([.36,.37,.38])import("../redesign-p9/exports/daily_receiver.stl");color([.12,.12,.13])daily();}
if(scene=="closed_overflow"){color([.36,.37,.38])import("../redesign-p9/exports/overflow_receiver.stl");color([.12,.12,.13])overflow();}
if(scene=="overflow_removed")color([.12,.12,.13])import("exports/overflow_drawer_PETG.stl");
if(scene=="spring_detail"){
 color([.22,.23,.24])intersection(){import("exports/daily_rigid.stl");translate([7,9,-1])cube([29,10,9.5]);}
 color([.85,.55,.15])intersection(){difference(){import("exports/daily_spring_inspection.stl");import("exports/daily_rigid.stl");}translate([7,9,-1])cube([29,10,10]);}
}
if(scene=="test_plate")color([.12,.12,.13])import("fit-prints/01_SMALL_retention_sliders_PETG_NO_BRIM.stl");
