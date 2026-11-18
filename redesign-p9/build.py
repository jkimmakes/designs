#!/usr/bin/env python3
"""Build a matched modular body and true cut-out fit samples from it."""
from pathlib import Path
import sys,json,math,hashlib,importlib.util
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import Polygon,box
from shapely.geometry.polygon import orient
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'config.json').read_text());P=C['retention']
P8=ROOT/C['p8_source']

def read(p):return trimesh.load_mesh(p,process=True)
def solid(m):
 a=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
 assert str(a.status())=='Error.NoError',a.status()
 return a
def cube(a,b):return mf.Manifold.cube((np.array(b)-a).tolist()).translate(a)
def extrude(poly,z,h):
 return mf.CrossSection([np.asarray(orient(poly,sign=1).exterior.coords[:-1],dtype=np.float64)]).extrude(h).translate([0,0,z])
def local_poly(poly,side):
 from shapely import affinity
 return affinity.scale(poly,xfact=1,yfact=side,origin=(0,0))
def export(a,name):
 assert str(a.status())=='Error.NoError',(name,a.status())
 q=a.to_mesh();m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=False)
 assert m.is_watertight and m.is_winding_consistent and m.volume>0,(name,'invalid exported solid')
 assert len(m.split())==1,(name,'disconnected parts')
 m.export(ROOT/'exports'/f'{name}.stl');print(name,flush=True);return m
def body_pose(part,family,center=0):
 if family=='daily':return part.rotate([0,0,90]).translate([center,0,C['daily']['seat_z']])
 return part.translate([0,C['overflow']['center_y'],C['overflow']['seat_z']])
def pocket(h,clear,u0,u1):
 # Widthwise relief roof rises at 45 degrees. Negative space starts inside
 # the running gap, and cuts only 0.45 mm into each real body web.
 edge=h+clear;dep=P['pocket_depth'];z=P['pocket_roof_start']
 yz=[(edge-.1,-.2),(edge+dep,-.2),(edge+dep,z),(edge-.1,z+dep+.1)]
 a=extrude(Polygon(yz),u0,u1-u0)
 # Input extrusion coordinates (v,z,u) -> (u,v,z).
 return a.rotate([90,0,90])
def receiver_cuts(family):
 f=C[family];h=f['width']/2;out=None
 off=f.get('retention_offset_u',0)
 for u0,u1 in [(P['pocket_u0']+off,P['pocket_u1']+off),(-.1,P['stop_u1'])]:
  a=pocket(h,f['clearance'],u0,u1)
  out=a if out is None else out+a
  out=out+a.mirror([0,1,0])
 return out
def leaf_solids(width,thickness=None,offset=0):
 h=width/2;t=thickness or P['leaf_thickness'];inside=h-P['relief_depth']
 root=Polygon([(9,inside-.3),(12.1,inside-.3),(15,h-t),(P['free_end_u'],h-t),(P['free_end_u'],h),(9,h)])
 root=root.buffer(-.28).buffer(.28,quad_segs=12)
 us=np.linspace(P['bump_u0'],P['bump_u1'],81)
 vs=h+P['bump_projection']*np.sin(np.pi*(us-us[0])/(us[-1]-us[0]))**2
 bump=Polygon([(us[0],h-.25),*zip(us,vs),(us[-1],h-.25)])
 poly=root.union(bump)
 if offset:
  from shapely import affinity
  poly=affinity.translate(poly,xoff=offset)
 return [extrude(local_poly(poly,side),0,P['leaf_height'])for side in [-1,1]]
def flex(a,d,offset=0):
 q=a.to_mesh();v=np.asarray(q.vert_properties)[:,:3].astype(float)
 u=np.clip((v[:,0]-P['root_u']-offset)/(29.8-P['root_u']),0,1)
 v[:,1]-=np.sign(v[:,1])*d*u*u*(3-u)/2
 return solid(trimesh.Trimesh(v,np.asarray(q.tri_verts),process=False))
def relief_volume(family):
 h=C[family]['width']/2;off=C[family].get('retention_offset_u',0)
 cut=box(11+off,h-P['relief_depth'],33.2+off,h+1.6).buffer(-.55).buffer(.55,quad_segs=12)
 cuts=[extrude(local_poly(cut,s),-.1,P['relief_top']+.1)for s in [-1,1]]
 return cuts[0]+cuts[1]
def add_interface(original,family):
 h=C[family]['width']/2;base=original;off=C[family].get('retention_offset_u',0)
 base=base-relief_volume(family)
 # Broad stop shoulders have their rear faces exactly at u=7. They seat
 # against matching body pockets, independently of spring stiffness.
 stop=box(P['stop_u0'],h-2.6,P['stop_u1'],h+P['stop_projection'])
 for side in [-1,1]:base=base+extrude(local_poly(stop,side),0,6)
 leaf=leaf_solids(C[family]['width'],offset=off);springs=leaf[0]+leaf[1]
 return base,springs,base+springs
def daily_source():
 return solid(read(P8/'exports/day_04.stl')).rotate([0,0,-90])
def overflow_source():
 # Use the latest diagonal corner study as the actual bowl shape.
 from overflow_shape import mesh
 m=mesh('corner',rear_cove=True)
 assert m.is_watertight and m.is_winding_consistent
 bowl=solid(m)
 # Rebuild the simple closure wall from primitives; do not carry an old
 # bowl fragment into the new shape.
 seat=C['overflow']['seat_z']
 wall=cube([0,-19.65,0],[6.1,19.65,32-seat])
 wall=wall+cube([3.6,-19.65,32-seat-.02],[6.1,19.65,35-seat])
 flare=Polygon([(6.,19.5-seat),(10.3,23.8-seat),(10.3,31-seat),(6.,34.4-seat)])
 # Extrude an XZ profile along the transverse axis.
 face=extrude(flare,0,39.3).rotate([90,0,0]).translate([0,19.65,0])
 return bowl+wall+face
def build():
 (ROOT/'exports').mkdir(exist_ok=True);(ROOT/'validation').mkdir(exist_ok=True)
 daily=add_interface(daily_source(),'daily')
 overflow=add_interface(overflow_source(),'overflow')
 export(daily[0],'daily_rigid');export(daily[1].decompose()[0],'daily_spring_inspection')
 export(daily[2],'daily_scoop')
 export(overflow[0],'overflow_rigid');export(overflow[2],'overflow_drawer')
 body=solid(read(P8/'exports/body.stl'))
 # Remove only the former rigid nose catch from the original body.
 cy=C['overflow']['center_y']
 body=body-cube([55.4,cy-8.1,7.8],[63.4,cy+8.1,21.0])
 source=json.loads((P8/'config.json').read_text())
 centers=[source['side_margin']+(i+.5)*source['day_pitch']for i in range(7)]
 for center in centers:body=body-body_pose(receiver_cuts('daily'),'daily',center)
 body=body-body_pose(receiver_cuts('overflow'),'overflow')
 export(body,'body')
 # Keep full wall webs around one middle bay and the true handoff ramp.
 center=centers[3];web=source['day_pitch']-C['daily']['width']-2*C['daily']['clearance']
 half=C['daily']['width']/2+C['daily']['clearance']+web
 daily_case=body^cube([center-half,-.1,0],[center+half,120,25.4])
 overflow_case=body^cube([0,cy-26,0],[C['overflow']['receiver_length'],cy+26,35.01])
 export(daily_case,'daily_receiver');export(overflow_case,'overflow_receiver')
 inputs=[P8/'exports/body.stl',P8/'exports/day_04.stl',ROOT/'overflow_shape.py']
 manifest=dict(prototype=C['prototype'],config_sha256=hashlib.sha256((ROOT/'config.json').read_bytes()).hexdigest(),
  inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest()for p in inputs},
  exports={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'exports').glob('*.stl')},
  sample_day_center_x=center,receiver_web_nominal_mm=web-2*P['pocket_depth'])
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
 return body,daily,overflow,center
if __name__=='__main__':build()
