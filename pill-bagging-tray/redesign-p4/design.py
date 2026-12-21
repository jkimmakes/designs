#!/usr/bin/env python3
"""Generate parametric P4 scoop/guide surfaces and export editable OpenSCAD CAD."""
from surfaces import *

def validate_config(c):
    s=c['scoop'];h=c['hinge'];e=c['enclosure'];l=c['lid']
    assert isinstance(c['days'],int) and 1<=c['days']<=7
    assert body_width(c)<=246 and c['depth']+h['axis_y_offset']+h['outer_r']+6.5<=208
    assert s['floor_t']>=2.4 and s['wall_t']>=2.4
    assert c['day_pitch']-s['width']-2*s['running_clearance']>=2.4
    assert c['deck_z']>s['z']+s['floor_t']+s['depth']+s['wall_t']/2
    assert e['body_side_t']-e['skirt_t']-2*l['seat_clearance']>=2.4
    assert e['body_side_t']<centers(c)[0]-s['width']/2-s['running_clearance']
    assert h['outer_r']-h['bore_d']/math.sqrt(2)>=3.5
    assert math.sqrt(h['outer_r']**2+2*h['outer_r']*h['root_r'])<h['web_depth']
    groups=hinge_groups(c)
    assert all(b-a>=hinge_span(c)+2.4 for a,b in zip(groups,groups[1:])), 'Hinge groups overlap or leave a thin web at this count/width; this P4 layout qualifies seven days.'
    assert c['working_basin']['recess']>0
    assert c['overflow']['side'] in ('left','right')

def generate(c):
    validate_config(c)
    (ROOT/'raw').mkdir(exist_ok=True)
    for name,m in [('scoop',scoop_mesh(c)),('guides',guide_mesh(c))]:
        assert m.is_watertight and m.is_winding_consistent and m.volume>0
        m.export(ROOT/'raw'/(name+'.stl'))
    s=c['scoop'];h=c['hinge'];l=c['lid'];e=c['enclosure'];o=c['overflow'];b=c['working_basin'];g=c['side_grips']
    vals={'days':c['days'],'W':body_width(c),'D':c['depth'],'margin':c['side_margin'],'pitch':c['day_pitch'],'deck':c['deck_z'],'walltop':c['wall_top'],'base':c['base_t'],'webtop':c['bay_web_top'],'sw':s['width'],'L':s['length'],'sfloor':s['floor_t'],'sdepth':s['depth'],'scoop_z':s['z'],'clear':s['running_clearance'],'gfront':s['length']+c['guide']['start_gap'],'gback':c['guide']['end_y'],'ay':c['depth']+h['axis_y_offset'],'az':h['axis_z'],'bore':h['bore_d'],'hr':h['outer_r'],'kl':h['body_knuckle_l'],'ll':h['lid_knuckle_l'],'kg':h['gap'],'hg':hinge_groups(c),'root_r':h['root_r'],'web_depth':h['web_depth'],'coupon_w':coupon_width(c),'coupon_bores':[2.1,2.2,2.3,2.4],'shaft_d':h['shaft_d'],'head_d':h['head_d'],'head_t':h['head_t'],'lid_z':l['z'],'lid_t':l['panel_t'],'rim_t':l['rim_t'],'fit':l['seat_clearance'],'skirt':e['skirt_t'],'side_t':e['body_side_t'],'lap':e['side_overlap'],'front_bottom':e['front_bottom_z'],'roof_gap':e['roof_clearance'],'backing_t':e['rear_backing_t'],'backing_start':c['depth']-e['rear_backing_setback']-e['rear_backing_t'],'recess':b['recess'],'basin_front':b['front_offset'],'cove':b['cove_r'],'grip_x':g['center_x'],'grip_y0':g['y_start'],'grip_y1':g['y_end'],'grip_r':g['radius'],'overflow_side_name':o['side'],'oy':o['start_y'],'olen':o['opening_length'],'gate_x':o['gate_inner_x'],'gate_floor':o['pocket_floor_z'],'gate_bottom':o['gate_bottom_z'],'gate_fit':o['fit_clearance'],'tray_w':o['tray_width'],'tray_l':o['tray_length'],'tray_h':o['tray_height'],'tray_entry':o['tray_entry_z'],'key_depth':o['key_depth'],'key_w':o['key_width']}
    text='// Generated from config.json; millimeters.\n'+''.join(f'{k}={json.dumps(v)};\n' for k,v in vals.items())
    text+='rebate=skirt+2*fit; lap_z=walltop-lap+fit; edge_bevel=0.6;\n'
    (ROOT/'parameters.scad').write_text(text)

def command():
    exe=shutil.which('openscad')
    return ['arch','-x86_64',exe] if platform.system()=='Darwin' and platform.machine()=='arm64' else [exe]

def export(part,name=None,extra=None):
    p=ROOT/'exports'/((name or part)+'.stl');p.parent.mkdir(exist_ok=True)
    logs=[]
    for backend in ['Manifold','CGAL']:
        cmd=command()+['--backend',backend,'--export-format','binstl','-D',f'part="{part}"']
        for x in extra or []:cmd+=['-D',x]
        run=subprocess.run(cmd+['-o',str(p),str(ROOT/'organizer.scad')],capture_output=True,text=True)
        logs.append(backend+'\n'+run.stdout+run.stderr)
        if not run.returncode and p.exists() and 'WARNING:' not in run.stderr and 'ERROR:' not in run.stderr:
            m=trimesh.load_mesh(p,process=True)
            if m.is_watertight and m.is_winding_consistent and m.volume>0:
                (p.with_suffix('.log')).write_text('\n'.join(logs));return p
    p.with_suffix('.log').write_text('\n'.join(logs));raise RuntimeError('Invalid closed solid: '+str(p))

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--generate-only',action='store_true');ap.add_argument('--part');args=ap.parse_args()
    generate(load())
    if args.generate_only:return
    parts=[args.part] if args.part else ['body','scoop','scoop_unlabelled','lid','axles','trial_body','hinge_body','hinge_lid','hinge_bores','hinge_lid_bores','overflow_gate','overflow_tray','overflow_fit_body']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for p in pool.map(export,parts):print(p.name,flush=True)
    if not args.part:
        for i in range(1,load()['days']+1):print(export('scoop',f'day_{i:02}',[f'day_label={i}']).name,flush=True)
if __name__=='__main__':main()
