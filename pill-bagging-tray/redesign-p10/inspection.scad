// Exact exported CAD. Retention is still the unchanged P9 reference.
scene=is_undef(scene)?"closed":scene;
module drawer(){color([.16,.16,.17])translate([0,154,3.4])import("exports/overflow_review_P9_spring_reference.stl");}
if(scene=="closed"){
  color([.24,.24,.25])import("../redesign-p9/exports/overflow_receiver.stl");
  drawer();
}
if(scene=="removed")color([.16,.16,.17])import("exports/overflow_review_P9_spring_reference.stl");
if(scene=="interface_section"){
  color([.24,.24,.25])intersection(){import("../redesign-p9/exports/overflow_receiver.stl");translate([-1,133.8,0])cube([40,.1,36]);}
  color([.16,.16,.17])intersection(){drawer();translate([-1,134.249,0])cube([40,.01,36]);}
}
