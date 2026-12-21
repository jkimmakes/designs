import struct,math,hashlib,json,re,subprocess,tempfile
from build import ROOT
from check_slicing import support_summary
from pathlib import Path

def triangles(path):
 b=Path(path).read_bytes();out=[]
 for i in range(struct.unpack_from('<I',b,80)[0]):
  q=struct.unpack_from('<12fH',b,84+i*50);t=[q[3:6],q[6:9],q[9:12]]
  out.append((min(v[2]for v in t),max(v[2]for v in t),t))
 return out

def section(ts,z):
 out=[]
 for lo,hi,t in ts:
  if not lo<z<hi:continue
  ps=[]
  for a,b in zip(t,t[1:]+t[:1]):
   if(a[2]<z<b[2])or(b[2]<z<a[2]):
    f=(z-a[2])/(b[2]-a[2]);p=(a[0]+f*(b[0]-a[0]),a[1]+f*(b[1]-a[1]))
    if p not in ps:ps.append(p)
  if len(ps)==2:out.append(tuple(ps))
 return out

def distance(p,segs):
 x,y=p;inside=False;best=1e99
 for(a,b)in segs:
  ax,ay=a;bx,by=b
  if(ay>y)!=(by>y)and x<(bx-ax)*(y-ay)/(by-ay)+ax:inside=not inside
  dx=bx-ax;dy=by-ay;dd=dx*dx+dy*dy
  f=max(0,min(1,((x-ax)*dx+(y-ay)*dy)/dd))if dd else 0
  dist=(x-ax-f*dx)**2+(y-ay-f*dy)**2
  if dist<best:best=dist
 return 0 if inside else math.sqrt(best)

def measure(path):
 ts=triangles(path);worst=[]
 for k in range(130,math.ceil(max(t[1]for t in ts)/.2)+1):
  z=k*.2-.1+.00001;now=section(ts,z);prev=section(ts,z-.2)
  if not now or not prev:continue
  mx=0;pt=None
  for a,b in now:
   for f in [0,.5,1]:
    p=(a[0]*(1-f)+b[0]*f,a[1]*(1-f)+b[1]*f);d=distance(p,prev)
    if d>mx:mx=d;pt=p
  worst.append((mx,z,pt))
 return worst


def support_points(path):
    x=y=z=e=0;relative=False;kind=''
    for line in Path(path).read_text().splitlines():
        if line.startswith(';TYPE:'):kind=line[6:].strip()
        body=line.split(';')[0]
        if body=='M83':relative=True
        if body=='M82':relative=False
        if not body.startswith(('G0 ','G1 ','G92 ')):continue
        vals={k:float(v)for k,v in re.findall(r'([XYZE])(-?\d+(?:\.\d*)?)',body)}
        if body.startswith('G92'):e=vals.get('E',e);continue
        xx,yy,zz=vals.get('X',x),vals.get('Y',y),vals.get('Z',z)
        de=vals.get('E',0)if relative else vals.get('E',e)-e
        if de>0 and(x!=xx or y!=yy)and'support'in kind.lower():
            for f in [0,.5,1]:yield(x*(1-f)+xx*f,y*(1-f)+yy*f,z*(1-f)+zz*f)
        if'E'in vals:e=e+vals['E']if relative else vals['E']
        x,y,z=xx,yy,zz


def main():
    source=ROOT/'scad/pill_bagging_tray.scad';text=source.read_text()
    def val(n):return float(re.search(r'(?m)^'+n+r'\s*=\s*(-?[0-9.]+)\s*;',text).group(1))
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    h=sha(source);m=json.loads((ROOT/'validation/meshes.json').read_text())
    assert m['source_sha256']['scad/pill_bagging_tray.scad']==h
    spout='individual-parts/wide_latch_spout_PETG.stl'
    report={'source_sha256':h,'physical_testing':'NOT PERFORMED','mesh_sha256':{},
      'method':'Actual binary STL sections at 0.2 mm layer spacing compare outline vertices and edge midpoints to the preceding layer footprint in the tab region. Separate forced-on automatic-support slices inspect real extrusion paths; full production slicing is recorded separately. These are geometric print checks, not a force or print-success guarantee.',
      'layer_height_mm':.2,'maximum_allowed_sampled_layer_reach_mm':.23,'automatic_support_checks':{},'pass':False}
    growth=measure(ROOT/spout);maximum=max(x[0]for x in growth);assert maximum<.23,sorted(growth,reverse=True)[:4]
    report['raised_tab_layer_growth']={'planes_sampled':len(growth),'range_print_z_mm':[round(min(x[1]for x in growth),3),round(max(x[1]for x in growth),3)],'maximum_outline_reach_from_previous_layer_mm':round(maximum,6),'pass':True}
    old=ROOT.parent/'flush-latch-v18/individual-parts/flush_latch_spout_PETG.stl'
    if old.exists():
        previous=measure(old)
        report['previous_v18_comparison']={'previous_mesh_sha256':sha(old),'maximum_outline_reach_mm':round(max(x[0]for x in previous),6),'note':'Diagnostic baseline only; no previous file is needed to validate the current design.'}
    fd=val('deck_depth')+2*val('frame_margin')
    floor=val('bag_height')+val('bag_bottom_clearance')+val('funnel_drop')+val('spout_length')-val('bag_insertion')
    top=floor+val('rim_h');cy=fd-val('latch_center_y_offset')
    exe='/Applications/Original Prusa Drivers/PrusaSlicer.app/Contents/MacOS/PrusaSlicer'
    import os,shutil
    exe=os.environ.get('PRUSASLICER')or shutil.which('prusa-slicer')or exe
    common=['--export-gcode','--bed-shape','0x0,250x0,250x210,0x210','--max-print-height','210','--nozzle-diameter','.4','--layer-height','.2','--first-layer-height','.2','--perimeters','3','--fill-pattern','rectilinear','--skirts','0','--center','125,105','--support-material','--support-material-style','snug','--support-material-threshold','40','--support-material-buildplate-only']
    jobs=[(spout,100,5,'spout'),('stl/02_retaining_stand_PLA.stl',20,2,'stand'),('optional-fit-test/spout_receiver_trial_PLA.stl',20,2,'trial')]
    with tempfile.TemporaryDirectory(prefix='pill-raised-tab-audit-')as td:
        for name,fill,brim,kind in jobs:
            mesh=ROOT/name;report['mesh_sha256'][name]=sha(mesh);assert sha(mesh)==m['meshes'][name]['sha256']
            out=Path(td)/(kind+'.gcode');args=common+['--fill-density',str(fill)+'%','--brim-width',str(brim),('--no-dont-support-bridges'if kind=='spout'else'--dont-support-bridges')]
            rr=subprocess.run([exe]+args+['--output',str(out),str(mesh)],capture_output=True,text=True)
            log=rr.stdout+rr.stderr;assert rr.returncode==0 and'warning'not in log.lower(),log
            summary=support_summary(out.read_text());rec={'pass':True,'automatic_supports_enabled':True,'support_threshold_degrees':40,'bridges_left_unsupported':kind!='spout','support_extrusion':summary}
            if kind=='spout':assert summary['extrusion_moves']==0,summary
            else:
                info=m['meshes'][name];dx=125-info['bounds_min_mm'][0]-info['size_mm'][0]/2;dy=105-info['bounds_min_mm'][1]-info['size_mm'][1]/2
                region_counts=[{'rebate':0,'catch_opening':0}for _ in range(2)]
                for x,y,z in support_points(out):
                    px,py=x-dx,y-dy
                    nx=px if kind=='stand'else px-1
                    ny=fd-py if kind=='stand'else fd+1-py
                    nz=top-z
                    for side in [0,1]:
                        xx,yy=(nx,ny)if side==0 else(fd-ny,fd-nx)
                        # Slightly expanded receiver envelopes reject support
                        # touching a mating face, not just its empty interior.
                        u=(-xx+yy-(fd-30))/math.sqrt(2)
                        outer=-min(max(0,val('latch_cheek_bottom')+12),val('rim_base_thickening'))
                        in_seat=(-1.1<xx<val('latch_cheek_inside')+val('latch_seat_clearance')+.25 and val('latch_cheek_start')-.3<yy<val('latch_cheek_end')+.3 and u<.15 and floor+val('latch_cheek_bottom')-val('latch_seat_clearance')+xx-outer-.3<nz<floor+val('latch_cheek_top')+val('latch_seat_clearance')+.25)
                        roof=floor-val('latch_center_drop')-(val('latch_boss_height')+2*val('latch_hole_clearance'))/2-(val('latch_boss_width')+2*val('latch_hole_clearance'))/2+abs(yy-cy)
                        in_hole=(val('latch_cheek_inside')-.35<xx<val('latch_hole_reach')+1 and abs(yy-cy)<val('latch_boss_width')/2+val('latch_hole_clearance')+.3 and roof-.35<nz<floor-val('latch_center_drop')+val('latch_boss_height')/2+val('latch_hole_clearance')+.35)
                        region_counts[side]['rebate']+=int(in_seat);region_counts[side]['catch_opening']+=int(in_hole)
                assert all(not any(c.values())for c in region_counts),(kind,region_counts)
                rec['support_points_in_expanded_receiver_regions']=region_counts
                rec['note']='Support may remain on unrelated stand/corner contours; none enters the inspected tab seats or latch openings.'
            report['automatic_support_checks'][kind]=rec
            print(kind+': automatic-support audit passed',flush=True)
    report['pass']=True;(ROOT/'validation/printability.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Raised-tab maximum sampled layer reach: %.6f mm'%maximum)


if __name__=='__main__':main()
