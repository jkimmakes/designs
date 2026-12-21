// Miter saw to shop vacuum, V2. All dimensions in mm.
// One raised band = saw. Two bands = vacuum. Slide the banded edge on first.
// Render with F6, then export. All parts are already oriented for printing.

/* [Print] */
part = "adapter"; // [pair:Both test sleeves, saw:Saw test only, vac:Vacuum test only, adapter:Full adapter]

/* [Tube sizing] */
// These defaults fit the original tools in the V2 PLA sleeve trial.
// +0.2 opens the entire socket by 0.2 mm on diameter, including the test.
saw_od = 41.3; // [25:0.1:75]
vac_od = 44.5; // [25:0.1:75]

/* [Hidden] */
$fn = 240;
wall = 2.6;
test_wall = 1.75;
vs = 30;
ss = 24;
function test_height(vac) = vac ? 28 : 21;
function knee(vac) = vac ? 8 : 12;

// Inward distance from the banded edge. Both entrances narrow 0.05 mm
// per mm on diameter. After the knee, keep the V1 grip slopes, displaced
// 6 mm deeper on the saw and 3 mm deeper on the vacuum.
function radius_at(d, z, vac) =
    d/2 + 0.8 - 0.025*min(z,knee(vac)) - (vac ? 0.04 : 0.05)*max(0,z-knee(vac));
v = radius_at(vac_od,vs,true);
s = radius_at(saw_od,ss,false);
throat = min(saw_od,vac_od)/2 - 1;
v_ramp = max(2,ceil(1.6*(v-throat)-1e-8));
s_ramp = max(2,ceil(1.6*(s-throat)-1e-8));
span = v_ramp + 2 + s_ramp;
height = vs + span + ss;
assert(min(saw_od,vac_od)>=25 && max(saw_od,vac_od)<=75,
       "Use tube diameters from 25 to 75 mm");

// Each station specifies depth and radial relief. Only the last 0.4 mm
// of a test bore is different, to relieve the free edge.
function outside(d,length,vac,test=false) =
    let(h = test ? test_height(vac) : length,
        w = test ? test_wall : wall,
        stations = concat(
            [[0,0.30],[0.4,0.65],[1.8,0.65],[2.6,0]],
            vac ? [[3.6,0],[4.4,0.65],[5.8,0.65],[6.6,0]] : [],
            [[knee(vac),0]],
            test ? [[h-0.4,0],[h,-0.3]] : [[h,0]]))
    [for(p=stations) [radius_at(d,p[0],vac)+w+p[1],p[0]]];
function inside(d,length,vac,test=false) =
    let(h = test ? test_height(vac) : length,
        stations = concat([[0,0.7],[0.8,0],[knee(vac),0]],
                          test ? [[h-0.4,0],[h,0.3]] : [[h,0]]))
    [for(p=stations) [radius_at(d,p[0],vac)+p[1],p[0]]];

function reversed(a) = [for(i=[len(a)-1:-1:0]) a[i]];
function flip(a,h) = [for(p=a) [p[0],h-p[1]]];
function blend(t) = t*t*(3-2*t);

module adapter() {
    shoulder = [for(i=[1:11])
        [v+wall+(s-v)*blend(i/12), vs+span*i/12]];
    section = concat(
        outside(vac_od,vs,true), shoulder,
        reversed(flip(outside(saw_od,ss,false),height)),
        flip(inside(saw_od,ss,false),height),
        [[throat,vs+v_ramp+2],[throat,vs+v_ramp]],
        reversed(inside(vac_od,vs,true)));
    rotate_extrude(convexity=10) polygon(section);
}

// Preserve the orientation of the two sockets in the finished sleeve.
module test_sleeve(vac) {
    d = vac ? vac_od : saw_od;
    length = vac ? vs : ss;
    section = concat(outside(d,length,vac,true),reversed(inside(d,length,vac,true)));
    rotate_extrude(convexity=10)
        polygon(vac ? section : reversed(flip(section,test_height(vac))));
}

if (part=="adapter") adapter();
else if (part=="saw") test_sleeve(false);
else if (part=="vac") test_sleeve(true);
else if (part=="pair") {
    translate([-(saw_od/2+6),0,0]) test_sleeve(false);
    translate([vac_od/2+6,0,0]) test_sleeve(true);
}
else assert(false,"Use adapter, pair, saw or vac");
