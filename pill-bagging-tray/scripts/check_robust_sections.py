#!/usr/bin/env python3
"""Measure vulnerable sections on actual exported meshes, not preview solids."""
import hashlib,json,math,re
from build import ROOT
from check_surfaces import components,bounds,hits


def main():
    source=ROOT/'scad/pill_bagging_tray.scad';text=source.read_text()
    def v(n):return float(re.search(r'(?m)^'+n+r'\s*=\s*(-?[0-9.]+)\s*;',text).group(1))
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifest=json.loads((ROOT/'validation/meshes.json').read_text())
    assert manifest['source_sha256']['scad/pill_bagging_tray.scad']==sha(source)
    hashes={}
    def load(name):
        p=ROOT/name;hashes[name]=sha(p);assert hashes[name]==manifest['meshes'][name]['sha256']
        return components(p)
    tray=load('stl/01_sorting_tray_7_days_PLA.stl')[0]
    floor=v('bag_height')+v('bag_bottom_clearance')+v('funnel_drop')+v('spout_length')-v('bag_insertion')
    fd=v('deck_depth')+2*v('frame_margin');fw=v('days')*v('bag_pitch')+8+2*v('frame_margin')
    end=v('frame_margin')+39.3+v('mouth_w')/2+v('divider_t')/2
    stand=[[(x,fd-y,floor+v('rim_h')-z)for x,y,z in t]for t in load('stl/02_retaining_stand_PLA.stl')[0]]
    div=[[(x+v('liner_outer_inset'),end-y,floor+v('divider_h')-z)for x,y,z in t]for t in load('individual-parts/divider_insert_PETG.stl')[0]]
    local=[[(v('return_spout_length')-z,y-v('spout_print_v'),x-v('spout_print_base'))for x,y,z in t]for t in load('individual-parts/wide_latch_spout_PETG.stl')[0]]
    rootx=v('frame_margin')+10;rooty=v('frame_margin')+v('deck_depth')-10
    spout=[[(rootx-(u+w)/math.sqrt(2),rooty+(u-w)/math.sqrt(2),floor+z)for u,w,z in t]for t in local]
    clip=load('optional-fit-test/single_petg_clip.stl')[0]
    measured={}
    def record(name,values,minimum,description):
        assert values and min(values)>=minimum-0.00002,(name,values,minimum)
        measured[name]={'sampled_values_mm':[round(x,5)for x in values],
          'minimum_sampled_mm':round(min(values),5),'required_minimum_mm':minimum,'measurement':description,'pass':True}
    floors=[]
    for i in range(1,int(v('days'))):
        q=hits(tray,2,[4+i*v('bag_pitch'),v('deck_depth')-35]);assert len(q)==2,q
        floors.append(q[1]-q[0])
    record('floor_below_divider_locator_grooves',floors,2.19,'Vertical rays through the six actual groove floors, away from funnel openings.')
    tips=hits(tray,0,[v('deck_depth')-39.3,v('funnel_drop')+v('spout_length')-0.01]);assert len(tips)==28,tips
    record('funnel_outlet_lips',[tips[i+1]-tips[i]for i in range(0,len(tips),2)],2.0,'Horizontal rays through both sides of all seven chamfered outlet lips, 0.01 mm above the ends.')
    h=hits(clip,1,[4.8,6]);record('clip_head_bridge',[h[-1]-h[-2]],2.99,'Vertical section through the recessed upper bridge at its broad middle.')
    keys=hits(clip,0,[35,6]);record('clip_key',[keys[1]-keys[0]],2.99,'Horizontal section through the short solid socket key at midwidth.')
    arms=[]
    for y in range(4,40):
        q=hits(clip,0,[y,6]);assert len(q)in(2,4),q
        arms.append(q[-1]-q[-2])
    record('clip_arm_horizontal_sections',arms,2.99,'Horizontal profile widths at 36 heights; excludes intentionally rounded free end and bevel faces. Curved portions widen to preserve the nominal 3 mm normal section.')
    shell=hits(stand,0,[50,floor+5]);record('fixed_rim_behind_divider_pocket',[shell[1]-shell[0],shell[-1]-shell[-2]],2.39,'Both stand side skins at the divider pocket.')
    low=hits(div,0,[50,floor+v('liner_bottom')+0.01]);main=hits(div,0,[50,floor+5])
    record('divider_border_low_band',[low[1]-low[0],low[-1]-low[-2]],1.8,'Both short side borders at the bottom of the ramp into their seats.')
    record('divider_border_main',[main[1]-main[0],main[-1]-main[-2]],2.51,'Both side borders above the lower seating ramp.')
    blade=hits(div,0,[40,floor+4])[2:-2];assert len(blade)==12,blade
    record('divider_blades',[blade[i+1]-blade[i]for i in range(0,12,2)],3.99,'All six divider walls at midheight.')
    feet=hits(div,0,[40,floor-.4]);assert len(feet)==12,feet
    record('short_divider_locator_feet',[feet[i+1]-feet[i]for i in range(0,12,2)],2.99,'All six short locator feet. Their projection below the tray surface is only 0.8 mm.')
    lip=hits(local,1,[v('return_spout_length')-.005,0]);assert len(lip)==4,lip
    record('pour_spout_outlet_lips',[lip[1]-lip[0],lip[3]-lip[2]],2.0,'Both chamfered pour-spout walls 0.005 mm from the outlet.')
    latch_y=fd-v('latch_center_y_offset');latch_z=floor-v('latch_center_drop')
    holes=[];flush=[];face_spans=[]
    for side in [0,1]:
        wall=stand if side==0 else [[(fd-y,fd-x,z)for x,y,z in t]for t in stand]
        cheek=spout if side==0 else [[(fd-y,fd-x,z)for x,y,z in t]for t in spout]
        widths=[]
        for drop in [-4.5,-3.5,-2.5]:
            q=hits(cheek,0,[latch_y+6,floor+drop]);q=[x for x in q if x<12];assert len(q)==2,q
            widths.append(q[1]-q[0])
            outside=hits(wall,0,[100,floor+drop])[0]
            flush.append({'side':side,'height_above_floor_mm':drop,'outside_offset_mm':round(q[0]-outside,6)})
            assert abs(q[0]-outside)<.002,(side,drop,q[0],outside)
        record('inset_spout_cheek_'+str(side),widths,3.99,'Actual full cheek thickness at three heights above the complete lower bevel; deliberate edge bevels excluded. No narrow flexible finger is present.')
        # Measure the visibly wider face on real triangles, including its
        # lower edge bevel, and check the added lower shoulder stays flush.
        face=hits(cheek,2,[.15,latch_y+6]);assert len(face)==2,face
        span=face[1]-face[0];assert span>=11.5,span
        face_spans.append({'side':side,'measured_face_span_mm':round(span,5),'nominal_envelope_mm':v('latch_cheek_top')-v('latch_cheek_bottom'),'pass':True})
        for drop in [-12.2,-11.8,-11.5,-11.0]:
            q=hits(cheek,0,[latch_y+6,floor+drop]);q=[x for x in q if x<12];assert len(q)==2,q
            outside=hits(wall,0,[100,floor+drop])[0]
            assert abs(q[0]-outside)<.002,(side,drop,q[0],outside)
            flush.append({'side':side,'height_above_floor_mm':drop,'outside_offset_mm':round(q[0]-outside,6)})
        samples=[]
        for x in [v('latch_cheek_inside')+v('latch_seat_clearance')+.1,4,5]:
            q=hits(wall,1,[x,latch_z]);left=[y for y in q if y<latch_y];right=[y for y in q if y>latch_y]
            assert left and right,(side,x,q)
            gap=min(right)-max(left);expected=v('latch_boss_width')+2*v('latch_hole_clearance')
            assert abs(gap-expected)<.002,(side,x,q)
            samples.append(round(gap,5))
        boss=hits(cheek,0,[latch_y+1,latch_z]);boss=[x for x in boss if x<12];assert len(boss)==2,boss
        projection=boss[-1]-v('latch_cheek_inside');assert abs(projection-v('latch_boss_projection'))<.002
        engagement=boss[-1]-(v('latch_cheek_inside')+v('latch_seat_clearance'));assert engagement>=.59
        # Through openings must retain solid backing material above and below.
        zray=hits(wall,2,[4,latch_y]);below=[z for z in zray if z<latch_z];above=[z for z in zray if z>latch_z]
        assert len(below)>=2 and len(above)>=2,zray
        ligaments=[below[-1]-below[-2],above[1]-above[0]];assert min(ligaments)>2,ligaments
        holes.append({'side':side,'sampled_opening_widths_mm':samples,'catch_projection_mm':round(projection,5),'catch_engagement_into_backing_mm':round(engagement,5),'solid_above_and_below_mm':[round(x,5)for x in ligaments],'enclosed_straight_through_opening':True})
    panel=hits(stand,0,[28,40]);foot=hits(stand,0,[28,2])
    record('stand_wall_panels',[panel[1]-panel[0],panel[-1]-panel[-2]],5.59,'Both side panels below the collar and outside the arches.')
    record('stand_feet',[foot[1]-foot[0],foot[-1]-foot[-2]],7.99,'Both broad lower wall roots.')
    report={'source_sha256':sha(source),'mesh_sha256':hashes,'pass':True,
      'method':'Axis-parallel or rotated line intersections on exported binary STL triangles. Measurements sample known load-bearing sections and exclude deliberate edge bevel tips, engraved labels and rounded free ends. This is a geometric audit, not a universal minimum-thickness search or FEA.',
      'measured_sections':measured,'enclosed_latch_holes':holes,'flush_outer_face_samples':flush,'wide_tab_face_samples':face_spans,
      'latch_nominal_dimensions_mm':{'tab_height_envelope':v('latch_cheek_top')-v('latch_cheek_bottom'),'tab_main_body_thickness':4.0,'supported_boss_width':8,'supported_boss_height':3,'boss_projection':1.0,'minimum_backing_above_opening':2.92},
      'removed_features':['External mounting pads and braces','Separate push pins','Printed threads and nuts','Narrow split snap fingers'],
      'physical_testing':'NOT PERFORMED','limitations':'Broad-cheek insertion force, elastic recovery, latch holding force, divider flex life and bag grip require physical trials. Small tip chamfers and relief seams are intentional finishing geometry, not freestanding structural tabs.'}
    (ROOT/'validation/robust-sections.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Exported section audit: '+str(len(measured))+' section groups, two enclosed latch holes and flush inset cheeks: pass')


if __name__=='__main__':main()
