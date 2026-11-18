#!/usr/bin/env python3
"""Sample closed exterior bands, reporting intentional running seams explicitly."""
from geometry import *
from axis_rays import AxisRays

def grid(a,b):return [(float(x),float(y))for x in a for y in b]

def missing(parts,axis,band,points):
    rays=[AxisRays(m,axis,(-500,500))for m in parts]
    def occupied(p):
        for r in rays:
            z=r.levels(*p)
            if np.any((z>=band[0])&(z<=band[1])):return True
            # An entire exterior band can lie inside a barrel support, with
            # neither boundary crossing inside that band. Count occupancy,
            # rather than requiring a surface crossing there.
            if len(z)%2:z=r.levels(p[0]+.0001,p[1]+.0002)
            assert len(z)%2==0,('ambiguous tangent ray',axis,p,z)
            if any(min(b,band[1])-max(a,band[0])>1e-5 for a,b in z.reshape((-1,2))):return True
        return False
    return [p for p in points if not occupied(p)]

def main():
    c=load();e=c['enclosure'];l=c['lid'];o=c['overflow'];W=body_width(c);D=c['depth'];roof=l['z']+l['rim_t']-l['panel_t']
    names=['body','lid','overflow_drawer'];parts=[mesh(n)for n in names]
    xs=np.linspace(6,W-6,79);zs=np.linspace(3.5,roof-.1,37)
    faces={
      'front':(1,(-10,-.01),grid(xs,np.linspace(1.1,roof-.1,40))),
      'left':(0,(-.1,13.3),grid(np.linspace(3.5,183,61),zs)),
      'right':(0,(W-13.3,W+.1),grid(np.linspace(3.5,183,61),zs)),
      'rear':(1,(180,D+.1),grid(xs,zs)),
      'roof':(2,(roof-.1,roof+l['panel_t']+.1),grid(np.linspace(6,W-6,60),np.linspace(2,181,48))),
      'base':(2,(-.1,c['base_t']+.1),grid(np.linspace(6,W-6,60),np.linspace(.3,181,48)))}
    results={}
    rebate=e['skirt_t']+2*l['seat_clearance'];lap_z=c['wall_top']-e['side_overlap']+l['seat_clearance']
    for name,(axis,band,points)in faces.items():
        misses=missing(parts,axis,band,points)
        # Only the narrow front-corner lap running seam is permitted. It is
        # 0.6 mm high, at the front rebate, and separately bounded here.
        allowed=[p for p in misses if name in ['left','right'] and p[0]<rebate+.001 and c['wall_top']-e['side_overlap']-.001<=p[1]<=lap_z+.001]
        cy=o['start_y']+o['opening_length']/2;half=o['drawer_width']/2+o['rail_projection']+o['rail_clearance'];b=o['pocket_bridge_width']/2
        # These small runner-entry ports serve the separate under-deck bay.
        # A solid fixed floor separates them from the pill sorting/storage
        # chamber above. Record their samples rather than claiming a seal.
        ports=[p for p in misses if name==o['side'] and o['opening_length']/2<=abs(p[0]-cy)<=half+.001 and o['pocket_floor_z']<=p[1]<=o['entry_top_z']+o['drawer_width']/2+o['pocket_side_clearance']-b-max(0,abs(p[0]-cy)-b)+.001]
        allowed+=ports
        unexpected=[p for p in misses if p not in allowed]
        assert not unexpected,(name,'uncovered exterior',unexpected[:10])
        results[name]={'samples':len(points),'covered':len(points)-len(misses),'intentional_lap_or_underdeck_runner_port_samples':allowed,'underdeck_runner_ports':ports,'unexpected_uncovered':0,'exterior_band_mm':band}
    # Directly measure the deliberately larger rear clearance. The raised
    # backing and outer roof edge overlap in Y, so the straight rear rays are
    # covered even though this internal running gap remains 1.4 mm high.
    y=D-e['rear_backing_setback']-e['rear_backing_t']/2
    roofgap=float(heights(parts[1],W/2,y)[0]-heights(parts[0],W/2,y)[-1]);assert abs(roofgap-e['roof_clearance'])<.001
    wall=AxisRays(parts[2],0,(-.1,6.2));body=AxisRays(parts[0],0,(-.1,6.2));residuals=[];outer=[]
    for z in [30,34]:
        a=wall.levels(o['start_y']+o['opening_length']/2,z);b=body.levels(128,z)
        assert len(a)==len(b)==2
        residuals.extend(abs(a-b))
        outer.append(abs(a[0]-b[0]))
    # The spherical cove tessellation moves the neighbor's inner boundary
    # outward by about 0.013 mm. The exterior and rebate must still match.
    assert max(residuals)<.02 and max(outer)<.001
    # This test must reject a fully open front, rather than accepting the
    # opposite rear wall as a closure.
    axis,band,points=faces['front'];negative=missing([parts[0],parts[2]],axis,band,points)
    assert len(negative)>len(points)*.9
    report={'prototype':c['prototype'],'status':'pass','scope':'Sampled exterior occupancy with named exterior bands; no airtight or fine-fragment seal claim. Narrow lap running seams are explicitly reported.','face_coverage':results,'negative_without_lid_front_misses':len(negative),'rear_internal_roof_gap_mm':roofgap,'drawer_wall_to_neighbor_max_residual_mm':max(residuals),'drawer_wall_side_clearance_mm':o['fit_clearance'],'source_sha256':{n:sha(ROOT/n)for n in ['config.json','check_enclosure.py','axis_rays.py']+[f'exports/{n}.stl'for n in names]}}
    (ROOT/'validation/enclosure.json').write_text(json.dumps(report,indent=2)+'\n')
    print(f"Enclosure: {sum(v['samples']for v in results.values())} samples, named corner running seams reported; drawer wall matches adjacent wall.")
if __name__=='__main__':main()
