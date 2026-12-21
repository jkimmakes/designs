// One dispensing edge, fore-aft bags, broad continuous sorting floor.
// Stout enclosed bag-clip receivers; no tapered strips or obsolete spout reliefs.
// Thicker divider border, rim, locator feet, clip heads and outlet lips.
// Broad 12 mm inset tabs with 4 mm main sections; supported by the deeper base.
// Tray/stand/rack face down; spout outlet down; clips flat.
/* [Bags and batch] */
days=7;                       // [1:7]
bag_width=63.5;
bag_height=76.2;
bag_pitch=32;
bag_filled_thickness=24;     // Unmeasured allowance ACROSS the row; test real load.
zipper_usable_width=59;       // Unmeasured assumption: fit-test an actual bag.
bag_insertion=12;
bag_bottom_clearance=16;
/* [Tray and curved funnels] */
floor_t=3.2;
deck_depth=156;
deck_corner_r=12;
mouth_w=48;                 // Long axis, front-to-back after rotating outlets.
mouth_d=26;                 // Narrow dimension across the seven-day row.
throat_w=30;
throat_d=18;
funnel_drop=26;
spout_length=16;
spout_wall=2.4;
inlet_chamfer=0.8;
tip_chamfer=0.25;
return_radius=18;
return_spout_length=34;
return_spout_outlet=14;
return_spout_wall=3.2;
return_spout_base=14.0;
return_spout_drop=2;
return_spout_lip_h=3;
insert_clearance=0.25;
divider_h=8;
divider_t=4.0;
divider_foot_w=3.0;
divider_foot_depth=0.8;
/* [Rim and integral stand] */
rim_h=11;
rim_base_thickening=0.65; // Added OUTSIDE the rim, using its existing flare envelope.
rim_flare=1;              // Outward 45-degree shoulder above the divider height.
frame_margin=5;
seat_clearance=0.8;
seat_relief=0.16;
seat_depth=4.4;
rim_chamfer=0.4;
support_wall_t=5.6;
support_root_t=8;
front_open_depth=12;
pour_notch_depth=60;
pour_notch_taper=24;
side_arch_end_margin=34;
side_arch_shoulder=41;
side_arch_rise=39;
/* [Recessed PETG clips] */
clip_width=12;
clip_key_t=3;
clip_arm_t=3;
clip_clearance=0.2;
clip_pad_interference=0.3;
clip_socket_w=12.6;
clip_key_depth=8;
clip_head_t=3;
clip_key_u=28.5;
clip_front_top=36.1;
clip_front_bottom=20.65;
clip_pocket_clearance=0.2;
receiver_min_wall=2.4;
clip_upper_straight=21;     // Solid socket wall throughout the key insertion sweep.
clip_anchor_end=24;         // Collar and clip recess end ABOVE the bag mouth.
/* [Short divider border] */
liner_outer_inset=2;
liner_bottom=2;
liner_lower_wall=1.8;
divider_rail_y=5;
/* [Positive mechanical retention] */
retainer_clearance=0.3;
retainer_nose=3.5;
retainer_underlap=3.25;
retainer_side_start=60;
retainer_side_end=68.5;
divider_release_pinch=2.7;
divider_release_back=2;
// Recessed integral spout cheeks: full wall sections, no separate fasteners.
latch_hole_reach=10.5;
latch_cheek_inside=3.35;
latch_cheek_start=109;
latch_cheek_end=144;
latch_cheek_bottom=-13.25;
latch_cheek_top=-1.25;
latch_seat_clearance=0.20;
latch_center_y_offset=48;
latch_center_drop=3.2;
latch_boss_width=8;
latch_boss_height=3;
latch_boss_projection=1.0;
latch_hole_clearance=0.15;
latch_install_flex=0.8;    // Idealized whole-cheek deflection, NOT a force prediction.
/* [Exposed edge finish] */
edge_chamfer=0.6;
clip_edge_chamfer=0.45;
clip_tip_radius=1.2;
spout_end_chamfer=0.6;
/* [Output] */
part="assembly"; // [assembly,tray,rigid_plate,inserts_plate,stand,comb,pour_spout,clips,clip,fit_sample,clip_detail,cutaway,spout_fit_sample]
show_bags=true;
show_pills=true;
$fn=64;
/* [Hidden] */
eps=0.02;
steps=16;
deck_w=days*bag_pitch+8;
deck_d=deck_depth;
row_y=39.3;
frame_w=deck_w+2*frame_margin;
frame_d=deck_d+2*frame_margin;
total_drop=funnel_drop+spout_length;
floor_h=bag_height+bag_bottom_clearance+total_drop-bag_insertion;
rim_top=floor_h+rim_h;
collar_bottom=floor_h-12;    // Deep front crossbeam supports the full row.
neck_w=throat_w+2*spout_wall;
neck_d=throat_d+2*spout_wall;
clip_stroke=8.2;
clip_pitch_x=22;
clip_pitch_y=48;
outer_perimeter=2*(neck_w-neck_d)+PI*neck_d;
clip_bbox_x0=0.6;
clip_bbox_w=11.2;
clip_cols=days;
clip_layout_x=30;
liner_end_y=frame_margin+row_y+mouth_w/2+divider_t/2;
clip_layout_y=liner_end_y-liner_outer_inset+7;
comb_top=floor_h+divider_h;
comb_head_z=floor_h+4;
comb_head_x=[20,frame_w-20];
pour_arch_base=floor_h-pour_notch_depth;
pour_arch_top=pour_arch_base+pour_notch_taper;
tray_print_x=0;
tray_print_y=deck_d;
spout_layout_x=195;
spout_layout_y=80;
latch_y=frame_d-latch_center_y_offset;
latch_z=floor_h-latch_center_drop;
spout_print_base=24;
spout_print_v=47;

assert(latch_cheek_inside>=3.35,"retain a broad solid tab");
assert(rim_inside_x(-latch_center_drop+latch_boss_height/2+latch_hole_clearance)-latch_cheek_inside-latch_seat_clearance>=2.4,"retain solid collar backing above the catch");
assert(rim_inside_x(latch_cheek_top+latch_seat_clearance)-latch_cheek_inside-latch_seat_clearance>=2.4,"retain a substantial wall behind the entire upper tab seat");
assert(latch_boss_projection<=1 && latch_boss_width>=8 && latch_boss_height>=3,"short stout integral catches only");
assert(latch_cheek_top<0 && latch_cheek_bottom>=-return_spout_base+0.4,"raised tab must start inside the spout floor envelope");
assert(latch_install_flex<=1,"check broad cheek deflection physically");
assert(divider_release_pinch<=3,"retain divider release geometry");
assert(rim_h-divider_h>=rim_flare+2*rim_chamfer,"leave room for the raised lip and its bevels");
assert(rim_flare>0 && rim_flare<=1,"retain MK3S+ brim clearance");
assert(liner_outer_inset-insert_clearance+rim_base_thickening>=2.4,"retain the outer rim shell");
assert(liner_lower_wall>=1 && liner_bottom>seat_clearance/2,"keep the liner seat above the tray bevel");
assert(edge_chamfer>0 && edge_chamfer<divider_t/3,"invalid edge finish");
assert(clip_edge_chamfer>0 && clip_edge_chamfer<clip_head_t/2,"clip chamfer too large");
assert(spout_end_chamfer>0 && 2*spout_end_chamfer<=return_spout_wall-1,"keep material at the pour lip");
assert(days>=1 && days<=7 && floor(days)==days,"days must be 1..7");
assert(bag_pitch>=bag_filled_thickness+6,"leave at least 6 mm between assumed filled-bag thicknesses");
assert(mouth_d+2*spout_wall+1<=bag_pitch,"funnel shells need at least 1 mm between them");
assert(deck_w<=240 && deck_d<=200 && frame_w+2<=245 && frame_d+2<=205,
       "tray or stand exceeds MK3S+ margin; reduce days/pitch");
assert(rim_top<=205 && floor_h-total_drop+bag_insertion-bag_height>=10,"invalid stand height");
assert(throat_w>=28 && throat_d>=16 && throat_w>throat_d,"keep generous rounded throats");
assert(mouth_w>throat_w && mouth_d>throat_d,"inlets must be larger than throats");
assert(outer_perimeter+2*(clip_front_at(total_drop-bag_insertion)-neck_w/2)<2*zipper_usable_width-6,"neck too large for assumed zipper opening");
assert(funnel_drop>max(mouth_w-throat_w,mouth_d-throat_d),"keep self-supporting funnel walls");
assert(clip_key_u-(clip_key_t+2*clip_clearance)/2-mouth_w/2>=receiver_min_wall,"keep a substantial web between socket and inlet");
assert(clip_front_top-0.25-clip_arm_t-clip_pocket_clearance-clip_key_u-(clip_key_t+2*clip_clearance)/2>=receiver_min_wall,"keep a substantial outer socket wall");
assert(clip_upper_straight>=clip_head_t+clip_key_depth+0.4+9,"straight clip section must cover the full insertion sweep");
assert(clip_socket_w>=clip_width+0.5 && clip_key_u-(clip_key_t+2*clip_clearance)/2>mouth_w/2,"key socket must remain outside the pill inlet");
assert(divider_t+1.8<=bag_pitch-mouth_d && divider_foot_depth+0.5<floor_t,"invalid divider seat");
assert(return_spout_outlet>=14 && pour_half_width(0)>return_spout_outlet/2,"invalid pouring channel");
assert(clip_anchor_end<=total_drop-bag_insertion-4,"keep collar above bag insertion zone");
assert(pour_notch_depth>=30 && pour_notch_depth<=90 && pour_notch_taper<pour_notch_depth,"invalid corner notch");

function fx(i)=4+bag_pitch*(i+0.5);
function station(i)=[fx(i),row_y,90];
function progress(d)=d<=inlet_chamfer ? 0 :
    1-pow(1-(min(d,funnel_drop)-inlet_chamfer)/(funnel_drop-inlet_chamfer),2);
function inner_w(d)=d<=inlet_chamfer ? mouth_w-2*d :
    mouth_w-2*inlet_chamfer+(throat_w-mouth_w+2*inlet_chamfer)*progress(d);
function inner_d(d)=d<=inlet_chamfer ? mouth_d-2*d :
    mouth_d-2*inlet_chamfer+(throat_d-mouth_d+2*inlet_chamfer)*progress(d);
module at_outlet(i) { s=station(i); translate([s[0],s[1],0]) rotate([0,0,s[2]]) children(); }
module capsule(w,d) { hull() for(s=[-1,1]) translate([s*(w-d)/2,0]) circle(d=d); }
module rr(w,d,r) { translate([r,r]) offset(r=r) square([w-2*r,d-2*r]); }
// A convex bicone gives a 45-degree edge break on both broad faces of
// an extruded profile. Its 24-sided ring approximates a circular offset.
module edge_kernel(c) {
    cylinder(r1=c,r2=0,h=c,$fn=24);
    mirror([0,0,1]) cylinder(r1=c,r2=0,h=c,$fn=24);
}
module beveled_extrude(h,c) {
    assert(h>2*c,"edge break exceeds part height");
    minkowski() {
        translate([0,0,c]) linear_extrude(h-2*c) offset(delta=-c) children();
        edge_kernel(c);
    }
}
module centered_rr(w,d,r) { translate([-w/2,-d/2]) rr(w,d,r); }
module section(w,d,depth) { translate([0,0,-depth-eps]) linear_extrude(eps) capsule(w,d); }
module funnel_loft(extra=0) {
    // 45-degree lead-in chamfer, then a smooth easing to a vertical neck.
    // No horizontal throat or peaked roof is present in the pill path.
    depths=concat([0,inlet_chamfer],[for(j=[1:steps]) inlet_chamfer+(funnel_drop-inlet_chamfer)*j/steps]);
    for(j=[0:len(depths)-2]) hull() {
        section(inner_w(depths[j])+2*extra,inner_d(depths[j])+2*extra,depths[j]);
        section(inner_w(depths[j+1])+2*extra,inner_d(depths[j+1])+2*extra,depths[j+1]);
    }
}
function outer_shell_points(d)=
    let(shrink=max(0,d-total_drop+tip_chamfer),r=inner_d(d)/2+spout_wall-shrink,
        blend=1-smooth(min(1,max(0,(d-10)/(clip_anchor_end-10)))),
        rx=r+(4-r)*blend,front=d<clip_anchor_end?max(inner_w(d)/2+spout_wall,anchor_front_at(d)):inner_w(d)/2+spout_wall-shrink,
        back=inner_w(d)/2+spout_wall-shrink)
    concat([for(a=[90:360/$fn:270]) [-front+rx+rx*cos(a),r*sin(a)]],
           [for(a=[270:360/$fn:450]) [back-r+r*cos(a),r*sin(a)]]);
module outer_funnel() {
    // A single indexed loft gives every ring the same vertices. This avoids
    // overlapping skins and triangle fans where an added guide met the tube.
    depths=concat([0,inlet_chamfer],[for(d=[1:0.5:funnel_drop]) d],[total_drop-tip_chamfer,total_drop]);
    n=len(outer_shell_points(0)); rings=len(depths);
    points=[for(d=depths) for(p=outer_shell_points(d)) [p[0],p[1],-d]];
    faces=concat([[for(i=[0:n-1]) i]],[[for(i=[n-1:-1:0]) (rings-1)*n+i]],
        [for(j=[0:rings-2]) for(i=[0:n-1]) each
            [[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n],
             [j*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n]]]);
    polyhedron(points,[for(f=faces) [for(i=[len(f)-1:-1:0]) f[i]]],convexity=10);
}
module flow_void(shrink=0) {
    if(shrink==0) {
        translate([0,0,-eps]) linear_extrude(1) capsule(mouth_w,mouth_d);
        funnel_loft(0);
        translate([0,0,-total_drop-0.1]) linear_extrude(spout_length+0.2)
            capsule(throat_w,throat_d);
        hull() {
            section(throat_w,throat_d,total_drop-0.3);
            section(throat_w+0.4,throat_d+0.4,total_drop+0.1);
        }
    } else {
        // Conservative interior probe, strictly clear of the manufactured skin.
        depths=concat([0,inlet_chamfer],[for(j=[1:steps]) inlet_chamfer+(funnel_drop-inlet_chamfer)*j/steps]);
        for(j=[0:len(depths)-2]) hull() {
            section(inner_w(depths[j])-2*shrink,inner_d(depths[j])-2*shrink,depths[j]);
            section(inner_w(depths[j+1])-2*shrink,inner_d(depths[j+1])-2*shrink,depths[j+1]);
        }
        translate([0,0,-total_drop-0.05]) linear_extrude(spout_length+0.1)
            capsule(throat_w-2*shrink,throat_d-2*shrink);
    }
}
function smooth(t)=t*t*(3-2*t);
// These same inset functions generate the rim AND the spout root. The
// diagonal section converts a normal inset to sqrt(2) times that distance.
function rim_outside_x(z)=-min(max(0,z+12),rim_base_thickening+min(rim_flare-rim_base_thickening,max(0,z-divider_h)))+
    max(0,min(rim_chamfer,z-rim_h+rim_chamfer));
function rim_inside_x(z,height=rim_h)=frame_margin-seat_clearance/2-seat_relief/2+
    (z<seat_clearance/2 ? min(seat_depth+seat_clearance/2,seat_clearance/2-z) :
    z>height-rim_chamfer ? -min(rim_chamfer,z-height+rim_chamfer) : 0);
function bezier(a,b,c,d,t)=pow(1-t,3)*a+3*pow(1-t,2)*t*b+3*(1-t)*t*t*c+t*t*t*d;
function pour_t_at_u(u,a=0,b=1,n=24)=n==0 ? (a+b)/2 : pour_u((a+b)/2)<u ? pour_t_at_u(u,(a+b)/2,b,n-1) : pour_t_at_u(u,a,(a+b)/2,n-1);
function pour_u(t)=bezier(0,4,return_spout_length*0.45,return_spout_length,t);
function pour_half_width(t)=bezier((frame_margin+10-rim_inside_x(seat_clearance/2))*sqrt(2),
    (frame_margin+10-rim_inside_x(seat_clearance/2))*sqrt(2)-4,
    return_spout_outlet/2,return_spout_outlet/2,t);
function pour_outer_half_width(t)=bezier((frame_margin+10+rim_base_thickening)*sqrt(2),(frame_margin+10+rim_base_thickening)*sqrt(2)-4,
    return_spout_outlet/2+return_spout_wall,return_spout_outlet/2+return_spout_wall,t);
module pour_transform() { translate([10,deck_d-10]) rotate(135) children(); }
module pour_outline(extra=0) {
    polygon(concat(
        [for(j=[0:48]) [pour_u(j/48),extra==0 ? pour_half_width(j/48) : pour_outer_half_width(j/48)]],
        [for(j=[48:-1:0]) [pour_u(j/48),-(extra==0 ? pour_half_width(j/48) : pour_outer_half_width(j/48))]]));
}
function edge_normal(a,b)=let(v=b-a) [v[1],-v[0]]/norm(v);
function offset_points(p,d)=[for(i=[0:len(p)-1]) let(
    n0=edge_normal(p[(i+len(p)-1)%len(p)],p[i]),n1=edge_normal(p[i],p[(i+1)%len(p)]))
    p[i]+d*(n0+n1)/(1+n0*n1)];
function reverse_points(p)=[for(i=[len(p)-1:-1:0])p[i]];
module profile_loft(sections,axis="x") {
    // Sections contain [longitudinal position, CCW 2D contour]. All sections
    // retain identical vertex counts. OpenSCAD uses inward face winding.
    n=len(sections[0][1]); m=len(sections);
    points=[for(s=sections) for(p=s[1]) axis=="z"?[p[0],p[1],s[0]]:[s[0],p[0],p[1]]];
    faces=concat([[for(i=[0:n-1])i]],[[for(i=[n-1:-1:0])(m-1)*n+i]],
        [for(j=[0:m-2])for(i=[0:n-1])each
            [[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n],[j*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n]]]);
    polyhedron(points,faces,convexity=12);
}
function spout_outer_points(t)=let(ow=pour_outer_half_width(t),
    blend=smooth(t),h=rim_h+(return_spout_lip_h-rim_h)*blend,
    cb=rim_chamfer*(sqrt(2)*(1-blend)+blend),
    // Keep a small nonzero shoulder at the outlet so all loft vertices
    // remain distinct. At the root this is the rim's exact 45-degree flare.
    shoulder=(rim_flare-rim_base_thickening)*(1-blend)+0.02*blend,
    flare=shoulder*(sqrt(2)*(1-blend)+blend),
    lo=h-(rim_h-divider_h),hi=lo+shoulder,
    bottom=max(0.02,edge_chamfer*smooth(min(1,pour_u(t)/8))),
    // Continue the stand's lower shoulder into the deeper spout base.
    // It fades smoothly along the channel and disappears at the outlet.
    lower_ow=ow-rim_base_thickening*sqrt(2)*(1-blend),
    // A 0.005 mm allowance separates the adjoining shoulder breakpoints,
    // avoiding coincident boolean edges after native/local conversion.
    lower_z=(floor_h-12)-floor_h,
    shoulder_z=(floor_h+(-12+rim_base_thickening))-floor_h+0.005)
    [[-lower_ow+bottom,-return_spout_base],[lower_ow-bottom,-return_spout_base],
     [lower_ow,-return_spout_base+bottom],[lower_ow,lower_z],
     [ow,shoulder_z],[ow,lo],[ow+flare,hi],
     [ow+flare,h-rim_chamfer],[ow+flare-cb,h],
     [-ow-flare+cb,h],[-ow-flare,h-rim_chamfer],
     [-ow-flare,hi],[-ow,lo],[-ow,shoulder_z],
     [-lower_ow,lower_z],[-lower_ow,-return_spout_base+bottom]];
function spout_inner_points(t,bevel=0)=let(u=pour_u(t),blend=smooth(min(1,u/12)),iw=pour_half_width(t),
    h=rim_h+(return_spout_lip_h-rim_h)*smooth(t),z=-return_spout_drop*smooth(t),
    cb=rim_chamfer*(sqrt(2)*(1-smooth(t))+smooth(t)),
    rz=seat_clearance/2*(1-blend)+2*blend,
    rv=(rim_inside_x(0)-rim_inside_x(seat_clearance/2))*sqrt(2)*(1-blend)+2*blend,
    curve=[for(a=[0:10]) [iw-rv+rv*((1-blend)*(1-a/10)+blend*cos(90*a/10)),
        z+rz*((1-blend)*(1-a/10)+blend*(1-sin(90*a/10)))]],
    main=reverse_points(concat(curve,[for(a=[10:-1:0])[-curve[a][0],curve[a][1]]],[[-iw,25],[iw,25]])),
    side=[[iw-0.001,h-rim_chamfer],[iw+cb,h],[iw+cb,25],[iw-0.001,25]])
    bevel==0?main:bevel==1?side:reverse_points([for(p=side)[-p[0],p[1]]]);
// Shared solid wall profile: the fixed rim and spout use identical contours.
module pour_body_local() {
    cut_u=return_spout_length-spout_end_chamfer;
    cut_t=pour_t_at_u(cut_u);
    difference() {
        // Slightly inset the hidden rear edge to avoid a coplanar tab seam.
        profile_loft(concat([[-0.10,[for(p=spout_outer_points(0))[p[0]+sign(p[0])*0.08,p[1]]]]],
            [for(j=[0:48])let(t=cut_t*j/48)[pour_u(t),spout_outer_points(t)]],
            [[return_spout_length,offset_points(spout_outer_points(1),-spout_end_chamfer)]]));
        for(bevel=[-1:1]) profile_loft(concat(
            [[-1,[for(p=spout_inner_points(0,bevel))[p[0]+sign(p[0]),p[1]]]]],
            [for(j=[0:48])let(t=cut_t*j/48)[pour_u(t),spout_inner_points(t,bevel)]],
            [[return_spout_length,offset_points(spout_inner_points(1,bevel),spout_end_chamfer)],
             [return_spout_length+1,offset_points(spout_inner_points(1,bevel),spout_end_chamfer)]]));
    }
}
// Reflection maps the left side wall to the rear side wall at this corner.
module at_mount_wall(side) {
    if(side==0) children();
    else multmatrix([[0,-1,0,frame_d],[-1,0,0,frame_d],[0,0,1,0],[0,0,0,1]]) children();
}
module native_to_pour() {
    rotate(-135)translate([-frame_margin-10,-frame_margin-deck_d+10,-floor_h])children();
}
function cheek_bend(y,flex,x=latch_cheek_inside)=let(
    u=(-x+y-(frame_margin+deck_d-10-frame_margin-10))/sqrt(2),
    catch_u=(-latch_cheek_inside+latch_y-(deck_d-20))/sqrt(2))
    flex*smooth(min(1,max(0,(-0.04-u)/(-0.04-catch_u))));
// Include the lower stand shoulder breakpoints so wider tabs stay flush.
function cheek_levels(bottom,top)=concat([bottom,bottom+0.5],
    [for(z=[-12,-12+rim_base_thickening])if(z>bottom+0.5 && z<top-0.5)z],
    [top-0.5,top]);
function cheek_points(z,flex=0,clearance=0)=let(
    outer=rim_outside_x(z)-clearance,inner=latch_cheek_inside+clearance,
    y0=latch_cheek_start-clearance,y1=latch_cheek_end+clearance,r=1.0)
    [for(p=concat(
      [for(a=[180:15:270])[outer+r+r*cos(a),y0+r+r*sin(a)]],
      [for(a=[270:15:360])[inner-r+r*cos(a),y0+r+r*sin(a)]],
      [for(a=[0:15:90])[inner-r+r*cos(a),y1-r+r*sin(a)]],
      [for(a=[90:15:180])[outer+r+r*cos(a),y1-r+r*sin(a)]]))
      [p[0]-cheek_bend(p[1],flex,p[0]),p[1]]];
// The complete lower edge is bevelled through the tab's thickness.
// In the inverted stand print, its matching pocket roof grows at 45 degrees.
module cheek_lower_cut(clearance=0) {
    // Polygon is native X/Z; the opening is extended slightly for fit.
    z=latch_cheek_bottom-clearance;
    outer=rim_outside_x(latch_cheek_bottom);
    translate([0,latch_cheek_end+4,0])rotate([90,0,0])
      linear_extrude(latch_cheek_end-latch_cheek_start+8)
        polygon([[-5,floor_h-30],[15,floor_h-30],
          [15,floor_h+z+15-outer],[-5,floor_h+z-5-outer]]);
}
module spout_cheek_left(flex=0) {
    difference() {
      profile_loft([for(z=cheek_levels(latch_cheek_bottom,latch_cheek_top))
        [floor_h+z,offset_points(cheek_points(z,flex),
          (z==latch_cheek_bottom||z==latch_cheek_top)?-0.5:0)]],"z");
      translate([-cheek_bend(latch_y,flex),0,0])cheek_lower_cut();
    }
    // Short solid catch; its 3 mm height is fully rooted in the raised tab.
    translate([0,0,latch_z-latch_boss_height/2])beveled_extrude(latch_boss_height,0.25)
      polygon([for(p=[
       [latch_cheek_inside-1,latch_y-4],
       [latch_cheek_inside,latch_y-4],
       [latch_cheek_inside+latch_boss_projection,latch_y-1.5],
       [latch_cheek_inside+latch_boss_projection,latch_y+4],
       [latch_cheek_inside-1,latch_y+4]])[p[0]-cheek_bend(p[1],flex,p[0]),p[1]]]);
}
module spout_rebate_left() {
    intersection() {
      translate([frame_margin,frame_margin,floor_h])pour_transform()
        translate([-80,-90,-40])cube([79.88,180,80]);
      difference() {
      profile_loft([for(z=cheek_levels(latch_cheek_bottom-latch_seat_clearance,latch_cheek_top+latch_seat_clearance))
        [floor_h+z,let(p=cheek_points(z,0,latch_seat_clearance))
          [for(pt=p)[pt[0]<1?-3:pt[0],pt[1]]]]],"z");
      cheek_lower_cut(latch_seat_clearance);
      }
    }
}
module spout_latch_hole_left() {
    w=latch_boss_width+2*latch_hole_clearance;
    h=latch_boss_height+2*latch_hole_clearance;
    // The native downward-pointing roof prints UP as a 45-degree apex in
    // the rim-down stand. No flat ceiling over the enclosed catch opening.
    translate([latch_cheek_inside-0.1,latch_y,latch_z])rotate([90,0,90])
      linear_extrude(latch_hole_reach-latch_cheek_inside+1)
        polygon([[-w/2,-h/2],[0,-h/2-w/2],[w/2,-h/2],[w/2,h/2],[-w/2,h/2]]);
}
module spout_rebates_and_holes() {for(side=[0,1])at_mount_wall(side){spout_rebate_left();spout_latch_hole_left();}}
module pour_spout_local(flex=0) {
    union() {
        pour_body_local();
        intersection(){
          native_to_pour()for(side=[0,1])at_mount_wall(side)spout_cheek_left(flex);
          // Tabs begin after the body in print Z; overlap the straight root
          // section without a near-tangent boolean seam at U=0.
          translate([-80,-90,-40])cube([79.96,180,80]);
        }
    }
}
module pour_spout_native(flex=0) {
    translate([frame_margin,frame_margin,floor_h])pour_transform()pour_spout_local(flex);
}
module spout_insert_pose(distance=0,flex=0) {
    translate([frame_margin,frame_margin,floor_h])pour_transform()
        translate([distance,0,0])pour_spout_local(flex);
}
module pour_spout_print() {
    translate([spout_print_base,spout_print_v,return_spout_length])rotate([0,90,0])pour_spout_local();
}
function capsule_points(w,d)=concat(
    [for(a=[90:360/$fn:270])[-(w-d)/2+d/2*cos(a),d/2*sin(a)]],
    [for(a=[270:360/$fn:450])[(w-d)/2+d/2*cos(a),d/2*sin(a)]]);
function divider_head_points()=[for(p=capsule_points(comb_head_x[1]-comb_head_x[0]+6,6))
    p+[(comb_head_x[0]+comb_head_x[1])/2,divider_rail_y]];
function divider_body_points(i)=[for(p=capsule_points(frame_margin+row_y+mouth_w/2-8+divider_t,divider_t))
    [-p[1]+frame_margin+4+i*bag_pitch,p[0]+(8+frame_margin+row_y+mouth_w/2)/2]];
module divider_head_plan(extra=0) {
    hull() for(x=comb_head_x) translate([x,divider_rail_y]) circle(r=3+extra);
}
module divider_seat_wedge(clearance=0) {
    // A 45-degree seat closes gradually during the rim-down print.
    translate([-1,0,floor_h]) rotate([90,0,90]) linear_extrude(frame_w+2)
        polygon([[0,8.6+clearance],[10,-1.4+clearance],[10,9],[0,9]]);
}
module divider_body_plan(i,foot=false,extra=0) {
    x=frame_margin+4+i*bag_pitch;
    hull() for(y=foot ? [12,frame_margin+row_y+mouth_w/2-1] : [8,frame_margin+row_y+mouth_w/2]) translate([x,y])
        circle(d=(foot ? divider_foot_w : divider_t)+2*extra);
}
module divider_floor_grooves() {
    if(days>1) for(i=[1:days-1]) translate([-frame_margin,-frame_margin,-divider_foot_depth-0.2])
        linear_extrude(divider_foot_depth+0.4) divider_body_plan(i,true,0.2);
}
// Keep the upper clip straight so its full insertion sweep leaves a
// substantial outer socket wall. Blend smoothly into the existing grip.
function clip_front_original(d)=clip_front_top+(clip_front_bottom-clip_front_top)*smooth(min(total_drop,max(0,d))/total_drop);
function clip_front_at(d)=let(t=smooth(min(1,max(0,(d-clip_upper_straight)/(32-clip_upper_straight)))))
    clip_front_top*(1-t)+clip_front_original(d)*t;
// Widen the curved transition across the profile so it does not pinch
// into a thin neck when the upper straight section blends into the grip.
function clip_inner_at(d)=let(slope=(clip_front_at(d+0.1)-clip_front_at(d-0.1))/0.2)
    clip_front_at(d)-0.25-clip_arm_t*sqrt(1+slope*slope);
module clip_arm_plan(extra=0) {
    // Plane is outward distance U versus vertical Z. Head is recessed;
    // lower paddle stands outside the uninterrupted bag-insertion neck.
    depths=concat([0,clip_upper_straight],[for(j=[clip_upper_straight+1:42])j]);
    polygon(concat(
        [for(j=depths) [clip_front_at(j)-0.25+extra,-j]],
        [for(i=[len(depths)-1:-1:0])let(j=depths[i]) [clip_inner_at(j)-extra,-j]]));
}
module clip_profile(pads=true) {
    offset(r=0.3) offset(delta=-0.3) union() {
        offset(r=clip_tip_radius) offset(delta=-clip_tip_radius) clip_arm_plan();
        translate([clip_key_u-clip_key_t/2,-clip_head_t-clip_key_depth]) square([clip_key_t,clip_key_depth+0.5]);
        translate([clip_key_u-clip_key_t/2,-clip_head_t]) square([clip_front_top-0.25-clip_key_u+clip_key_t/2,clip_head_t]);
        if(pads) {
            d=40;
            translate([clip_inner_at(d)+0.8-clip_pad_interference,-d]) circle(r=0.8);
        }
    }
}
module profile_to_funnel() { rotate([90,0,180]) children(); }
module clip_socket_cut() {
    // Blind key socket opens on the dry top, above the bag mouth.
    translate([-clip_key_u-(clip_key_t+2*clip_clearance)/2,-clip_socket_w/2,-clip_head_t-clip_key_depth-0.4])
        cube([clip_key_t+2*clip_clearance,clip_socket_w,clip_key_depth+0.4]);
    translate([-clip_front_top-0.3,-clip_socket_w/2,-clip_head_t])
        cube([clip_front_top+0.3-clip_key_u+clip_key_t/2+0.2,clip_socket_w,clip_head_t+0.5]);
    // Open the paddle recess through the front edge: no thin front strip.
    // Recess the entire rigid insertion sweep, rather than forcing a curved
    // paddle to scrape or flex around the funnel during insertion.
    intersection() {
      translate([-50,-20,-clip_anchor_end]) cube([60,40,clip_anchor_end+3]);
      translate([0,-clip_socket_w/2,0]) profile_to_funnel() linear_extrude(clip_socket_w)
        union() for(lift=[0:1:9]) translate([0,lift]) {
            polygon(concat(
                [[row_y+5,2],[row_y+5,-total_drop]],
                [for(j=[42:-1:0]) [clip_inner_at(j)-clip_pocket_clearance,-j]],
                [[row_y+5,2]]));
        }
    }
}
function anchor_front_at(d)=d<=10 ? clip_front_at(d) :
    clip_front_at(10)+(neck_w/2-clip_front_at(10))*smooth(min(1,(d-10)/(clip_anchor_end-10)));
module tray_native() {
    difference() {
        union() {
            // The 45-degree underside perimeter is also the stand's seat.
            hull() {
                translate([0,0,-eps]) linear_extrude(eps) rr(deck_w,deck_d,deck_corner_r);
                translate([floor_t,floor_t,-floor_t]) linear_extrude(eps)
                    rr(deck_w-2*floor_t,deck_d-2*floor_t,deck_corner_r-floor_t);
            }
            for(i=[0:days-1]) at_outlet(i) { outer_funnel(); }
        }
        for(i=[0:days-1]) at_outlet(i) { flow_void(); clip_socket_cut(); }
        divider_floor_grooves();
        pour_transform() translate([-0.15,-35,-floor_t-0.1]) cube([return_spout_length+20,70,floor_t+1]);

    }
}
module tray_print() { translate([tray_print_x,tray_print_y,0]) rotate([180,0,0]) tray_native(); }
module rim_plan(inset) {
    translate([inset,inset]) rr(frame_w-2*inset,frame_d-2*inset,deck_corner_r+frame_margin-inset);
}
module frame_outer() {
    // Exact indexed sections avoid thin overlap skins at the raised shoulder.
    levels=[collar_bottom-floor_h,-12+rim_base_thickening,divider_h,divider_h+rim_flare-rim_base_thickening,rim_h-rim_chamfer,rim_h];
    profile_loft([for(z=levels)[floor_h+z,rim_points(rim_outside_x(z))]],"z");
}
module socket_cut(height=rim_h) {
    levels=[collar_bottom-floor_h-1,-seat_depth,seat_clearance/2,height-rim_chamfer,height,height+1];
    profile_loft([for(z=levels)[floor_h+z,rim_points(rim_inside_x(z,height))]],"z");
}
function front_x(t,y)=let(R=deck_corner_r+frame_margin) R-sqrt(pow(R-t,2)-pow(y-R,2));
module wall_support() {
    // Constant outer enclosure with an eased cavity: broad wall panels,
    // thicker roots and a wider foot, all staying within the same footprint.
    levels=[-eps,edge_chamfer,4,8,collar_bottom-8,collar_bottom+eps];
    thickness=[support_root_t-edge_chamfer,support_root_t,support_root_t,support_wall_t,support_wall_t,support_root_t];
    difference() {
        union() {
            translate([0,0,edge_chamfer]) linear_extrude(collar_bottom+eps-edge_chamfer) rr(frame_w,frame_d,deck_corner_r+frame_margin);
            hull() {
                translate([edge_chamfer,edge_chamfer,0]) linear_extrude(eps)
                    rr(frame_w-2*edge_chamfer,frame_d-2*edge_chamfer,deck_corner_r+frame_margin-edge_chamfer);
                translate([0,0,edge_chamfer]) linear_extrude(eps) rr(frame_w,frame_d,deck_corner_r+frame_margin);
            }
        }
        for(j=[0:len(levels)-2]) hull() {
            for(k=[j,j+1]) {
                t=thickness[k];
                translate([t,t,levels[k]]) linear_extrude(eps)
                    rr(frame_w-2*t,frame_d-2*t,deck_corner_r+frame_margin-t);
            }
        }
        translate([-1,-1,-eps]) cube([frame_w+2,front_open_depth+1,collar_bottom+2*eps]);
        hull() {
            translate([-1,-1,-eps]) cube([frame_w+2,front_open_depth+1+edge_chamfer,eps]);
            translate([-1,-1,edge_chamfer]) cube([frame_w+2,front_open_depth+1,eps]);
        }
        // Ease both vertical corners at each end of the open front. These
        // trims follow the rounded enclosure and its changing inner wall.
        for(side=[0,1]) translate([side*frame_w,0,0]) scale([side==0?1:-1,1,1]) {
            linear_extrude(collar_bottom+eps) polygon([
                [-1,front_open_depth-eps],
                [front_x(0,front_open_depth)+edge_chamfer,front_open_depth-eps],
                [front_x(0,front_open_depth+edge_chamfer)-eps,front_open_depth+edge_chamfer],[-1,front_open_depth+edge_chamfer]]);
            for(j=[0:len(levels)-2]) hull() for(k=[j,j+1]) {
                t=thickness[k];
                translate([0,0,levels[k]]) linear_extrude(eps) polygon([
                    [front_x(t,front_open_depth)-edge_chamfer,front_open_depth-eps],
                    [front_x(t,front_open_depth)+2,front_open_depth-eps],
                    [front_x(t,front_open_depth+edge_chamfer)+2,front_open_depth+edge_chamfer],
                    [front_x(t,front_open_depth+edge_chamfer)+eps,front_open_depth+edge_chamfer]]);
            }
        }
    }
}
module pour_clearance() {
    translate([frame_margin,frame_margin+deck_d,pour_arch_top])
        rotate([0,0,180/$fn]) cylinder(r=return_radius,h=rim_top-pour_arch_top+1);
    translate([frame_margin,frame_margin+deck_d,pour_arch_base])
        rotate([0,0,180/$fn]) cylinder(r1=0.05,r2=return_radius,h=pour_notch_taper);
    // Preserve the original lower pocket. The upper pocket
    // grows with the raised flare; a small overlap keeps the two cutters
    // from leaving numerical slivers where their boundaries meet.
    translate([frame_margin,frame_margin,floor_h-return_spout_base])
        pour_transform() linear_extrude(return_spout_base+divider_h+0.2)
            offset(delta=insert_clearance) pour_outline(return_spout_wall);
    translate([frame_margin,frame_margin,floor_h]) pour_transform() intersection() {
        translate([-insert_clearance-0.02,-80,divider_h-0.05])
            cube([return_spout_length+5,160,rim_h-divider_h+2]);
        outline=reverse_points(concat(
            [for(j=[0:48])[pour_u(j/48),pour_outer_half_width(j/48)]],
            [for(j=[48:-1:0])[pour_u(j/48),-pour_outer_half_width(j/48)]]));
        profile_loft([
            [divider_h-0.05,offset_points(outline,insert_clearance+0.02)],
            [divider_h+rim_flare-rim_base_thickening,offset_points(outline,insert_clearance+rim_flare-rim_base_thickening+0.02)],
            [rim_h+1,offset_points(outline,insert_clearance+rim_flare-rim_base_thickening+0.02)]],"z");
    }
    // Close this cavity gradually in the rim-down print.
    hull() {
        translate([frame_margin+10,frame_margin+deck_d-10,floor_h-return_spout_base-28.5])
            linear_extrude(eps) circle(r=0.1);
        translate([frame_margin,frame_margin,floor_h-return_spout_base])
            pour_transform() linear_extrude(eps)
                offset(delta=insert_clearance) pour_outline(return_spout_wall);
    }

}
module arch_plan(extra=0) {
    span=frame_d-2*side_arch_end_margin;
    offset(delta=extra) union() {
        translate([side_arch_end_margin,-1]) square([span,side_arch_shoulder+1]);
        translate([frame_d/2,side_arch_shoulder]) scale([span/2,side_arch_rise]) circle(r=1);
    }
}
module arch_section(x,extra=0) {
    translate([x,0,0]) rotate([90,0,90]) linear_extrude(eps) arch_plan(extra);
}
module side_arch_clearance() {
    translate([-1,0,0]) rotate([90,0,90]) linear_extrude(frame_w+2) arch_plan();
    for(side=[0,1]) translate([side*frame_w,0,0]) scale([side==0?1:-1,1,1]) {
        hull(){arch_section(-eps,edge_chamfer);arch_section(edge_chamfer);}
        intersection() {
            hull(){arch_section(support_wall_t-edge_chamfer);arch_section(support_wall_t+eps,edge_chamfer);}
            translate([-1,-1,8]) cube([support_root_t+2,frame_d+2,rim_top]);
        }
        // At the foot the inner wall thickens. Follow that changing face
        // instead of leaving an inset groove inside the arch edge.
        zlevels=[0,edge_chamfer,4,8];
        ts=[support_root_t-edge_chamfer,support_root_t,support_root_t,support_wall_t];
        for(j=[0:len(zlevels)-2]) for(end=[0,1]) hull() for(k=[j,j+1]) {
            y=end==0?side_arch_end_margin:frame_d-side_arch_end_margin;
            outward=end==0?-1:1;
            translate([0,0,zlevels[k]]) linear_extrude(eps) polygon([
                [ts[k]-edge_chamfer,y],[ts[k]+eps,y+outward*edge_chamfer],[ts[k]+eps,y]]);
        }
    }
}
function rim_points(inset)=let(R=deck_corner_r+frame_margin,r=R-inset)concat(
    [for(a=[180:360/$fn:270])[R+r*cos(a),R+r*sin(a)]],
    [for(a=[270:360/$fn:360])[frame_w-R+r*cos(a),R+r*sin(a)]],
    [for(a=[0:360/$fn:90])[frame_w-R+r*cos(a),frame_d-R+r*sin(a)]],
    [for(a=[90:360/$fn:180])[R+r*cos(a),frame_d-R+r*sin(a)]]);
function liner_inner_inset()=rim_inside_x(seat_clearance/2);
module liner_seat_cut() {
    // The lower ledge is level with the liner bottom, preserving the
    // original inner wall below it. In the rim-down print the pocket
    // closes along a 45-degree ramp, then a 1.45 mm short bridge.
    stop=liner_bottom+liner_inner_inset()-liner_lower_wall-liner_outer_inset;
    intersection() {
      // Limit both side recesses to the inlet region, with end clearance.
      translate([-1,-1,floor_h-1]) cube([frame_w+2,liner_end_y+insert_clearance+1,rim_h+3]);
      profile_loft([
        [floor_h+liner_bottom,rim_points(liner_inner_inset()-liner_lower_wall-insert_clearance)],
        [floor_h+stop,rim_points(liner_outer_inset-insert_clearance)],
        [rim_top-rim_chamfer,rim_points(liner_outer_inset-insert_clearance)],
        [rim_top,rim_points(liner_outer_inset-insert_clearance-rim_chamfer)],
        [rim_top+1,rim_points(liner_outer_inset-insert_clearance-rim_chamfer)]],"z");
    }
}
function border_bend(y,pinch)=let(t=min(1,max(0,(y-20)/(liner_end_y-20)))) pinch*t*t*(3-t)/2;
function border_pose_point(p,pinch)=p+[p[0]<frame_w/2?border_bend(p[1],pinch):-border_bend(p[1],pinch),0];
function border_points(inset,pinch)=pinch==0?rim_points(inset):let(R=deck_corner_r+frame_margin,r=R-inset)
    [for(p=concat(
        [for(a=[180:360/$fn:270])[R+r*cos(a),R+r*sin(a)]],
        [for(a=[270:360/$fn:360])[frame_w-R+r*cos(a),R+r*sin(a)]],
        [for(y=[R+2:2:frame_d-R-2])[frame_w-inset,y]],
        [for(a=[0:360/$fn:90])[frame_w-R+r*cos(a),frame_d-R+r*sin(a)]],
        [for(a=[90:360/$fn:180])[R+r*cos(a),frame_d-R+r*sin(a)]],
        [for(y=[frame_d-R-2:-2:R+2])[inset,y]])) border_pose_point(p,pinch)];
module divider_inner_cut(pinch=0) {
    levels=[collar_bottom-floor_h-1,-seat_depth,seat_clearance/2,divider_h-rim_chamfer,divider_h,divider_h+1];
    profile_loft([for(z=levels)[floor_h+z,border_points(rim_inside_x(z,divider_h),pinch)]],"z");
}
module perimeter_liner_native(pinch=0) {
    full=liner_bottom+liner_inner_inset()-liner_lower_wall-liner_outer_inset;
    intersection() {
      // The side border ends in the same transverse plane as the blades.
      translate([-1,-1,floor_h-1]) cube([frame_w+2,liner_end_y+1,rim_h+3]);
      difference() {
        profile_loft([
            [floor_h+liner_bottom,border_points(liner_inner_inset()-liner_lower_wall,pinch)],
            [floor_h+full,border_points(liner_outer_inset,pinch)],
            [comb_top,border_points(liner_outer_inset,pinch)]],"z");
        divider_inner_cut(pinch);
        pour_clearance();
      }
    }
}
module comb_native(pinch=0) {
    difference() {
      union() {
        perimeter_liner_native(pinch);
        intersection() {
            profile_loft([
                [floor_h,divider_head_points()],
                [comb_top-edge_chamfer,divider_head_points()],
                [comb_top,offset_points(divider_head_points(),-edge_chamfer)]],"z");
            divider_seat_wedge(0.05);
        }
        if(days>1) for(i=[1:days-1]) {
            profile_loft([
                [floor_h+0.15,offset_points(divider_body_points(i),-edge_chamfer)],
                [floor_h+0.15+edge_chamfer,divider_body_points(i)],
                [comb_top-edge_chamfer,divider_body_points(i)],
                [comb_top,offset_points(divider_body_points(i),-edge_chamfer)]],"z");
            translate([0,0,floor_h-divider_foot_depth]) linear_extrude(divider_foot_depth+0.3)
                divider_body_plan(i,true);
        }
      }
      for(i=[0:days-1]) translate([frame_margin+fx(i),divider_rail_y,comb_top-0.5])
        linear_extrude(0.6) text(str(i+1),size=4,halign="center",valign="center",font="Liberation Sans:style=Bold");
    }
}
module divider_release_pose(angle=0,pinch=divider_release_pinch,rearward=0,lift=0) {
    translate([0,0.05*angle+rearward,0.1*angle+lift])
        translate([0,8,floor_h+6]) rotate([angle,0,0])
            translate([0,-8,-floor_h-6]) comb_native(pinch);
}
// Broad, integral ledges overlap the actual insert. Their upper faces grow
// inward at 45 degrees in the upside-down stand print; undersides block lift.
module retaining_ledges() {
    z=floor_h+divider_h+retainer_clearance;
    section=[[1.5,z],[retainer_underlap,z],[retainer_nose,z+0.25],[1.5,z+retainer_nose-1.5+0.25]];
    translate([17,0,0]) rotate([90,0,90]) linear_extrude(frame_w-34) polygon(section);
    for(side=[0,1]) translate([side*frame_w,0,0]) scale([side==0?1:-1,1,1])
        translate([0,retainer_side_end,0]) rotate([90,0,0])
            linear_extrude(retainer_side_end-retainer_side_start) polygon(section);
}
module comb_print() { translate([-liner_outer_inset,liner_end_y,comb_top]) rotate([180,0,0]) comb_native(); }
module front_beam_edge_cuts() {
    // Only the exposed front underside is eased. Side and rear walls remain
    // in one plane through the collar joint, without a decorative groove.
    R=deck_corner_r+frame_margin;
    inner=frame_margin+seat_depth-seat_relief/2;
    translate([R,0,collar_bottom]) rotate([90,0,90]) linear_extrude(frame_w-2*R) {
        polygon([[-1,-eps],[edge_chamfer+eps,-eps],[-1,edge_chamfer+1]]);
        polygon([[inner+1,-eps],[inner-edge_chamfer-eps,-eps],[inner+1,edge_chamfer+1]]);
    }
}
// Broad clearance behind the front crossbeam accommodates the solid
// receivers and straight clip tops. The straight front beam remains 7.7 mm deep;
// the 45-degree lead-in stays below the tray's perimeter seat.
module receiver_beam_clearance() {
    hull() {
        translate([10,8.2,floor_h-3])linear_extrude(eps)rr(frame_w-20,8,2);
        translate([10,7.7,floor_h-3.5])linear_extrude(eps)rr(frame_w-20,8.5,2);
    }
    translate([10,7.7,floor_h-12.1])linear_extrude(8.62)rr(frame_w-20,8.5,2);
}
module stand_native() {
    union() {
      difference() {
        union() {
            difference() { frame_outer(); socket_cut(); }
            wall_support();
        }
        pour_clearance();
        side_arch_clearance();
        front_beam_edge_cuts();
        receiver_beam_clearance();
        liner_seat_cut();
        spout_rebates_and_holes();
        intersection() {
            translate([0,0,floor_h-1]) linear_extrude(rim_h+2) divider_head_plan(insert_clearance);
            divider_seat_wedge();
        }

      }

      retaining_ledges();

    }
}
module stand_print() { translate([0,frame_d,rim_top]) rotate([180,0,0]) stand_native(); }
module clip_print() {
    translate([-clip_key_u+clip_key_t/2+0.8,43,0]) beveled_extrude(clip_width,clip_edge_chamfer) clip_profile();
}
module clip_native(pads=true) {
    translate([0,-clip_width/2,0]) profile_to_funnel() beveled_extrude(clip_width,clip_edge_chamfer) clip_profile(pads);
}
module clip_plate() { for(i=[0:days-1]) translate([(i%clip_cols)*clip_pitch_x,floor(i/clip_cols)*clip_pitch_y,0]) clip_print(); }
module rigid_plate() { stand_print(); }
module inserts_plate() {
    comb_print();
    // The clips sit in a separate row behind the shortened divider border.
    translate([clip_layout_x,clip_layout_y,0]) clip_plate();
    translate([spout_layout_x,spout_layout_y,0]) pour_spout_print();
}
module fit_sample() {
    difference() {
        union() {
            outer_funnel();
            translate([0,0,-floor_t]) linear_extrude(floor_t) capsule(mouth_w+6,mouth_d+6);
        }
        flow_void(); clip_socket_cut();
    }
}
module spout_trial_native() {
    union() {
      intersection() {
        stand_native();translate([-1,frame_d-62,floor_h-28])cube([63,63,rim_h+28]);
      }
      // A vertical diagonal brace behind the mating faces joins the two
      // corner wall sections without a horizontal roof or trial base.
      translate([0,0,floor_h-28])linear_extrude(rim_h+28)
        hull(){translate([4,frame_d-60])circle(r=2);translate([60,frame_d-4])circle(r=2);}
    }
}
module spout_receiver_fit_sample() {
    // Same rim-down orientation as the production stand.
    translate([0,63,rim_h+28])rotate([180,0,0])
      translate([1,-frame_d+62,-floor_h+28])spout_trial_native();
}
module sample_print() { rotate([180,0,0]) fit_sample(); }
module bag_demo() {
    // Flexible film is illustrative only. Width is nominal external bag width.
    lip=-total_drop+bag_insertion;
    bottom=lip-bag_height;
    color([0.72,0.86,0.94,0.25]) {
        translate([-bag_width/2,-1,bottom]) cube([bag_width,0.3,bag_height-14]);
        translate([-bag_width/2,6,bottom]) cube([bag_width,0.3,bag_height-14]);
        hull() {
            translate([0,0,lip-0.2]) linear_extrude(0.2) capsule(neck_w+0.4,neck_d+0.4);
            translate([-bag_width/2,-1,lip-14]) cube([bag_width,7.3,0.2]);
        }
    }
}
module tray_in_stand() { translate([frame_margin,frame_margin,floor_h]) tray_native(); }
module all_clips(pads=true) {
    translate([frame_margin,frame_margin,floor_h]) for(i=[0:days-1]) at_outlet(i)
        clip_native(pads);
}
module assembly() {
    color([0.30,0.49,0.53]) stand_native();
    color([0.84,0.87,0.81]) tray_in_stand();
    color([0.40,0.62,0.64]) comb_native();
    color([0.18,0.48,0.62]) pour_spout_native();
    color([0.18,0.48,0.62]) all_clips();
    if(show_bags) translate([frame_margin,frame_margin,floor_h]) for(i=[0:days-1]) at_outlet(i) bag_demo();
    if(show_pills) for(i=[0:7]) translate([deck_w*0.35+(i%4)*10,deck_d/2+floor(i/4)*12,floor_h+2])
        color(i%2 ? [0.91,0.78,0.48] : [0.96,0.96,0.92]) scale([3,5,2]) sphere(1,$fn=24);
}

if(part=="tray") tray_print();
else if(part=="stand") stand_print();
else if(part=="comb") comb_print();
else if(part=="pour_spout") pour_spout_print();
else if(part=="clips") clip_plate();
else if(part=="rigid_plate") rigid_plate();
else if(part=="inserts_plate") inserts_plate();
else if(part=="clip") clip_print();
else if(part=="fit_sample") sample_print();
else if(part=="spout_fit_sample") spout_receiver_fit_sample();
else if(part=="assembly") assembly();
else if(part=="clip_detail") {
    color([0.84,0.87,0.81]) fit_sample();
    color([0.18,0.48,0.62]) translate([0,0,show_bags?0:-16]) clip_native();
    if(show_bags) bag_demo();
}
else if(part=="cutaway") intersection() { assembly(); translate([frame_w/2,-20,-1]) cube([frame_w,frame_d+40,rim_top+20]); }
else assert(false,"Unknown part");
