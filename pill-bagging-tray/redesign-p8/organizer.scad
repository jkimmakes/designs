// P8: raised pouring-tip catch and an open-bottom rail cradle.
include <parameters.scad>
part=is_undef(part)?"assembly":part;
lid_angle=is_undef(lid_angle)?110:lid_angle;
drawer_travel=is_undef(drawer_travel)?o_open_travel:drawer_travel;
day_label=is_undef(day_label)?3:day_label;
$fn=48;
function cx(i)=margin+(i+.5)*pitch;
module rounded2(w,d,r=3){offset(r=r)offset(delta=-r)square([w,d]);}
module block(w,d,h,r=1){linear_extrude(h)rounded2(w,d,min(r,min(w,d)/2-.001));}
module rod_x(l,r){rotate([0,90,0])cylinder(h=l,r=r);}
module bore_x(l,d=bore){r=d/2;q=r/sqrt(2);rotate([0,90,0])linear_extrude(l)union(){circle(r=r);polygon([[-r*sqrt(2),0],[-q,-q],[q,-q],[r*sqrt(2),0],[q,q],[-q,q]]);}}
module tube_x(l,d=bore){difference(){rod_x(l,hr);translate([-.1,0,0])bore_x(l+.2,d);}}
module scoop(n=1){difference(){import("raw/scoop.stl");translate([0,5,sfloor+sdepth-.55])linear_extrude(1)text(str(n),size=6,halign="center",valign="center",font="Liberation Sans:style=Bold");}}
module basin_negative(){r=cove;hull()for(x=[side_t+r,W-side_t-r])for(y=[gback-r,backing_start-r])for(z=[deck-recess+r,walltop+24])translate([x,y,z])sphere(r=r);}
module hinge_body(d=bore){for(k=hb)translate([k[0],ay,az])difference(){union(){rod_x(k[1],hr);translate([0,-hr-2,-az])cube([k[1],2*hr+2,az]);}translate([-.1,0,0])bore_x(k[1]+.2,d);}}
module side_grip_left(){hull()for(y=[grip_y0,grip_y1])translate([grip_x,y,lap_z-.8])sphere(r=grip_r);}
module front_threshold(){translate([side_t,gback,deck-recess])rotate([90,0,90])linear_extrude(W-2*side_t)polygon(concat([[0,-1],[7,-1]],[for(i=[0:48])let(t=1-i/48)[7*t,recess*(1-(3*t*t-2*t*t*t))]]));}
module body_core(d=bore){union(){difference(){union(){
 block(W,D,base,3);
 translate([0,gback,0])block(W,D-gback,walltop,2);
 import("raw/guides.stl");
 for(i=[0:days]){a=i==0?0:cx(i-1)+sw/2+clear;b=i==days?W:cx(i)-sw/2-clear;translate([a,0,base-.02])block(b-a,gfront+.02,webtop-base+.02,.8);}
 block(side_t,D,walltop,2);translate([W-side_t,0,0])block(side_t,D,walltop,2);
 translate([0,backing_start,0])block(W,D-backing_start,walltop,2);
 translate([rebate,backing_start,walltop-.02])block(W-2*rebate,backing_t,lid_z+rim_t-lid_t-roof_gap-walltop+.02,.8);
 hinge_body(d);
 }basin_negative();
 for(k=hl)translate([k[0]-kg,ay,az])rod_x(k[1]+2*kg,hr+.7);
 translate([-1,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([W-rebate,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([-1,-1,walltop-lap])cube([W+2,rebate+1,lap+.01]);
 side_grip_left();translate([W,0,0])mirror([1,0,0])side_grip_left();
 }front_threshold();}}
module overflow_side(){if(overflow_side_name=="left")children();else translate([W,0,0])mirror([1,0,0])children();}
module along_x(x,l){translate([x,o_start_y+o_opening_length/2,0])rotate([0,90,0])linear_extrude(l)children();}
module yz_polygon(p){polygon([for(v=p)[-v[1],v[0]]]);}
module cap_plan(){translate([-1,o_start_y])rounded2(o_cap_inner_x+1,o_opening_length,.8);}
module cap_cut(){translate([0,0,o_cap_cut_floor_z])linear_extrude(50)cap_plan();}
module pocket(){
 half=o_drawer_width/2+o_pocket_side_clearance;
 // Completely open from below, rather than a closed support-filled box.
 along_x(-1,o_pocket_end_x+1)yz_polygon([[-half,-1],[half,-1],[half,o_pocket_roof_z],[-half,o_pocket_roof_z]]);
}
module front_entry(){
 translate([-1,o_start_y,-1])cube([o_entry_length+1,o_opening_length,54]);
}
module cradle_rails(){
 cy=o_start_y+o_opening_length/2;
 outer=o_drawer_width/2+o_pocket_side_clearance+o_rail_root_overlap;
 for(s=[-1,1])along_x(0,o_rail_end_x)yz_polygon([for(p=[[o_rail_inner_y,0],[outer,0],[outer,o_rail_top_z],[o_rail_inner_y+.6,o_rail_top_z],[o_rail_inner_y,o_rail_top_z-.6]])[s*p[0],p[1]]]);
}
module tip_catch(){
 cy=o_start_y+o_opening_length/2;
 // Thick blocks rooted in the deck; the open underside exposes their
 // supports. The tip sits behind the front step in the higher recess.
 translate([o_catch_front_x,cy-o_catch_width/2,o_catch_bottom_z])cube([o_catch_step_x-o_catch_front_x,o_catch_width,o_pocket_roof_z-o_catch_bottom_z+.1]);
 translate([o_catch_step_x,cy-o_catch_width/2,o_catch_recess_z])cube([o_pocket_end_x-o_catch_step_x+.1,o_catch_width,o_pocket_roof_z-o_catch_recess_z+.1]);
}
module spillway_left(){
 // A fixed floor slopes gently toward the drawer. No moving floor shelf.
 run=o_cap_inner_x-o_entry_length;
 translate([o_entry_length,o_start_y+o_opening_length,o_cap_cut_floor_z])rotate([90,0,0])linear_extrude(o_opening_length)
 polygon(concat([for(i=[0:48])let(t=i/48)[run*t,(deck-recess-o_cap_cut_floor_z)*(3*t*t-2*t*t*t)-o_exit_floor_t]],[for(i=[0:48])let(t=1-i/48)[run*t,(deck-recess-o_cap_cut_floor_z)*(3*t*t-2*t*t*t)]]));
 // The rounded exit ends inside the solid drawer wall. Opening the
 // drawer exposes the bowl beneath it; no through-slot is required.
 cy=o_start_y+o_opening_length/2;
 x=o_exit_tip_x+o_exit_tip_r;
 translate([x,cy-o_exit_width/2,o_cap_cut_floor_z-o_exit_floor_t])cube([o_entry_length+.2-x,o_exit_width,o_exit_floor_t]);
 translate([x,cy+o_exit_width/2,o_cap_cut_floor_z-o_exit_tip_r])rotate([90,0,0])cylinder(h=o_exit_width,r=o_exit_tip_r);
}
module body(d=bore){union(){difference(){body_core(d);overflow_side(){cap_cut();pocket();front_entry();}}overflow_side(){spillway_left();cradle_rails();tip_catch();}}}
module drawer_face_left(){union(){
 intersection(){body_core();translate([0,o_start_y+o_fit_clearance,o_drawer_z])cube([o_wall_thickness,o_opening_length-2*o_fit_clearance,50]);}
 // Solid, 45-degree inner flare overlaps the fixed floor above its
 // pouring lip. It closes the seam without a hole or unsupported shelf.
 x0=o_wall_thickness-.1;x1=o_wall_inner_x;z0=o_wall_inner_start_z;
 translate([0,o_start_y+o_opening_length-o_fit_clearance,0])rotate([90,0,0])linear_extrude(o_opening_length-2*o_fit_clearance)
 polygon([[x0,z0],[x1,z0+x1-x0],[x1,o_wall_inner_top_z],[x0,walltop-.6]]);
}}
module drawer_left(){union(){
 import("raw/overflow_drawer_bowl.stl");drawer_face_left();
}}
module overflow_drawer(){overflow_side()drawer_left();}
module drawer_pose(t=drawer_travel,z=0){overflow_side()translate([-t,0,z])drawer_left();}
module drawer_release(t=0,a=o_release_angle){overflow_side()translate([o_release_pivot_x,0,o_drawer_z])rotate([0,a,0])translate([-o_release_pivot_x-t,0,-o_drawer_z])drawer_left();}
module overflow_fit_body(){intersection(){body();overflow_side()translate([-1,o_start_y-7,0])cube([o_pocket_end_x+7,o_opening_length+14,45]);}}
module lid_outline(){translate([fit,-fit-skirt])rounded2(W-2*fit,D+skirt,4);}
module lid_ring(){difference(){lid_outline();offset(delta=-skirt)lid_outline();}}
module front_plan(){intersection(){lid_outline();translate([rebate,-10])square([W-2*rebate,10-fit]);}}
module root_blend(l){cy=-sqrt(hr*hr+2*hr*root_r);beta=atan2(root_r,-cy);arc=[for(i=[0:32])let(a=90+(beta-90)*i/32)[cy+root_r*cos(a),-root_r+root_r*sin(a)]];rotate([0,90,0])linear_extrude(l)polygon([for(p=concat([[0,0]],arc))[-p[1],p[0]]]);}
module lid(d=bore){difference(){union(){
 translate([0,0,lid_z])linear_extrude(rim_t)lid_ring();
 translate([0,0,lid_z+rim_t-lid_t])linear_extrude(lid_t)lid_outline();
 difference(){translate([0,0,lap_z])linear_extrude(lid_z-lap_z+.01)lid_ring();translate([-1,D-8,lap_z-.1])cube([W+2,30,lap+1]);}
 translate([0,0,front_bottom+edge_bevel])linear_extrude(lid_z-front_bottom-edge_bevel+.01)front_plan();
 hull(){translate([0,0,front_bottom])linear_extrude(.01)offset(delta=-edge_bevel)front_plan();translate([0,0,front_bottom+edge_bevel])linear_extrude(.01)front_plan();}
 translate([W/2-12,-fit-skirt-3,lid_z])block(24,8,rim_t,3);
 for(k=hl)translate([k[0],ay,az]){tube_x(k[1],d);difference(){union(){translate([0,-web_depth,0])cube([k[1],web_depth,lid_z+rim_t-az]);root_blend(k[1]);}translate([-.1,0,0])bore_x(k[1]+.2,d);}translate([0,-hr,lid_z+rim_t-az-1])cube([k[1],2*hr,1]);}
 }for(k=hb)translate([k[0]-kg,ay-9.2,lap_z-.1])cube([k[1]+2*kg,18,lid_z+rim_t-lap_z+.2]);}}
module opened_lid(a=lid_angle){translate([0,ay,az])rotate([-a,0,0])translate([0,-ay,-az])lid();}
module axle(){translate([axle_start,ay,az]){rod_x(axle_l,shaft_d/2);translate([-head_t,0,0])rod_x(head_t,head_d/2);translate([axle_l,0,0])rod_x(head_t,head_d/2);}}
module hinge_coupon_body(d=bore){intersection(){difference(){union(){hinge_body(d);translate([0,D-12,az-13])cube([W,12,walltop-az+13]);}for(k=hl)translate([k[0]-kg,ay,az])rod_x(k[1]+2*kg,hr+.7);}translate([W/2-coupon_w/2,D-12,az-13])cube([coupon_w,30,23]);}}
module hinge_coupon_lid(d=bore){intersection(){lid(d);translate([W/2-coupon_w/2,D-12,az-13])cube([coupon_w,30,23]);}}
module assembly(){color([.12,.12,.13])body();for(i=[0:days-1])color([.28,.28,.3])translate([cx(i),i==2?-26:0,scoop_z])scoop(i+1);color([.6,.8,.88,.25])opened_lid();color([.3,.3,.32])drawer_pose();color([.6,.6,.62])axle();}
if(part=="body")body();
if(part=="scoop")scoop(day_label);
if(part=="scoop_unlabelled")import("raw/scoop.stl");
if(part=="lid")lid();
if(part=="overflow_drawer")overflow_drawer();
if(part=="overflow_fit_body")overflow_fit_body();
if(part=="axles")axle();
if(part=="assembly")assembly();
if(part=="hinge_bores")for(i=[0:3])translate([i*(coupon_w+3)-W/2+coupon_w/2,0,0])hinge_coupon_body(coupon_bores[i]);
if(part=="hinge_lid_bores")for(i=[0:3])translate([i*(coupon_w+3)-W/2+coupon_w/2,0,0])hinge_coupon_lid(coupon_bores[i]);
