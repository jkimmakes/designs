"""Prepare local PETG-only test projects and audit them. Never uploads/prints."""
from pathlib import Path
import configparser,subprocess,json,re,math,hashlib,zipfile
from build import ROOT
EXE='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
VENDOR=Path('/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/Resources/profiles/PrusaResearch.ini')

def profile():
    parser=configparser.RawConfigParser(strict=False,interpolation=None);parser.read(VENDOR)
    def resolved(name):
        s=dict(parser['filament:'+name]);out={}
        for p in s.pop('inherits','').split(';'):
            if p.strip():out.update(resolved(p.strip()))
        return {**out,**s}
    previous=ROOT/'../redesign-p9/print-settings/MK3S_PLA_FIT_NO_BRIM.ini'
    cfg={}
    for line in previous.read_text().splitlines():
        if not line.startswith('#')and' = 'in line:
            k,v=line.split(' = ',1);cfg[k]=v
    petg=resolved('Generic PETG')
    for k,v in petg.items():
        if k not in ['renamed_from','compatible_printers','compatible_printers_condition']:cfg[k]=v
    cfg.update(filament_settings_id='Generic PETG',default_filament_profile='Generic PETG',filament_colour='#202020',
      perimeters='4',support_material='0',support_material_auto='0',brim_width='0',skirts='0',raft_layers='0',
      raft_first_layer_expansion='0',wipe_tower='0',wipe_tower_brim_width='0',notes='P15 PETG ONLY. One overflow PETG sample. Use its matching P15 PLA receiver after that separate later print. No brim or supports.')
    out=ROOT/'print-settings';out.mkdir(exist_ok=True)
    path=out/'MK3S_GENERIC_PETG_NO_BRIM.ini'
    path.write_text('# P15: known MK3S printer settings plus installed official Generic PETG filament preset.\n'+''.join(f'{k} = {v}\n'for k,v in sorted(cfg.items())))
    return path,petg

def audit(g):
    settings={k.strip():v.strip()for line in g.splitlines()if line.startswith('; ')and' = 'in line for k,v in[line[2:].split(' = ',1)]}
    assert all(settings[k]=='0'for k in ['brim_width','skirts','raft_layers','support_material','wipe_tower','wipe_tower_brim_width'])
    assert settings['filament_type']=='PETG'and settings['filament_max_volumetric_speed']=='8'
    assert settings['temperature']=='240'and settings['first_layer_temperature']=='240'
    assert settings['bed_temperature']=='90'and settings['first_layer_bed_temperature']=='85'
    assert settings['perimeters']=='4'and settings['layer_height']=='0.2'and settings['nozzle_diameter']=='0.4'
    assert ';TYPE:Skirt/Brim'not in g and ';TYPE:Support material'not in g
    assert 'M862.3 P "MK3S"'in g and'M83'in g
    for token in ['M104 S240','M109 S240','M140 S85','M190 S85']:assert token in g,token
    assert not re.search(r'^M600\b',g,re.M),'No material changes in this all-PETG job'
    pos=dict(X=0.,Y=0.,Z=0.,E=0.);relative=False;kind='';feed=0;points=[];maxflow=0;purges=0
    for line in g.splitlines():
        if line.startswith(';TYPE:'):kind=line[6:]
        body=line.split(';',1)[0].strip()
        if body=='M83':relative=True
        if body=='M82':relative=False
        if body.startswith('G92 '):
            for k,v in re.findall(r'([XYZE])(-?\d*\.?\d+)',body):pos[k]=float(v)
            continue
        if not re.match(r'^G[01]\s',body):continue
        values={k:float(v)for k,v in re.findall(r'([XYZEF])(-?\d*\.?\d+)',body)};before=pos.copy()
        for k in pos:
            if k in values:pos[k]=pos[k]+values[k]if k=='E'and relative else values[k]
        if'F'in values:feed=values['F']
        de=pos['E']-before['E'];length=math.hypot(pos['X']-before['X'],pos['Y']-before['Y'])
        if de<=0 or length<=1e-6 or not kind:continue
        if kind=='Custom':
            assert not points and before['Y']==-3 and pos['Y']==-3 and abs(pos['Z']-.2)<.001
            assert 0<=before['X']<=100 and 0<=pos['X']<=100
            purges+=1;continue
        points.extend([[before[k]for k in'XYZ'],[pos[k]for k in'XYZ']])
        maxflow=max(maxflow,de*math.pi*(1.75/2)**2/length*feed/60)
    bounds=[[min(p[i]for p in points)for i in range(3)],[max(p[i]for p in points)for i in range(3)]]
    assert all(bounds[0][i]>=-.001 and bounds[1][i]<=[250,210,210][i]for i in range(3))
    assert maxflow<8.1,maxflow
    objects=sorted(set(re.findall(r'^; printing object (.+)',g,re.M)));assert len(objects)==1 and all('PETG'in n for n in objects),objects
    return {'estimated_time':settings.get('estimated printing time (normal mode)'),
      'filament_g':settings.get('total filament used [g]'),'extrusion_bounds_mm':bounds,'startup_purge_segments':purges,
      'max_flow_mm3_s':maxflow,'objects':objects,'material':'PETG','brim_mm':0,'supports':False,'perimeters':4,
      'temperature_c':240,'bed_first_later_c':[85,90]}

def main():
    settings,material=profile();out=ROOT/'slice-review';out.mkdir(exist_ok=True)
    # PrusaSlicer 2.9.6's 3MF importer calls the G-code-comment config parser.
    # Its archive config is semicolon-prefixed, not a bare INI file.
    embedded='; generated by PrusaSlicer 2.9.6\n'+''.join('; '+line+'\n'for line in settings.read_text().splitlines()if' = 'in line and not line.startswith('#'))
    report={'status':'running','scope':'Local slice audit only. Physical readiness, authorization, and printer status are recorded in the PETG print-job preflight.',
      'vendor_profile_sha256':hashlib.sha256(VENDOR.read_bytes()).hexdigest(),
      'resolved_filament_settings':material,'profile_sha256':hashlib.sha256(settings.read_bytes()).hexdigest(),
      'embedded_project_config_verified_by_slicing_without_external_profile':True,'jobs':[]}
    for j in json.loads((ROOT/'layouts_petg.json').read_text()):
        model=ROOT/j['model_3mf'];stem=model.stem;project=out/(stem+'_MK3S.3mf');gcode=out/(stem+'_MK3S.gcode')
        export=subprocess.run([EXE,'--load',str(settings),'--export-3mf','--dont-arrange','--threads','1','--output',str(project),str(model)],capture_output=True,text=True)
        assert export.returncode==0,export.stderr
        # CLI --export-3mf writes geometry/object metadata without the print
        # profile. Add the standard full-project config explicitly, rather
        # than letting a later CLI invocation silently use default PLA.
        with zipfile.ZipFile(project,'a',compression=zipfile.ZIP_DEFLATED)as z:
            assert 'Metadata/Slic3r_PE.config'not in z.namelist()
            z.writestr('Metadata/Slic3r_PE.config',embedded)
        # Deliberately load no external INI: the audited G-code must acquire
        # PETG/material/adhesion settings from the delivered project itself.
        run=subprocess.run([EXE,'--export-gcode','--dont-arrange','--threads','1','--output',str(gcode),str(project)],capture_output=True,text=True)
        log=export.stdout+export.stderr+run.stdout+run.stderr;(out/(stem+'.log')).write_text(log)
        assert run.returncode==0 and not re.search(r'warning|error',log,re.I),log
        item=audit(gcode.read_text());item.update(file=str(project.relative_to(ROOT)),gcode=str(gcode.relative_to(ROOT)),
          input_model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),
          project_sha256=hashlib.sha256(project.read_bytes()).hexdigest(),gcode_sha256=hashlib.sha256(gcode.read_bytes()).hexdigest(),status='pass')
        report['jobs'].append(item);print(stem+': '+str(item['estimated_time'])+'; '+str(item['filament_g'])+' g PETG',flush=True)
    report['status']='pass';report['source_sha256']=hashlib.sha256((ROOT/'slice_petg.py').read_bytes()).hexdigest()
    (ROOT/'validation/slicer_petg.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
