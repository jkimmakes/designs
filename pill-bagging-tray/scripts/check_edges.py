#!/usr/bin/env python3
"""Measure the clip and spout edge breaks on exported production geometry."""
import hashlib,json,re
from build import ROOT
from check_surfaces import components,bounds,hits


def main():
    source=ROOT/'scad/pill_bagging_tray.scad';text=source.read_text()
    def value(n):return float(re.search(r'(?m)^'+n+r'\s*=\s*(-?[0-9.]+)\s*;',text).group(1))
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    m=json.loads((ROOT/'validation/meshes.json').read_text());assert sha(source)==m['source_sha256']['scad/pill_bagging_tray.scad']
    clipfile=ROOT/'optional-fit-test/single_petg_clip.stl'
    assert sha(clipfile)==m['meshes'][str(clipfile.relative_to(ROOT))]['sha256']
    clip_groups=components(clipfile);assert len(clip_groups)==1;clip=clip_groups[0]
    sections=[hits(clip,0,[9,z]) for z in (0.05,6,11.95)]
    assert all(len(v)==2 for v in sections),sections
    widths=[v[1]-v[0] for v in sections]
    face_reductions=[widths[1]-widths[i] for i in (0,2)]
    assert all(0.6<v<1.2 for v in face_reductions),face_reductions
    tip=hits(clip,0,[1.08,6]);body=hits(clip,0,[2.3,6]);assert len(tip)==2 and len(body)==2
    tip_width=tip[-1]-tip[0];body_width=body[-1]-body[0]
    assert body_width-tip_width>0.6,(tip_width,body_width)
    packed=ROOT/'stl/03_dividers_spout_and_7_clips_PETG.stl'
    assert sha(packed)==m['meshes'][str(packed.relative_to(ROOT))]['sha256']
    groups=components(packed);assert len(groups)==9
    candidates=[g for g in groups if bounds(g)[0][0]>175 and bounds(g)[1][2]>15];assert len(candidates)==1
    fw=value('days')*value('bag_pitch')+8+2*value('frame_margin')
    spout=[[(value('return_spout_length')-p[2],p[1]-(value('spout_layout_y')+value('spout_print_v')),p[0]-value('spout_layout_x')-value('spout_print_base')) for p in t] for t in candidates[0]]
    length=value('return_spout_length');end=length-0.005;inside=length-0.8
    floor_sections=[hits(spout,2,[u,0]) for u in (inside,end)]
    assert all(len(v)==2 for v in floor_sections),floor_sections
    bottom_lift=floor_sections[1][0]-floor_sections[0][0]
    floor_drop=floor_sections[0][1]-floor_sections[1][1]
    assert 0.45<bottom_lift<0.75 and 0.45<floor_drop<0.75,(bottom_lift,floor_drop)
    side=[hits(spout,1,[u,-3.7]) for u in (inside,end)]
    assert all(len(v)==2 for v in side),side
    side_reductions=[side[1][0]-side[0][0],side[0][1]-side[1][1]]
    assert all(0.45<v<0.75 for v in side_reductions),side_reductions
    wall=hits(spout,1,[end,0]);assert len(wall)==4,wall
    wall_widths=[wall[1]-wall[0],wall[3]-wall[2]]
    assert min(wall_widths)>=2.0,wall_widths
    report={'source_sha256':sha(source),'method':'Triangle line intersections on the exported clip and packed spout, independent of the CAD bevel operations.',
        'clip_mesh_sha256':sha(clipfile),'packed_mesh_sha256':sha(packed),
        'clip_broad_face_width_reductions_mm':[round(v,5) for v in face_reductions],
        'clip_tip_width_at_0_08mm_above_end_mm':round(tip_width,5),
        'clip_width_at_1_3mm_above_end_mm':round(body_width,5),
        'spout_outlet_bottom_bevel_mm':round(bottom_lift,5),
        'spout_outlet_floor_bevel_mm':round(floor_drop,5),
        'spout_outlet_side_bevels_mm':[round(v,5) for v in side_reductions],
        'spout_outlet_wall_widths_at_mid_height_mm':[round(v,5) for v in wall_widths],
        'pass':True,'physical_testing':'NOT PERFORMED'}
    (ROOT/'validation/edges.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Clip broad-face bevels and rounded tip: pass')
    print('Spout outlet floor, underside and side bevels; remaining lip walls: pass')


if __name__=='__main__':main()
