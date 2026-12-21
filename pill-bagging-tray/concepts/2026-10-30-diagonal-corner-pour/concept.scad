// Standalone diagonal corner-pour study. Blue arrow is an annotation.
scene=is_undef(scene)?"top":scene;
axis=[-1/sqrt(2),1/sqrt(2),0];
outlet=[54+8/sqrt(2),11.6+8/sqrt(2),4.6];
module scoop(){color([.18,.18,.20])import("corner.stl");}
module tilt(){translate(outlet)rotate(a=35,v=axis)translate(-outlet)children();}
module arrow(){
 a=[34,-8.4,20];b=[59.6,17.2,20];L=norm(b-a);
 color([.12,.52,.72])translate(a)rotate([0,90,45]){
 cylinder(h=L-4,r=.65,$fn=32);
 translate([0,0,L-4])cylinder(h=4,r1=1.8,r2=0,$fn=32);
 }
}
module jar(){
 // Illustrative receiver, 40 mm clear opening; not a measured user jar.
 color([.76,.78,.79])translate([outlet.x+8,outlet.y+8,-38])difference(){
 cylinder(h=40,r=22,$fn=128);
 translate([0,0,2])cylinder(h=40,r=20,$fn=128);
 }
}
if(scene=="top"){scoop();arrow();}
if(scene=="level")scoop();
if(scene=="pour"){jar();tilt()scoop();}
