#!/usr/bin/env python3
"""Parametric P8: integral overflow drawer and alternating full-width hinge."""
from surfaces import *

def hinge_intervals(c):
    h=c['hinge'];span=body_width(c)-2*h['edge_margin']
    n=min(h['max_segments'],int((span+h['gap'])/(h['target_segment_l']+h['gap'])))
    n=max(3,n if n%2 else n-1)
    length=(span-(n-1)*h['gap'])/n
    return [(h['edge_margin']+i*(length+h['gap']),length,'body' if i%2==0 else 'lid')for i in range(n)]
def axle_length(c):return body_width(c)-2*c['hinge']['edge_margin']+1.2
def coupon_width(c):return 3*hinge_intervals(c)[0][1]+2*c['hinge']['gap']+12
def drawer_config(c):
    d=json.loads(json.dumps(c));o=c['overflow'];d['scoop'].update(width=o['drawer_width'],length=o['drawer_length'],grip_length=0,floor_t=o['drawer_floor_t'],depth=o['drawer_depth'],wall_t=o['drawer_wall_t'],nose_rise=o['drawer_nose_rise'],nose_fraction=o['drawer_nose_length']/o['drawer_length'],mouth_ratio=o['drawer_mouth_ratio'])
    return d

def tip_height(x,c):
    o=c['overflow'];L=o['drawer_length']
    up=float(smooth((x-o['tip_start_x'])/(o['tip_crest_start_x']-o['tip_start_x'])))
    down=1-float(smooth((x-o['tip_crest_end_x'])/(L-o['tip_crest_end_x'])))
    return o['tip_rise']*up*down

def drawer_mesh(c):
    # Use the same quartic transverse bowl and tangent rounded rim as the
    # daily scoops. The tall wall joins a true quarter-circle rear cove.
    d=drawer_config(c);s=d['scoop'];o=c['overflow'];rows=[]
    rim_d=json.loads(json.dumps(d));rim_d['scoop']['nose_fraction']=o['drawer_rim_nose_length']/o['drawer_length']
    positions=np.unique(np.r_[np.linspace(0,s['length'],193),np.linspace(o['tip_start_x'],o['tip_crest_start_x'],49),np.linspace(o['tip_crest_end_x'],s['length'],49),o['wall_thickness']+o['rear_cove_r']*(1-np.cos(np.linspace(0,math.pi/2,65)))])
    for y in positions:
        ho=width_at(y,d);hi=ho-s['wall_t'];r=o['rear_cove_r'];u=y-o['wall_thickness']
        if u<=0:f=s['floor_t']+r
        elif u<r:f=s['floor_t']+r-math.sqrt(max(0,r*r-(u-r)**2))
        else:f=s['floor_t']+s['nose_rise']*float(smooth((y-(s['length']-22))/22))-edge_drop(s['length']-y,0,.8)
        f+=tip_height(y,c)
        ramp=s['floor_t']+o['rear_rim_depth']+(s['depth']-o['rear_rim_depth'])*float(smooth((y-o['wall_thickness'])/(o['rear_rim_full_x']-o['wall_thickness'])))
        rim=max(min(rim_at(y,rim_d),ramp),f);dep=max(0,rim-f);phi=math.atan2(4*dep,hi);rr=s['wall_t']/(1+math.sin(phi));x0=hi+rr*math.sin(phi);z0=rim-rr*math.cos(phi)
        arc=[[x0+rr*math.cos(a),y,z0+rr*math.sin(a)]for a in np.linspace(phi+math.pi/2,0,17)]
        pts=[[-p[0],p[1],p[2]]for p in arc[::-1]]+[[hi*u,y,f+dep*u**4]for u in np.linspace(-1,1,81)[1:]]+arc[1:]
        pts.extend([[ho,y,.8],[ho-.8,y,0],[-ho+.8,y,0],[-ho,y,.8]]);rows.append(pts)
    m=closed_loft(rows);m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi/2,[0,0,1]));m.apply_translation([0,o['start_y']+o['opening_length']/2,o['drawer_z']]);return m

def validate_config(c):
    s=c['scoop'];h=c['hinge'];e=c['enclosure'];l=c['lid'];o=c['overflow']
    assert isinstance(c['days'],int)and 1<=c['days']<=7
    assert body_width(c)<=246 and c['depth']+h['axis_y_offset']+h['outer_r']+6.5<=208
    assert s['floor_t']>=2.4 and s['wall_t']>=2.4
    assert c['day_pitch']-s['width']-2*s['running_clearance']>=2.4
    assert c['deck_z']>s['z']+s['floor_t']+s['depth']+s['wall_t']/2
    assert e['body_side_t']-e['skirt_t']-2*l['seat_clearance']>=2.4
    assert h['outer_r']-h['bore_d']/math.sqrt(2)>=3.5
    assert math.sqrt(h['outer_r']**2+2*h['outer_r']*h['root_r'])<h['web_depth']
    assert min(q[1]for q in hinge_intervals(c))>=h['min_segment_l']
    assert o['side']in ('left','right')
    assert c['deck_z']-c['working_basin']['recess']-o['pocket_roof_z']>=2.4-1e-6
    assert o['exit_floor_t']>=2.4
    assert o['drawer_floor_t']>=2.4 and o['drawer_wall_t']>=2.4
    assert o['drawer_length']-o['open_travel']>=15
    assert body_width(c)>=o['pocket_end_x']+2.4,'Drawer bay is too long for this count/width.'
    assert o['rail_top_z']>=3 and o['drawer_z']-o['rail_top_z']>=.35
    assert o['rail_inner_y']>=12
    assert o['rail_end_x']==o['release_pivot_x']
    assert o['rail_root_overlap']>=1
    assert o['tip_rise']>=.8 and o['tip_rise']<=1.5
    assert o['catch_step_x']<o['tip_start_x']<o['tip_crest_start_x']<o['tip_crest_end_x']<o['drawer_length']
    assert o['catch_step_x']-o['catch_front_x']>=4
    assert o['catch_width']>=16
    assert o['drawer_length']-o['release_travel']<o['catch_front_x']-.5
    assert o['drawer_depth']==s['depth']
    assert o['exit_tip_x']>o['wall_thickness']+.5
    assert o['wall_inner_x']>o['exit_tip_x']+.5
    assert o['wall_inner_top_z']<c['wall_top']
    assert o['rear_rim_full_x']<o['drawer_length']-o['drawer_rim_nose_length']

def generate(c):
    validate_config(c);(ROOT/'raw').mkdir(exist_ok=True)
    drawer=drawer_mesh(c)
    for name,m in [('scoop',scoop_mesh(c)),('guides',guide_mesh(c)),('overflow_drawer_bowl',drawer)]:
        assert m.is_watertight and m.is_winding_consistent and m.volume>0
        m.export(ROOT/'raw'/(name+'.stl'))
    s=c['scoop'];h=c['hinge'];l=c['lid'];e=c['enclosure'];o=c['overflow'];b=c['working_basin'];g=c['side_grips'];kn=hinge_intervals(c)
    vals={'days':c['days'],'W':body_width(c),'D':c['depth'],'margin':c['side_margin'],'pitch':c['day_pitch'],'deck':c['deck_z'],'walltop':c['wall_top'],'base':c['base_t'],'webtop':c['bay_web_top'],'sw':s['width'],'L':s['length'],'sfloor':s['floor_t'],'sdepth':s['depth'],'scoop_z':s['z'],'clear':s['running_clearance'],'gfront':s['length']+c['guide']['start_gap'],'gback':c['guide']['end_y'],'ay':c['depth']+h['axis_y_offset'],'az':h['axis_z'],'bore':h['bore_d'],'hr':h['outer_r'],'kg':h['gap'],'hb':[[x,n]for x,n,k in kn if k=='body'],'hl':[[x,n]for x,n,k in kn if k=='lid'],'root_r':h['root_r'],'web_depth':h['web_depth'],'coupon_w':coupon_width(c),'coupon_bores':h['coupon_bores'],'shaft_d':h['shaft_d'],'head_d':h['head_d'],'head_t':h['head_t'],'axle_start':h['edge_margin']-.6,'axle_l':axle_length(c),'lid_z':l['z'],'lid_t':l['panel_t'],'rim_t':l['rim_t'],'fit':l['seat_clearance'],'skirt':e['skirt_t'],'side_t':e['body_side_t'],'lap':e['side_overlap'],'front_bottom':e['front_bottom_z'],'roof_gap':e['roof_clearance'],'backing_t':e['rear_backing_t'],'backing_start':c['depth']-e['rear_backing_setback']-e['rear_backing_t'],'recess':b['recess'],'cove':b['cove_r'],'grip_x':g['center_x'],'grip_y0':g['y_start'],'grip_y1':g['y_end'],'grip_r':g['radius'],'overflow_side_name':o['side']}
    vals.update({'o_'+k:v for k,v in o.items()if k!='side'})
    (ROOT/'parameters.scad').write_text('// Generated from config.json; millimeters.\n'+''.join(f'{k}={json.dumps(v)};\n'for k,v in vals.items())+'rebate=skirt+2*fit; lap_z=walltop-lap+fit; edge_bevel=0.6;\n')

def command():
    exe=shutil.which('openscad')
    return ['arch','-x86_64',exe]if platform.system()=='Darwin'and platform.machine()=='arm64'else[exe]
def export(part,name=None,extra=None):
    p=ROOT/'exports'/((name or part)+'.stl');p.parent.mkdir(exist_ok=True);logs=[]
    for backend in ['Manifold','CGAL']:
        cmd=command()+['--backend',backend,'--export-format','binstl','-D',f'part="{part}"']
        for x in extra or []:cmd+=['-D',x]
        run=subprocess.run(cmd+['-o',str(p),str(ROOT/'organizer.scad')],capture_output=True,text=True);logs.append(backend+'\n'+run.stdout+run.stderr)
        if not run.returncode and p.exists()and'WARNING:'not in run.stderr and'ERROR:'not in run.stderr:
            m=trimesh.load_mesh(p,process=True)
            if m.is_watertight and m.is_winding_consistent and m.volume>0:
                p.with_suffix('.log').write_text('\n'.join(logs));return p
    p.with_suffix('.log').write_text('\n'.join(logs));raise RuntimeError('Invalid closed solid: '+str(p))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--generate-only',action='store_true');ap.add_argument('--part');args=ap.parse_args();generate(load())
    if args.generate_only:return
    parts=[args.part]if args.part else['body','lid','overflow_drawer','overflow_fit_body','hinge_bores','hinge_lid_bores','axles','scoop','scoop_unlabelled']
    with ThreadPoolExecutor(max_workers=2)as pool:
        for p in pool.map(export,parts):print(p.name,flush=True)
    if not args.part:
        for i in range(1,load()['days']+1):print(export('scoop',f'day_{i:02}',[f'day_label={i}']).name,flush=True)
if __name__=='__main__':main()
