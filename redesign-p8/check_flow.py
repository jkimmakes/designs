"""Clearance probe for the inward spillway; not a physical flow simulation."""
from geometry import *
from check_revision import motion_certificate,linear

def main():
    c=load();o=c['overflow'];cy=o['start_y']+o['opening_length']/2
    B=solid(mesh('body'));R=solid(mesh('overflow_drawer')).translate([-o['open_travel'],0,0])
    obstacles=B+R
    # Slightly oversized, horizontal capsule across the drawer. Rounded
    # facets use an inflated radius rather than claiming perfect spheres.
    r=5.06
    probe=mf.Manifold.cylinder(15,r,r,64).rotate([90,0,0]).translate([0,7.5,0])
    probe=probe+mf.Manifold.sphere(r,32).translate([0,-7.5,0])+mf.Manifold.sphere(r,32).translate([0,7.5,0])
    xx=o['exit_tip_x']+o['exit_tip_r'];zz=o['cap_cut_floor_z']-o['exit_tip_r'];radius=o['exit_tip_r']+r+.15
    position=lambda a:[xx-radius*math.sin(math.radians(a)),cy,zz+radius*math.cos(math.radians(a))]
    turn=motion_certificate(probe,obstacles,lambda p,a:p.translate(position(a)),lambda d:2*radius*math.sin(math.radians(d/4)),0,90)
    at_edge=probe.translate(position(90));drop=linear(at_edge,obstacles,[0,0,-1],0,zz-14.5)
    final=at_edge.translate([0,0,14.5-zz]);assert final.bounding_box()[5]<20
    report={'prototype':c['prototype'],'status':'pass','probe_mm':[25.12,10.12],'capsule_axis':'Y, across the overflow drawer','drawer_extension_mm':o['open_travel'],'rounded_exit_tip_x_mm':o['exit_tip_x'],'turn':turn,'vertical_entry_into_bowl':drop,'source_sha256':{n:sha(ROOT/n)for n in ['check_flow.py','check_revision.py','config.json','exports/body.stl','exports/overflow_drawer.stl']},'physical_flow_tests':'NOT RUN','limitations':'One prescribed orientation and path, ending above the bowl floor. Does not establish arbitrary pill orientation, bounce, friction, actual landing or real transfer reliability.'}
    (ROOT/'validation/flow.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Inward spillway capsule clearance: pass. Physical transfer not tested.',flush=True)
if __name__=='__main__':main()
