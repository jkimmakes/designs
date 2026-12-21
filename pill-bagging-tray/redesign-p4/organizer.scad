// P4: physical print feedback. Parameters are generated from config.json.
include <parameters.scad>
part=is_undef(part)?"assembly":part;
lid_angle=is_undef(lid_angle)?110:lid_angle;
day_label=is_undef(day_label)?3:day_label;
$fn=48;
function cx(i)=margin+(i+.5)*pitch;
module rounded2(w,d,r=3){offset(r=r)offset(delta=-r)square([w,d]);}
module block(w,d,h,r=1){linear_extrude(h)rounded2(w,d,min(r,min(w,d)/2-.001));}
module rod_x(l,r){rotate([0,90,0])cylinder(h=l,r=r);}
module bore_x(l,d=bore){
 r=d/2;q=r/sqrt(2);
 rotate([0,90,0])linear_extrude(l)union(){
  circle(r=r);polygon([[-r*sqrt(2),0],[-q,-q],[q,-q],[r*sqrt(2),0],[q,q],[-q,q]]);
 }
}
module tube_x(l,d=bore){difference(){rod_x(l,hr);translate([-.1,0,0])bore_x(l+.2,d);}}
module scoop(n=1){difference(){
 import("raw/scoop.stl");
 translate([0,5,sfloor+sdepth-.55])linear_extrude(1)text(str(n),size=6,halign="center",valign="center",font="Liberation Sans:style=Bold");
}}
// A rounded negative box gives tangent floor-to-wall coves on all three
// working-area walls, including the corners. The shallow front cove is the
// smooth uphill threshold from the recessed floor into the loading slopes.
module basin_negative(){
 r=cove;
 hull()for(x=[side_t+r,W-side_t-r])for(y=[gback-r,backing_start-r])
  for(z=[deck-recess+r,walltop+24])translate([x,y,z])sphere(r=r);
}
module hinge_body(d=bore){
 for(g=hg)for(a=[-ll/2-kg-kl,ll/2+kg])translate([g+a,ay,az])difference(){
  union(){rod_x(kl,hr);translate([0,-hr-2,-az])cube([kl,2*hr+2,az]);}
  translate([-.1,0,0])bore_x(kl+.2,d);
 }
}
module side_grip_left(){
 hull()for(y=[grip_y0,grip_y1])translate([grip_x,y,lap_z-.8])sphere(r=grip_r);
}
module front_threshold(){
 // Smooth 1.6 mm rise over 7 mm, tangent to the floor at either end.
 translate([side_t,gback,deck-recess])rotate([90,0,90])linear_extrude(W-2*side_t)
  polygon(concat([[0,-1],[7,-1]],
   [for(i=[0:48])let(t=1-i/48)[7*t,recess*(1-(3*t*t-2*t*t*t))]]));
}
module body_core(d=bore){union(){difference(){
 union(){
  block(W,D,base,3);
  translate([0,gback,0])block(W,D-gback,walltop,2);
  import("raw/guides.stl");
  for(i=[0:days]){
   a=i==0?0:cx(i-1)+sw/2+clear;
   b=i==days?W:cx(i)-sw/2-clear;
   translate([a,0,base-.02])block(b-a,gfront+.02,webtop-base+.02,.8);
  }
  block(side_t,D,walltop,2);
  translate([W-side_t,0,0])block(side_t,D,walltop,2);
  // The raised backing is deliberately forward of the rotating rear frame.
  // Its position no longer follows the hinge axis through an implicit gap.
  translate([0,backing_start,0])block(W,D-backing_start,walltop,2);
  translate([rebate,backing_start,walltop-.02])
   block(W-2*rebate,backing_t,lid_z+rim_t-lid_t-roof_gap-walltop+.02,.8);
  hinge_body(d);
 }
 basin_negative();
 for(g=hg)translate([g-ll/2-kg,ay,az])rod_x(ll+2*kg,hr+.7);
 translate([-1,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([W-rebate,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([-1,-1,walltop-lap])cube([W+2,rebate+1,lap+.01]);
 side_grip_left();translate([W,0,0])mirror([1,0,0])side_grip_left();
}front_threshold();}}
module overflow_side(){
 if(overflow_side_name=="left")children();
 else translate([W,0,0])mirror([1,0,0])children();
}
// Two broad 4 mm long dovetails are part of the cap's whole cross section.
// They slide vertically; there are no snap arms, loose pins or fasteners.
module gate_plan(){union(){
 translate([-1,oy])square([gate_x+1,olen]);
 translate([0,oy])polygon([[2,0],[8,0],[9.2,-3],[8.2,-4],[1.8,-4],[.8,-3]]);
 translate([0,oy+olen])mirror([0,1,0])polygon([[2,0],[8,0],[9.2,-3],[8.2,-4],[1.8,-4],[.8,-3]]);
}}
module gate_cut(){overflow_side()translate([0,0,gate_floor])linear_extrude(50)gate_plan();}
module key_pockets(){overflow_side()for(y=[oy+8,oy+olen-8])
 translate([-.1,y-key_w/2-.3,3.7])cube([key_depth+.45,key_w+.6,6.6]);
}
module body(d=bore){difference(){body_core(d);gate_cut();key_pockets();}}
module overflow_gate(){intersection(){
 body_core();
 overflow_side()translate([0,0,gate_bottom])linear_extrude(50)offset(delta=-gate_fit)gate_plan();
}}
module overflow_fit_body(){intersection(){body();overflow_side()translate([-1,oy-8,0])cube([27,olen+16,45]);}}
module catchtray_left(){
 tx=-tray_w-.25;ty=oy-4;
 difference(){
  translate([tx,ty,0])block(tray_w,tray_l,tray_h,3);
  hull()for(x=[tx+2.4+3.5,-.25-2.4-3.5])for(y=[ty+2.4+3.5,ty+tray_l-2.4-3.5])
   for(z=[2.4+3.5,tray_h+10])translate([x,y,z])sphere(r=3.5);
  translate([-3.1,oy-.2,tray_entry])cube([4,olen+.4,tray_h]);
 }
 // Short broad keys locate the separate tray against the case. Their
 // undersides rise at 45 degrees and grow directly out of the thick wall.
 for(y=[oy+8,oy+olen-8])hull(){
  translate([-.6,y-key_w/2,4])cube([.35,key_w,.1]);
  translate([-.6,y-key_w/2,7])block(key_depth+.6,key_w,3,.8);
 }
}
module overflow_tray(){overflow_side()catchtray_left();}
module lid_outline(){translate([fit,-fit-skirt])rounded2(W-2*fit,D+skirt,4);}
module lid_ring(){difference(){lid_outline();offset(delta=-skirt)lid_outline();}}
module front_plan(){intersection(){lid_outline();translate([rebate,-10])square([W-2*rebate,10-fit]);}}
module root_blend(l){
 cy=-sqrt(hr*hr+2*hr*root_r);beta=atan2(root_r,-cy);
 arc=[for(i=[0:32])let(a=90+(beta-90)*i/32)[cy+root_r*cos(a),-root_r+root_r*sin(a)]];
 yz=concat([[0,0]],arc);
 rotate([0,90,0])linear_extrude(l)polygon([for(p=yz)[-p[1],p[0]]]);
}
module lid(d=bore){difference(){union(){
 translate([0,0,lid_z])linear_extrude(rim_t)lid_ring();
 translate([0,0,lid_z+rim_t-lid_t])linear_extrude(lid_t)lid_outline();
 difference(){
  translate([0,0,lap_z])linear_extrude(lid_z-lap_z+.01)lid_ring();
  translate([-1,D-8,lap_z-.1])cube([W+2,30,lap+1]);
 }
 translate([0,0,front_bottom+edge_bevel])linear_extrude(lid_z-front_bottom-edge_bevel+.01)front_plan();
 hull(){
  translate([0,0,front_bottom])linear_extrude(.01)offset(delta=-edge_bevel)front_plan();
  translate([0,0,front_bottom+edge_bevel])linear_extrude(.01)front_plan();
 }
 translate([W/2-12,-fit-skirt-3,lid_z])block(24,8,rim_t,3);
 for(g=hg)translate([g-ll/2,ay,az]){
  tube_x(ll,d);
  difference(){union(){
   translate([0,-web_depth,0])cube([ll,web_depth,lid_z+rim_t-az]);root_blend(ll);
  }translate([-.1,0,0])bore_x(ll+.2,d);}
  translate([0,-hr,lid_z+rim_t-az-1])cube([ll,2*hr,1]);
 }
 }
 for(g=hg)for(a=[-ll/2-kg-kl,ll/2+kg])
  translate([g+a-kg,ay-9.2,lap_z-.1])cube([kl+2*kg,18,lid_z+rim_t-lap_z+.2]);
}}
module opened_lid(a=lid_angle){translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])lid();}
module axle(heads=true){
 len=hg[len(hg)-1]-hg[0]+2*kl+ll+2*kg+1.2;
 translate([hg[0]-(2*kl+ll+2*kg)/2-.6,ay,az]){
  rod_x(len,shaft_d/2);
  if(heads){translate([-head_t,0,0])rod_x(head_t,head_d/2);translate([len,0,0])rod_x(head_t,head_d/2);}
 }
}
module assembly(a=lid_angle){
 color([.11,.11,.12])body();
 for(i=[0:days-1])color([.28,.28,.29])translate([cx(i),i==2?-26:0,scoop_z])scoop(i+1);
 color([.6,.8,.88,.3])opened_lid(a);color([.55,.55,.56])axle();
 color([.18,.18,.19])overflow_gate();
}
module hinge_coupon_body(d=bore){intersection(){body_core(d);translate([hg[0]-coupon_w/2,D-12,az-13])cube([coupon_w,30,21]);}}
module hinge_coupon_lid(d=bore){intersection(){lid(d);translate([hg[0]-coupon_w/2,D-12,az-13])cube([coupon_w,30,21]);}}
if(part=="body")body();
if(part=="scoop")scoop(day_label);
if(part=="scoop_unlabelled")import("raw/scoop.stl");
if(part=="lid")lid();
if(part=="lid_pose")opened_lid();
if(part=="assembly")assembly();
if(part=="axles")axle();
if(part=="overflow_gate")overflow_gate();
if(part=="overflow_tray")overflow_tray();
if(part=="overflow_fit_body")overflow_fit_body();
if(part=="trial_body")intersection(){body();translate([cx(2)-1.5*pitch-(pitch-sw-2*clear)/2,-1,-1])cube([3*pitch+pitch-sw-2*clear,150,45]);}
if(part=="hinge_body")hinge_coupon_body();
if(part=="hinge_lid")hinge_coupon_lid();
if(part=="hinge_bores")for(i=[0:3])translate([i*(coupon_w+3)-hg[0]+coupon_w/2,0,0])hinge_coupon_body(coupon_bores[i]);
if(part=="hinge_lid_bores")for(i=[0:3])translate([i*(coupon_w+3)-hg[0]+coupon_w/2,0,0])hinge_coupon_lid(coupon_bores[i]);
