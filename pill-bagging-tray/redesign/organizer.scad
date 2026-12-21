// Generated from config.json by design.py. Units: mm.
// Edit config.json and regenerate; analytic sculpted surfaces are in design.py.
part=is_undef(part)?"assembly":part;
lid_angle=is_undef(lid_angle)?110:lid_angle;
day_label=is_undef(day_label)?3:day_label;
days=7; W=244.0; D=168; pitch=33.5; margin=4.75;
deck=17; walltop=27; base=3; webtop=14.2;
L=68; sw=29.6; clear=0.3; scoop_z=3.3;
gfront=68.3; gback=94;
axis_y=D+1; axis_z=29; bore=2.1; hr=4.5;
kl=11; ll=14; kg=0.4;
root_r=2; coupon_w=48.8;
lid_z=27.35; lid_t=1.2; rim_t=6.65;
fit=0.35; skirt=2.4; side_t=5.5; lap=3;
front_bottom=0.35; roof_gap=0.4; backing_t=2.5; edge_bevel=0.6;
rebate=skirt+2*fit; lap_z=walltop-lap+fit;
backing_end=axis_y-7-fit; backing_start=backing_end-backing_t;
$fn=48;
function cx(i)=margin+(i+.5)*pitch;
function groups()=days<3?[W/2]:[W*.25,W*.75];
module rounded2(w,d,r=3){offset(r=r)offset(delta=-r)square([w,d]);}
module block(w,d,h,r=1){linear_extrude(height=h)rounded2(w,d,min(r,min(w,d)/2-.001));}
module rod_x(length,r){rotate([0,90,0])cylinder(h=length,r=r);}
// Round shaft clearance with tangent 45-degree roofs above and below.
// Both body-up and lid-outer-face-down orientations are self supporting.
module bore_x(length,d=bore){
 r=d/2; q=r/sqrt(2);
 rotate([0,90,0])linear_extrude(length)union(){
  circle(r=r);
  polygon([[-r*sqrt(2),0],[-q,-q],[q,-q],[r*sqrt(2),0],[q,q],[-q,q]]);
 }
}
module tube_x(length,d=bore){difference(){rod_x(length,hr);translate([-.1,0,0])bore_x(length+.2,d);}}
module raw_scoop(){import("raw/scoop.stl");}
module scoop(n=1){difference(){raw_scoop(); translate([0,5,9.85])linear_extrude(1)text(str(n),size=6,halign="center",valign="center",font="Liberation Sans:style=Bold");}}
module side_blend(){difference(){cube([3,D-gback,3]);translate([3,0,3])rotate([-90,0,0])cylinder(h=D-gback,r=3);}}
module hinge_body(d=bore){
 for(g=groups())for(a=[-ll/2-kg-kl,ll/2+kg])
 translate([g+a,axis_y,axis_z]){
   difference(){union(){rod_x(kl,hr);translate([0,-hr-2,-axis_z])cube([kl,2*hr+2,axis_z]);}
     translate([-.1,0,0])bore_x(kl+.2,d);
   }
 }
}
module body(d=bore){
 difference(){
 union(){
  block(W,D,base,3);
  translate([0,gback,0])block(W,D-gback,deck,2);
  import("raw/guides.stl");
  // Each open-front dock has broad webs and a continuous supported base.
  for(i=[0:days]){
   a=i==0?0:cx(i-1)+sw/2+clear;
   b=i==days?W:cx(i)-sw/2-clear;
   translate([a,0,base-.02])block(b-a,gfront+.02,webtop-base+.02,.8);
  }
  block(side_t,D,walltop,2);
  translate([W-side_t,0,0])block(side_t,D,walltop,2);
  // A solid rear wall backs the hinge notches. The raised inner section
  // overlaps intact roof ahead of the hinge, leaving only roof fit clearance.
  translate([0,backing_start,0])block(W,D-backing_start,walltop,2);
  translate([rebate,backing_start,walltop-.02])
   block(W-2*rebate,backing_t,lid_z+rim_t-lid_t-roof_gap-walltop+.02,.6);
  translate([side_t,gback,deck])side_blend();
  translate([W-side_t,gback,deck])mirror([1,0,0])side_blend();
  hinge_body(d);
 }
 // Space for the moving middle knuckle, localized at the rear hinge only.
 for(g=groups())translate([g-ll/2-kg,axis_y,axis_z])
   rod_x(ll+2*kg,hr+.45);
 // Rebates retain a substantial inner wall; the cover overlaps from outside.
 translate([-1,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([W-rebate,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([-1,-1,walltop-lap])cube([W+2,rebate+1,lap+.01]);
 }
}
module lid_outline(){translate([fit,-fit-skirt])rounded2(W-2*fit,D+skirt,4);}
module lid_ring(){difference(){lid_outline();offset(delta=-skirt)lid_outline();}}
module front_apron_plan(){intersection(){lid_outline();translate([rebate,-10])square([W-2*rebate,10-fit]);}}
module lid_root_blend(length){
 // Tangent fillet between the connector underside and the round barrel.
 // The web supports it during exterior-face-down printing.
 cy=-sqrt(hr*hr+2*hr*root_r);
 beta=atan2(root_r,-cy);
 arc=[for(i=[0:32])let(a=90+(beta-90)*i/32)
   [cy+root_r*cos(a),-root_r+root_r*sin(a)]];
 yz=concat([[0,0]],arc);
 rotate([0,90,0])linear_extrude(length)polygon([for(p=yz)[-p[1],p[0]]]);
}
module lid(d=bore){
 difference(){union(){
  translate([0,0,lid_z])linear_extrude(rim_t)lid_ring();
  translate([0,0,lid_z+rim_t-lid_t])linear_extrude(lid_t)lid_outline();
  // Side overlap is shallow so the rear hinge can turn freely. There is
  // no low rear skirt swinging into the body: the raised back wall closes it.
  difference(){
   translate([0,0,lap_z])linear_extrude(lid_z-lap_z+.01)lid_ring();
   translate([-1,D-5,lap_z-.1])cube([W+2,20,lap+1]);
  }
  // Full-depth front apron covers every drawer opening and grip. Its plan
  // follows the same outer curve as the roof, with an eased lower edge.
  translate([0,0,front_bottom+edge_bevel])linear_extrude(lid_z-front_bottom-edge_bevel+.01)front_apron_plan();
  hull(){
   translate([0,0,front_bottom])linear_extrude(.01)offset(delta=-edge_bevel)front_apron_plan();
   translate([0,0,front_bottom+edge_bevel])linear_extrude(.01)front_apron_plan();
  }
  // Wide short front lifting lip, rounded in plan.
  translate([W/2-12,-fit-skirt-3,lid_z])block(24,8,rim_t,3);
  for(g=groups())translate([g-ll/2,axis_y,axis_z]){
   tube_x(ll,d);
   difference(){
    // The barrel supplies the lower root. Starting the connecting web at
    // the axle axis avoids a thin flat strip below the teardrop bore.
    union(){
     translate([0,-7,0])cube([ll,7,lid_z+rim_t-axis_z]);
     lid_root_blend(ll);
    }
    translate([-.1,0,0])bore_x(ll+.2,d);
   }
   // Flat outer-face pad supports the horizontal barrel when lid is printed
   // outer face down; the pad is within the moving middle knuckle's X span.
   translate([0,-hr,lid_z+rim_t-axis_z-1])cube([ll,2*hr,1]);
  }
 }
 // Rear clearance notches around the fixed outer knuckles. These prevent
 // the lid frame sweeping into the body hinge while it rotates.
 for(g=groups())for(a=[-ll/2-kg-kl,ll/2+kg])
  translate([g+a-kg,axis_y-6.6,lap_z-.1])cube([kl+2*kg,12,lid_z+rim_t-lap_z+.2]);
 }
}
module axle(g=0,heads=true){
 len=2*kl+ll+2*kg+2*.6;
 translate([g-len/2,axis_y,axis_z]){
  rod_x(len,0.875);
  if(heads){translate([-0.8,0,0])rod_x(0.8,1.4);translate([len,0,0])rod_x(0.8,1.4);}
 }
}
module opened_lid(a=lid_angle){translate([0,axis_y,axis_z])rotate([-a,0,0])translate([0,-axis_y,-axis_z])lid();}
module assembly(a=lid_angle){
 color([.12,.12,.13])body();
 for(i=[0:days-1])color([.24,.24,.25])translate([cx(i),i==2?-25:0,scoop_z])scoop(i+1);
 color([.65,.82,.88,.3])opened_lid(a);
 for(g=groups())color([.5,.5,.5])axle(g);
}
module hinge_coupon_body(d=bore){
 translate([0,-axis_y+10,-axis_z+5])intersection(){body(d);translate([groups()[0]-coupon_w/2,D-9,20])cube([coupon_w,18,16]);}
}
module hinge_coupon_lid(d=bore){
 // Keep the surrounding lid frame, not only the narrow moving barrel.
 // This preserves the production root and its bed-supported panel.
 translate([0,-axis_y+10,-axis_z+5])intersection(){lid(d);translate([groups()[0]-coupon_w/2,D-9,20])cube([coupon_w,18,16]);}
}
if(part=="body")body();
if(part=="scoop")scoop(day_label);
if(part=="scoop_unlabelled")raw_scoop();
if(part=="lid")lid();
if(part=="assembly")assembly();
if(part=="lid_pose")opened_lid();
if(part=="axles")for(g=groups())axle(g);
if(part=="trial_body")if(days<3)body();else intersection(){body();translate([cx(min(2,days-2))-pitch*1.5-(pitch-sw-2*clear)/2,-1,-1])cube([3*pitch+pitch-sw-2*clear,108,35]);}
if(part=="trial_seated")translate([cx(min(2,days-1)),0,scoop_z])scoop(min(3,days));
if(part=="hinge_body")hinge_coupon_body();
if(part=="hinge_lid")hinge_coupon_lid();
if(part=="hinge_bores")for(i=[0:3])translate([i*(coupon_w+3),0,0])translate([-groups()[0]+coupon_w/2,0,0])hinge_coupon_body([1.9, 2, 2.1, 2.2][i]);
if(part=="hinge_lid_bores")for(i=[0:3])translate([i*(coupon_w+3),0,0])translate([-groups()[0]+coupon_w/2,0,0])hinge_coupon_lid([1.9, 2, 2.1, 2.2][i]);
