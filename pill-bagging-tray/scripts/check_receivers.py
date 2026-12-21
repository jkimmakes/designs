#!/usr/bin/env python3
"""Measure receiver webs on the actual tray STL and reject leftover thin strips."""
import hashlib,json,re
from build import ROOT
from check_surfaces import components,hits


def main():
    source=ROOT/'scad/pill_bagging_tray.scad';text=source.read_text()
    val=lambda n:float(re.search(r'(?m)^'+n+r'\s*=\s*(-?[0-9.]+)\s*;',text).group(1))
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=json.loads((ROOT/'validation/meshes.json').read_text())
    assert manifest['source_sha256']['scad/pill_bagging_tray.scad']==sha(source)
    path=ROOT/'stl/01_sorting_tray_7_days_PLA.stl';assert sha(path)==manifest['meshes'][str(path.relative_to(ROOT))]['sha256']
    groups=components(path);assert len(groups)==1;mesh=groups[0]
    results=[];floor_webs=[];socket_webs=[];side_walls=[]
    def local_ray(i,d):
        return sorted(val('deck_depth')-y-val('row_y') for y in hits(mesh,1,[4+val('bag_pitch')*(i+0.5),d]))
    for i in range(int(val('days'))):
        entries=[]
        for d in (0.1,0.5,1,2.9):
            ray=[u for u in local_ray(i,d) if u<-10]
            assert len(ray)==2,(i,d,ray)
            web=ray[1]-ray[0];assert web>=val('receiver_min_wall')-0.01
            floor_webs.append(web);entries.append({'depth_mm':d,'web_between_inlet_and_clip_recess_mm':round(web,5)})
        sections=[]
        for d in (3.1,4,5,6,7,8,9,10,11.3):
            ray=[u for u in local_ray(i,d) if u<-10]
            assert len(ray)==4,(i,d,ray)
            outer=ray[1]-ray[0];inner=ray[3]-ray[2]
            assert min(outer,inner)>=val('receiver_min_wall')-0.01,(i,d,ray)
            assert abs(ray[2]-ray[1]-(val('clip_key_t')+2*val('clip_clearance')))<0.01
            socket_webs.append(outer);sections.append({'depth_mm':d,'outer_wall_mm':round(outer,5),'inner_wall_mm':round(inner,5)})
        # The old front strip produced extra intersections beyond the paddle
        # recess. Exactly two/four hits above prove no strip survives there.
        # Below the blind hole its whole footprint is solid, joining the rim.
        fx=4+val('bag_pitch')*(i+0.5)
        for d in (11.6,12,12.5):
            ray=local_ray(i,d);assert sum(u<-val('clip_key_u') for u in ray)%2==1
        py=val('deck_depth')-val('row_y')+val('clip_key_u')
        ray=hits(mesh,0,[py,5]);lo=max(x for x in ray if x<fx);hi=min(x for x in ray if x>fx)
        assert abs(hi-lo-val('clip_socket_w'))<0.01
        alo=max(x for x in ray if x<lo-0.01);ahi=min(x for x in ray if x>hi+0.01)
        sides=[lo-alo,ahi-hi];assert min(sides)>=2.4
        side_walls.extend(sides)
        results.append({'day':i+1,'top_web_samples':entries,'enclosed_socket_sections':sections,
            'side_wall_widths_at_5mm_depth_mm':[round(x,5) for x in sides],
            'no_separate_front_strip':True,'blind_socket_has_solid_base':True})
    assert 'pour_flange_plan' not in text
    report={'source_sha256':sha(source),'tray_mesh_sha256':sha(path),
        'method':'Axis-parallel triangle intersections through each of the seven exported receivers. Recesses must leave continuous thick inner/outer webs, four-sided socket sections, a solid base and no separate front strip.',
        'minimum_sampled_inlet_web_mm':round(min(floor_webs),5),
        'minimum_sampled_outer_socket_wall_mm':round(min(socket_webs),5),
        'minimum_sampled_socket_side_wall_mm':round(min(side_walls),5),
        'obsolete_spout_reliefs_removed':True,'receivers':results,'pass':True,
        'physical_testing':'NOT PERFORMED','limitations':'These geometric checks do not measure printed strength or clip holding force.'}
    (ROOT/'validation/receivers.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Seven enclosed receivers: thick continuous webs, solid bases, no tapered front strips or obsolete spout reliefs: pass')


if __name__=='__main__':main()
