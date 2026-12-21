// Shape-only comparison. Native geometry, no production drawer claim.
scene=is_undef(scene)?"point":scene;
module scoop(kind){color([.18,.18,.20])import(str(kind,".stl"));}
if(scene=="point"||scene=="corner")scoop(scene);
if(scene=="corner_top"){
 scoop("corner");
 color([.86,.80,.61])hull(){
 translate([46,-7.7,13.2])sphere(r=5,$fn=72);
 translate([46,7.7,13.2])sphere(r=5,$fn=72);
 }
}
