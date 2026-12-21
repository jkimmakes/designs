#!/usr/bin/env python3
"""Measure spout/rim alignment on the actual packed STL, on both sides."""
import hashlib
import json
import math
import re
import struct
from pathlib import Path
from build import ROOT


def components(path):
    b=path.read_bytes(); tris=[]; parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x: parent[x]=find(parent[x])
        return parent[x]
    for i in range(struct.unpack_from('<I',b,80)[0]):
        f=struct.unpack_from('<12fH',b,84+50*i)
        t=[tuple(f[j:j+3]) for j in (3,6,9)]; tris.append(t)
        keys=[tuple(round(x,4) for x in v) for v in t]
        for k in keys[1:]: parent[find(k)]=find(keys[0])
    groups={}
    for t in tris: groups.setdefault(find(tuple(round(x,4) for x in t[0])),[]).append(t)
    return list(groups.values())


def bounds(tris):
    return ([min(p[j] for t in tris for p in t) for j in range(3)],
            [max(p[j] for t in tris for p in t) for j in range(3)])


def hits(tris,axis,q):
    # Intersect an axis-parallel line with triangle projections. Deduplicate
    # shared edges; use the STL vertices rather than the CAD profile function.
    others=[j for j in range(3) if j!=axis]; vals=[]
    for a,b,c in tris:
        x,y=others
        den=(b[y]-c[y])*(a[x]-c[x])+(c[x]-b[x])*(a[y]-c[y])
        if abs(den)<1e-12: continue
        s=((b[y]-c[y])*(q[0]-c[x])+(c[x]-b[x])*(q[1]-c[y]))/den
        t=((c[y]-a[y])*(q[0]-c[x])+(a[x]-c[x])*(q[1]-c[y]))/den
        if min(s,t,1-s-t)>=-1e-7:
            vals.append(s*a[axis]+t*b[axis]+(1-s-t)*c[axis])
    unique=[]
    for v in sorted(vals):
        if not unique or abs(v-unique[-1])>0.0002: unique.append(v)
    return unique


def main():
    source=ROOT/'scad/pill_bagging_tray.scad'; text=source.read_text()
    def value(n): return float(re.search(r'(?m)^'+n+r'\s*=\s*(-?[0-9.]+)\s*;',text).group(1))
    manifest=json.loads((ROOT/'validation/meshes.json').read_text())
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    assert manifest['source_sha256']['scad/pill_bagging_tray.scad']==sha
    path=ROOT/'stl/02_retaining_stand_PLA.stl'
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert manifest['meshes'][str(path.relative_to(ROOT))]['sha256']==digest
    groups=components(path); assert len(groups)==1
    stand=groups[0]
    fw=value('days')*value('bag_pitch')+8+2*value('frame_margin')
    fd=value('deck_depth')+2*value('frame_margin')
    floor=value('bag_height')+value('bag_bottom_clearance')+value('funnel_drop')+value('spout_length')-value('bag_insertion')
    top=floor+value('rim_h'); sx=value('spout_layout_x')+value('spout_print_base'); sy=value('spout_layout_y')+value('spout_print_v'); base=value('return_spout_base')
    stand=[[(p[0],fd-p[1],top-p[2]) for p in t] for t in stand]
    insert_path=ROOT/'stl/03_dividers_spout_and_7_clips_PETG.stl'
    insert_digest=hashlib.sha256(insert_path.read_bytes()).hexdigest()
    assert manifest['meshes'][str(insert_path.relative_to(ROOT))]['sha256']==insert_digest
    inserts=components(insert_path); assert len(inserts)==9
    candidates=[g for g in inserts if bounds(g)[0][0]>175 and bounds(g)[1][2]>15]
    assert len(candidates)==1
    spout=[[(value('return_spout_length')-p[2],p[1]-sy,p[0]-sx) for p in t] for t in candidates[0]]
    liner=max(inserts,key=lambda g:bounds(g)[1][0]-bounds(g)[0][0])
    inset=value('liner_outer_inset')
    liner_end=value('frame_margin')+value('row_y')+value('mouth_w')/2+value('divider_t')/2
    liner=[[(p[0]+inset,liner_end-p[1],floor+value('divider_h')-p[2]) for p in t] for t in liner]
    assembled_rim=stand+liner
    u=0.001; rootx=value('frame_margin')+10; rooty=value('frame_margin')+value('deck_depth')-10
    report={'source_sha256':sha,'packed_mesh_sha256':digest,'insert_mesh_sha256':insert_digest,'method':'Axis-parallel triangle intersections on actual exported triangles. The full-height spout root is compared against the thickened fixed rim; the inset cheek latches sit below the floor without interrupting these contours.',
            'tolerance_mm':0.035,'wall_samples':[],'physical_testing':'NOT PERFORMED'}
    local_stand=[]
    for face in stand:
        local_stand.append([((-(x-rootx)+(y-rooty))/math.sqrt(2),
            (-(x-rootx)-(y-rooty))/math.sqrt(2),z-floor) for x,y,z in face])
    def wall_hits(mesh,u,z):
        vals=[v for v in hits(mesh,1,[u,z]) if abs(v)<27]
        neg=[v for v in vals if v<0];pos=[v for v in vals if v>0]
        assert len(neg)>=2 and len(pos)>=2,(u,z,vals)
        return [min(neg),max(neg),min(pos),max(pos)]
    errors=[]
    for z in (0.1,0.3,0.81,1.5,1.99,2.01,3,7,7.9,8.1,8.5,9.1,10.5,10.9):
        v=wall_hits(spout+local_stand,u,z)
        left_all=[x for x in hits(assembled_rim,0,[130,floor+z]) if x<fw/2]
        back_all=[y for y in hits(assembled_rim,1,[40,floor+z]) if y>fd/2]
        left=[min(left_all),max(left_all)]
        back=[min(back_all),max(back_all)]
        measured={'left_outer':rootx-(u+v[3])/math.sqrt(2),
                  'left_inner':rootx-(u+v[2])/math.sqrt(2),
                  'back_inner':rooty+(u-v[1])/math.sqrt(2),
                  'back_outer':rooty+(u-v[0])/math.sqrt(2)}
        reference=dict(zip(measured,[*left,*back])); delta={k:measured[k]-reference[k] for k in measured}
        errors.extend(abs(v) for v in delta.values())
        report['wall_samples'].append({'height_above_floor_mm':z,'normal_offset_mm':{k:round(v,6) for k,v in delta.items()}})
    crest=[]
    for v,point in [(17,[2.2,130]),(-17,[40,fd-2.2])]:
        spout_z=hits(spout+local_stand,2,[u,v])[-1]; rim_z=hits(assembled_rim,2,point)[-1]-floor
        crest.append(round(spout_z-rim_z,6));errors.append(abs(spout_z-rim_z))
    # Compare the actual side-liner face with the fixed rim on both sides
    # of its end seam. The designed 0.25 mm assembly seam is excluded.
    border_samples=[]
    for y in (50,liner_end-0.01,liner_end+value('insert_clearance')+0.01,100):
        for z in (1.5,2.01,3,7,7.9):
            v=hits(assembled_rim,0,[y,floor+z])
            left=[x for x in v if x<10]; right=[x for x in v if x>fw-10]
            height=value('divider_h') if y<liner_end else value('rim_h')
            expected=value('frame_margin')-value('seat_clearance')/2-value('seat_relief')/2-max(0,z-height+value('rim_chamfer'))
            delta=[max(left)-expected,min(right)-(fw-expected)]
            errors.extend(abs(x) for x in delta)
            border_samples.append({'native_y_mm':round(y,3),'height_above_floor_mm':z,'left_right_inner_offset_mm':[round(x,6) for x in delta]})
    border_ends=[max(p[1] for t in liner for p in t if p[0]<10),max(p[1] for t in liner for p in t if p[0]>fw-10)]
    blade_end=max(p[1] for t in liner for p in t if 35<p[0]<fw-35)
    actual_end=max(border_ends)
    errors.extend(abs(y-blade_end) for y in border_ends)
    errors.append(abs(actual_end-liner_end))
    report['short_border']={'nominal_border_and_divider_end_y_mm':round(liner_end,3),'exported_left_right_border_end_y_mm':[round(y,6) for y in border_ends],'exported_divider_end_y_mm':round(blade_end,6),'side_faces':border_samples}
    # The fixed front/side lip must rise above the actual seated insert.
    insert_top=bounds(liner)[1][2]
    lip_top=hits(stand,2,[0,50])[-1]
    rise=lip_top-insert_top
    assert abs(rise-(value('rim_h')-value('divider_h')))<0.01
    # Measure the outside shoulder's normal slope directly on the print mesh.
    ramp=[]
    for z in (value('divider_h')+0.05,value('divider_h')+value('rim_flare')-value('rim_base_thickening')-0.05):
        v=hits(stand,0,[50,floor+z]);ramp.append((z,min(v)))
    slope=abs((ramp[1][1]-ramp[0][1])/(ramp[1][0]-ramp[0][0]))
    assert abs(slope-1)<0.01
    crest_section=hits(stand,0,[50,floor+value('rim_h')-0.001])
    left_crest=[x for x in crest_section if x<10]
    crest_width=max(left_crest)-min(left_crest)
    assert crest_width>=1.9
    report['raised_lip']={'height_above_insert_mm':round(rise,5),'outside_ramp_slope':round(slope,5),'front_side_crest_width_mm':round(crest_width,5),'insert_top_above_floor_mm':round(insert_top-floor,5)}
    lower=[]
    for z in (-13.4,-12.7,-12.2,-11.7,-11.4,-11.0,-9.0):
        values=hits(spout,1,[u,z]);assert len(values)==2,(z,values)
        actual=[rootx-(u+max(values))/math.sqrt(2),rooty+(u-min(values))/math.sqrt(2)]
        # Probe intact wall panels, clear of both recessed tab seats.
        fixed=[min(hits(stand,0,[100,floor+z])),max(hits(stand,1,[100,floor+z]))]
        delta=[a-b for a,b in zip(actual,fixed)]
        errors.extend(abs(d)for d in delta)
        lower.append({'height_above_floor_mm':z,'left_back_outer_offset_mm':[round(d,6)for d in delta]})
    report['lower_spout_shoulder_samples']=lower
    report['crest_height_offsets_mm']=crest
    report['maximum_wall_or_crest_offset_mm']=round(max(errors),6)
    report['pass']=max(errors)<=report['tolerance_mm']
    (ROOT/'validation/surfaces.json').write_text(json.dumps(report,indent=2)+'\n')
    assert report['pass'],report
    print('Spout/rim alignment, both sides, fourteen upper and seven lower heights: maximum offset %.6f mm'%max(errors))


if __name__=='__main__': main()
