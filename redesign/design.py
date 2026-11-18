#!/usr/bin/env python3
"""Parametric analytic scoop surfaces + OpenSCAD body, cover and fit samples."""
from pathlib import Path
import json, math, argparse, hashlib, subprocess, os, platform, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
def load():
    return json.loads((ROOT/"config.json").read_text())
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def width_at(y,c):
    s=c["scoop"]; h=s["width"]/2; r=s["plan_corner"]; L=s["length"]
    if y<5:
        return h-5+math.sqrt(max(0,25-(y-5)**2))
    target=h*s["mouth_ratio"]+r
    q=(y-(L*(1-s["nose_fraction"])))/(L*s["nose_fraction"]-r)
    h=h+(target-h)*float(smooth(q))
    if y>L-r: h-=r-math.sqrt(max(0,r*r-(y-(L-r))**2))
    return h
def floor_at(y,c):
    s=c["scoop"]; t=s["floor_t"]; dep=s["depth"]; L=s["length"]; g=s["grip_length"]
    if y<=g:return t+dep-edge_drop(y,0,.8)
    if y<g+15:return t+dep*(1+math.cos(math.pi*(y-g)/15))/2
    return t+s["nose_rise"]*float(smooth((y-(L-22))/22))-edge_drop(L-y,0,.8)
def edge_drop(y,start,r):
    if y>=start+r:return 0.0
    return r-math.sqrt(max(0,r*r-(y-start-r)**2))
def rim_at(y,c):
    s=c["scoop"]; t=s["floor_t"]
    value=t+s["depth"]+(s["nose_rise"]-s["depth"])*float(smooth((y-s["length"]*(1-s["nose_fraction"]))/(s["length"]*s["nose_fraction"])))
    return value-edge_drop(y,0,.8)-edge_drop(s["length"]-y,0,.8)
def clean(mesh):
    mesh.merge_vertices(digits_vertex=7)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    mesh.fix_normals()
    if mesh.volume<0:mesh.invert()
    return mesh
def closed_loft(rows):
    n=len(rows[0]); v=np.array(rows).reshape((-1,3)); faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            k=(i+1)%n;a=j*n+i;b=j*n+k;d=(j+1)*n+i;e=(j+1)*n+k
            faces.extend([[a,b,e],[a,e,d]])
    for j,reverse in [(0,True),(len(rows)-1,False)]:
        row=np.array(rows[j]); center=[0,row[0,1],(row[:,2].min()+row[:,2].max())/2]
        ci=len(v);v=np.vstack([v,center])
        for i in range(n):
            tri=[ci,j*n+i,j*n+(i+1)%n]
            faces.append(tri[::-1] if reverse else tri)
    return clean(trimesh.Trimesh(v,faces,process=False))
def scoop_mesh(c):
    s=c["scoop"]; rows=[]
    for y in np.linspace(0,s["length"],157):
        ho=width_at(y,c); hi=ho-s["wall_t"]
        f=floor_at(y,c); rim=rim_at(y,c); h=max(0,rim-f)
        # Quartic interior is tangent to a circular rim arc. The arc adapts
        # continuously as the sidewall fades out at the open nose; unlike a
        # fixed semicircular rim, it leaves no sharp crease at zero depth.
        phi=math.atan2(4*h,hi);r=s["wall_t"]/(1+math.sin(phi))
        centerx=hi+r*math.sin(phi);centerz=rim-r*math.cos(phi)
        arc=[[centerx+r*math.cos(a),y,centerz+r*math.sin(a)] for a in np.linspace(phi+math.pi/2,0,17)]
        pts=[[-p[0],p[1],p[2]] for p in arc[::-1]]
        for u in np.linspace(-1,1,81)[1:]:pts.append([hi*u,y,f+h*u**4])
        pts+=arc[1:]
        # Flat supported bottom with a 45-degree 0.8 mm print chamfer.
        br=.8
        pts.extend([[ho,y,br],[ho-br,y,0],[-ho+br,y,0],[-ho,y,br]])
        rows.append(pts)
    return closed_loft(rows)
def body_width(c):
    return c["days"]*c["day_pitch"]+2*c["side_margin"]
def centers(c):
    return [c["side_margin"]+(i+.5)*c["day_pitch"] for i in range(c["days"])]
def hinge_span(c):
    h=c["hinge"];return 2*h["body_knuckle_l"]+h["lid_knuckle_l"]+2*h["gap"]
def axle_length(c):return hinge_span(c)+1.2
def coupon_width(c):return hinge_span(c)+12
def guide_z(x,y,c):
    s=c["scoop"]; g=c["guide"]; W=body_width(c)
    front=s["length"]+g["start_gap"]
    f=s["z"]+s["floor_t"]+s["nose_rise"]+g["handoff_downstep"]
    depth=(c["deck_z"]-f)*(1-float(smooth((y-front)/(g["end_y"]-front))))
    center=min(centers(c),key=lambda a:abs(a-x))
    u=abs(x-center)/(s["width"]/2+s["running_clearance"])
    w=max(0,1-u*u)**2
    return c["deck_z"]-depth*w-edge_drop(y,front,.8)
def guide_mesh(c):
    W=body_width(c); front=c["scoop"]["length"]+c["guide"]["start_gap"]
    xs=np.unique(np.r_[np.linspace(0,W,max(3,int(W/.65))),centers(c)])
    ys=np.linspace(front,c["guide"]["end_y"]+.02,66)
    rows=[]
    for y in ys:
        top=[[float(x),float(y),guide_z(float(x),float(y),c)] for x in xs]
        rows.append(top+[[float(x),float(y),c["base_t"]-.1] for x in xs[::-1]])
    # cap triangulation for these non-centered wide rows is handled separately
    n=len(rows[0]);v=np.array(rows).reshape((-1,3));faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            k=(i+1)%n; a=j*n+i;b=j*n+k;d=(j+1)*n+i;e=(j+1)*n+k
            faces.extend([[a,b,e],[a,e,d]])
    # Cap each terrain strip independently: a center fan would cross the
    # concave loading valleys and is not a valid triangulation.
    for j,reverse in [(0,True),(len(rows)-1,False)]:
        for i in range(len(xs)-1):
            a=j*n+i;b=a+1;d=j*n+n-1-i;e=d-1
            for tri in [[a,b,e],[a,e,d]]:
                faces.append(tri[::-1] if reverse else tri)
    return clean(trimesh.Trimesh(v,faces,process=False))
def scad_source(c):
    W=body_width(c);s=c["scoop"];l=c["lid"];h=c["hinge"];e=c["enclosure"]
    C=lambda v:json.dumps(v)
    return f'''// Generated from config.json by design.py. Units: mm.
// Edit config.json and regenerate; analytic sculpted surfaces are in design.py.
part=is_undef(part)?"assembly":part;
lid_angle=is_undef(lid_angle)?110:lid_angle;
day_label=is_undef(day_label)?3:day_label;
days={c["days"]}; W={W}; D={c["depth"]}; pitch={c["day_pitch"]}; margin={c["side_margin"]};
deck={c["deck_z"]}; walltop={c["wall_top"]}; base={c["base_t"]}; webtop={c["bay_web_top"]};
L={s["length"]}; sw={s["width"]}; clear={s["running_clearance"]}; scoop_z={s["z"]};
gfront={s["length"]+c["guide"]["start_gap"]}; gback={c["guide"]["end_y"]};
axis_y=D+{h["axis_y_offset"]}; axis_z={h["axis_z"]}; bore={h["bore_d"]}; hr={h["outer_r"]};
kl={h["body_knuckle_l"]}; ll={h["lid_knuckle_l"]}; kg={h["gap"]};
root_r={h["root_r"]}; coupon_w={coupon_width(c)};
lid_z={l["z"]}; lid_t={l["panel_t"]}; rim_t={l["rim_t"]};
fit={l["seat_clearance"]}; skirt={e["skirt_t"]}; side_t={e["body_side_t"]}; lap={e["side_overlap"]};
front_bottom={e["front_bottom_z"]}; roof_gap={e["roof_clearance"]}; backing_t={e["rear_backing_t"]}; edge_bevel={e["edge_chamfer"]};
rebate=skirt+2*fit; lap_z=walltop-lap+fit;
backing_end=axis_y-7-fit; backing_start=backing_end-backing_t;
$fn=48;
function cx(i)=margin+(i+.5)*pitch;
function groups()=days<3?[W/2]:[W*.25,W*.75];
module rounded2(w,d,r=3){{offset(r=r)offset(delta=-r)square([w,d]);}}
module block(w,d,h,r=1){{linear_extrude(height=h)rounded2(w,d,min(r,min(w,d)/2-.001));}}
module rod_x(length,r){{rotate([0,90,0])cylinder(h=length,r=r);}}
// Round shaft clearance with tangent 45-degree roofs above and below.
// Both body-up and lid-outer-face-down orientations are self supporting.
module bore_x(length,d=bore){{
 r=d/2; q=r/sqrt(2);
 rotate([0,90,0])linear_extrude(length)union(){{
  circle(r=r);
  polygon([[-r*sqrt(2),0],[-q,-q],[q,-q],[r*sqrt(2),0],[q,q],[-q,q]]);
 }}
}}
module tube_x(length,d=bore){{difference(){{rod_x(length,hr);translate([-.1,0,0])bore_x(length+.2,d);}}}}
module raw_scoop(){{import("raw/scoop.stl");}}
module scoop(n=1){{difference(){{raw_scoop(); translate([0,5,{s["floor_t"]+s["depth"]-.55}])linear_extrude(1)text(str(n),size=6,halign="center",valign="center",font="Liberation Sans:style=Bold");}}}}
module side_blend(){{difference(){{cube([3,D-gback,3]);translate([3,0,3])rotate([-90,0,0])cylinder(h=D-gback,r=3);}}}}
module hinge_body(d=bore){{
 for(g=groups())for(a=[-ll/2-kg-kl,ll/2+kg])
 translate([g+a,axis_y,axis_z]){{
   difference(){{union(){{rod_x(kl,hr);translate([0,-hr-2,-axis_z])cube([kl,2*hr+2,axis_z]);}}
     translate([-.1,0,0])bore_x(kl+.2,d);
   }}
 }}
}}
module body(d=bore){{
 difference(){{
 union(){{
  block(W,D,base,3);
  translate([0,gback,0])block(W,D-gback,deck,2);
  import("raw/guides.stl");
  // Each open-front dock has broad webs and a continuous supported base.
  for(i=[0:days]){{
   a=i==0?0:cx(i-1)+sw/2+clear;
   b=i==days?W:cx(i)-sw/2-clear;
   translate([a,0,base-.02])block(b-a,gfront+.02,webtop-base+.02,.8);
  }}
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
 }}
 // Space for the moving middle knuckle, localized at the rear hinge only.
 for(g=groups())translate([g-ll/2-kg,axis_y,axis_z])
   rod_x(ll+2*kg,hr+.45);
 // Rebates retain a substantial inner wall; the cover overlaps from outside.
 translate([-1,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([W-rebate,-1,walltop-lap])cube([rebate+1,D+2,lap+.01]);
 translate([-1,-1,walltop-lap])cube([W+2,rebate+1,lap+.01]);
 }}
}}
module lid_outline(){{translate([fit,-fit-skirt])rounded2(W-2*fit,D+skirt,4);}}
module lid_ring(){{difference(){{lid_outline();offset(delta=-skirt)lid_outline();}}}}
module front_apron_plan(){{intersection(){{lid_outline();translate([rebate,-10])square([W-2*rebate,10-fit]);}}}}
module lid_root_blend(length){{
 // Tangent fillet between the connector underside and the round barrel.
 // The web supports it during exterior-face-down printing.
 cy=-sqrt(hr*hr+2*hr*root_r);
 beta=atan2(root_r,-cy);
 arc=[for(i=[0:32])let(a=90+(beta-90)*i/32)
   [cy+root_r*cos(a),-root_r+root_r*sin(a)]];
 yz=concat([[0,0]],arc);
 rotate([0,90,0])linear_extrude(length)polygon([for(p=yz)[-p[1],p[0]]]);
}}
module lid(d=bore){{
 difference(){{union(){{
  translate([0,0,lid_z])linear_extrude(rim_t)lid_ring();
  translate([0,0,lid_z+rim_t-lid_t])linear_extrude(lid_t)lid_outline();
  // Side overlap is shallow so the rear hinge can turn freely. There is
  // no low rear skirt swinging into the body: the raised back wall closes it.
  difference(){{
   translate([0,0,lap_z])linear_extrude(lid_z-lap_z+.01)lid_ring();
   translate([-1,D-5,lap_z-.1])cube([W+2,20,lap+1]);
  }}
  // Full-depth front apron covers every drawer opening and grip. Its plan
  // follows the same outer curve as the roof, with an eased lower edge.
  translate([0,0,front_bottom+edge_bevel])linear_extrude(lid_z-front_bottom-edge_bevel+.01)front_apron_plan();
  hull(){{
   translate([0,0,front_bottom])linear_extrude(.01)offset(delta=-edge_bevel)front_apron_plan();
   translate([0,0,front_bottom+edge_bevel])linear_extrude(.01)front_apron_plan();
  }}
  // Wide short front lifting lip, rounded in plan.
  translate([W/2-12,-fit-skirt-3,lid_z])block(24,8,rim_t,3);
  for(g=groups())translate([g-ll/2,axis_y,axis_z]){{
   tube_x(ll,d);
   difference(){{
    // The barrel supplies the lower root. Starting the connecting web at
    // the axle axis avoids a thin flat strip below the teardrop bore.
    union(){{
     translate([0,-7,0])cube([ll,7,lid_z+rim_t-axis_z]);
     lid_root_blend(ll);
    }}
    translate([-.1,0,0])bore_x(ll+.2,d);
   }}
   // Flat outer-face pad supports the horizontal barrel when lid is printed
   // outer face down; the pad is within the moving middle knuckle's X span.
   translate([0,-hr,lid_z+rim_t-axis_z-1])cube([ll,2*hr,1]);
  }}
 }}
 // Rear clearance notches around the fixed outer knuckles. These prevent
 // the lid frame sweeping into the body hinge while it rotates.
 for(g=groups())for(a=[-ll/2-kg-kl,ll/2+kg])
  translate([g+a-kg,axis_y-6.6,lap_z-.1])cube([kl+2*kg,12,lid_z+rim_t-lap_z+.2]);
 }}
}}
module axle(g=0,heads=true){{
 len=2*kl+ll+2*kg+2*.6;
 translate([g-len/2,axis_y,axis_z]){{
  rod_x(len,{h["shaft_d"]/2});
  if(heads){{translate([-{h["head_t"]},0,0])rod_x({h["head_t"]},{h["head_d"]/2});translate([len,0,0])rod_x({h["head_t"]},{h["head_d"]/2});}}
 }}
}}
module opened_lid(a=lid_angle){{translate([0,axis_y,axis_z])rotate([-a,0,0])translate([0,-axis_y,-axis_z])lid();}}
module assembly(a=lid_angle){{
 color([.12,.12,.13])body();
 for(i=[0:days-1])color([.24,.24,.25])translate([cx(i),i==2?-25:0,scoop_z])scoop(i+1);
 color([.65,.82,.88,.3])opened_lid(a);
 for(g=groups())color([.5,.5,.5])axle(g);
}}
module hinge_coupon_body(d=bore){{
 translate([0,-axis_y+10,-axis_z+5])intersection(){{body(d);translate([groups()[0]-coupon_w/2,D-9,20])cube([coupon_w,18,16]);}}
}}
module hinge_coupon_lid(d=bore){{
 // Keep the surrounding lid frame, not only the narrow moving barrel.
 // This preserves the production root and its bed-supported panel.
 translate([0,-axis_y+10,-axis_z+5])intersection(){{lid(d);translate([groups()[0]-coupon_w/2,D-9,20])cube([coupon_w,18,16]);}}
}}
if(part=="body")body();
if(part=="scoop")scoop(day_label);
if(part=="scoop_unlabelled")raw_scoop();
if(part=="lid")lid();
if(part=="assembly")assembly();
if(part=="lid_pose")opened_lid();
if(part=="axles")for(g=groups())axle(g);
if(part=="trial_body")if(days<3)body();else intersection(){{body();translate([cx(min(2,days-2))-pitch*1.5-(pitch-sw-2*clear)/2,-1,-1])cube([3*pitch+pitch-sw-2*clear,108,35]);}}
if(part=="trial_seated")translate([cx(min(2,days-1)),0,scoop_z])scoop(min(3,days));
if(part=="hinge_body")hinge_coupon_body();
if(part=="hinge_lid")hinge_coupon_lid();
if(part=="hinge_bores")for(i=[0:3])translate([i*(coupon_w+3),0,0])translate([-groups()[0]+coupon_w/2,0,0])hinge_coupon_body({C(h["coupon_bores"])}[i]);
if(part=="hinge_lid_bores")for(i=[0:3])translate([i*(coupon_w+3),0,0])translate([-groups()[0]+coupon_w/2,0,0])hinge_coupon_lid({C(h["coupon_bores"])}[i]);
'''
def command():
    exe=shutil.which("openscad")
    return (["arch","-x86_64",exe] if platform.system()=="Darwin" and platform.machine()=="arm64" else [exe])
def validate_config(c):
    assert isinstance(c["days"],int) and 1<=c["days"]<=7,"days per module must be integer 1..7; use repeated modules for 14/30 days"
    s=c["scoop"]
    assert .6<=s["mouth_ratio"]<=1 and 0<s["nose_fraction"]<=.35
    assert s["floor_t"]>=2.4 and s["width"]>2*s["wall_t"]+10
    assert c["day_pitch"]-s["width"]-2*s["running_clearance"]>=2.4
    assert c["deck_z"]>s["z"]+s["floor_t"]+s["depth"]+s["wall_t"]/2
    assert body_width(c)<=250 and c["depth"]+10<=210
    e=c["enclosure"]; l=c["lid"]
    assert e["skirt_t"]>=2.4 and e["body_side_t"]-e["skirt_t"]-2*l["seat_clearance"]>=2.4-1e-8
    assert e["body_side_t"] < centers(c)[0]-s["width"]/2-s["running_clearance"]
    assert 0<e["front_bottom_z"]<c["base_t"] and e["roof_clearance"]>=.3
    h=c["hinge"]
    assert h["outer_r"]-h["bore_d"]/math.sqrt(2)>=2.4
    assert math.sqrt(h["outer_r"]**2+2*h["outer_r"]*h["root_r"])<7
    assert hinge_span(c)+2*c["lid"]["seat_clearance"]<body_width(c)
def generate(c):
    validate_config(c)
    (ROOT/"raw").mkdir(exist_ok=True)
    for name,mesh in [("scoop",scoop_mesh(c)),("guides",guide_mesh(c))]:
        assert mesh.is_watertight and mesh.is_winding_consistent,(name,mesh.euler_number)
        mesh.export(ROOT/"raw"/(name+".stl"))
    (ROOT/"organizer.scad").write_text(scad_source(c))
def export(part,name=None,extra=None):
    p=ROOT/"exports"/((name or part)+".stl");p.parent.mkdir(exist_ok=True)
    logs=[]
    for backend in ["Manifold","CGAL"]:
        cmd=command()+["--backend",backend,"--export-format","binstl","-D",f'part="{part}"']
        for x in extra or []:cmd+=["-D",x]
        cmd+=["-o",str(p),str(ROOT/"organizer.scad")]
        run=subprocess.run(cmd,capture_output=True,text=True)
        logs.append(backend+"\n"+run.stdout+run.stderr)
        if not run.returncode and p.exists():
            m=trimesh.load_mesh(p,process=True)
            if m.is_watertight and m.is_winding_consistent and m.volume>0:
                (ROOT/"exports"/((name or part)+".log")).write_text("\n".join(logs))
                return p
        logs.append("Exported triangles did not pass closed/oriented-solid validation; retrying another kernel without mesh repair.")
    (ROOT/"exports"/((name or part)+".log")).write_text("\n".join(logs))
    raise RuntimeError("No valid export "+str(p))
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--generate-only",action="store_true");args=ap.parse_args()
    c=load();generate(c)
    if not args.generate_only:
        parts=["body","scoop","scoop_unlabelled","lid","axles","trial_body","trial_seated","hinge_body","hinge_lid","hinge_bores","hinge_lid_bores"]
        with ThreadPoolExecutor(max_workers=2) as pool:
            for p in pool.map(export,parts):print(p.name,flush=True)
        for i in range(1,c["days"]+1):export("scoop",f"day_{i:02}",[f"day_label={i}"])
if __name__=="__main__":main()
