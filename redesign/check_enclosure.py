#!/usr/bin/env python3
"""Check closed-cover coverage and movement using the actual exported meshes.

Coverage is sampled, not a claim of an airtight or mathematically watertight
assembly. Each face has its own exterior band so an opposite wall cannot
incorrectly count as closing an opening.
"""
import json
import numpy as np
import trimesh
from design import ROOT,load,centers,body_width
from check_geometry import mesh,solid,sha,heights

class AxisRays:
    def __init__(self,m,axis,band):
        self.band=band; perm=[a for a in range(3)if a!=axis]+[axis]
        t=m.triangles[:,:,perm]
        t=t[(t[:,:,2].min(axis=1)<=band[1])&(t[:,:,2].max(axis=1)>=band[0])]
        a,b,c=t[:,0],t[:,1],t[:,2]
        den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
        good=np.abs(den)>1e-10
        self.a,self.b,self.c,self.den=a[good],b[good],c[good],den[good]
    def levels(self,u,v):
        a,b,c,d=self.a,self.b,self.c,self.den
        p=((b[:,1]-c[:,1])*(u-c[:,0])+(c[:,0]-b[:,0])*(v-c[:,1]))/d
        q=((c[:,1]-a[:,1])*(u-c[:,0])+(a[:,0]-c[:,0])*(v-c[:,1]))/d
        z=p*a[:,2]+q*b[:,2]+(1-p-q)*c[:,2]
        ok=(p>=-1e-7)&(q>=-1e-7)&(p+q<=1+1e-7)&(z>=self.band[0]-1e-6)&(z<=self.band[1]+1e-6)
        return np.unique(np.round(z[ok],6))
    def coverage(self,points):return np.array([len(self.levels(u,v))>0 for u,v in points])

def grid(a,b):return [(float(x),float(y))for x in a for y in b]
def main():
    c=load();e=c["enclosure"];l=c["lid"];s=c["scoop"];W=body_width(c);D=c["depth"]
    Bm=mesh("body");Lm=mesh("lid");Sm=mesh("scoop_unlabelled")
    shell=trimesh.util.concatenate([Bm,Lm]);roof=l["z"]+l["rim_t"]-l["panel_t"]
    xs=np.linspace(6,W-6,79);zs=np.linspace(3.5,roof-.5,37)
    faces={
      "front":(1,(-10,-.01),grid(xs,np.linspace(1.1,roof-.5,40))),
      "left":(0,(-.1,5.6),grid(np.linspace(3.5,158.3,53),zs)),
      "right":(0,(W-5.6,W+.1),grid(np.linspace(3.5,158.3,53),zs)),
      "rear":(1,(158.5,D+6),grid(xs,zs)),
      "roof":(2,(roof-.1,roof+l["panel_t"]+.1),grid(np.linspace(6,W-6,60),np.linspace(2,158,41))),
      "base":(2,(-.1,c["base_t"]+.1),grid(np.linspace(6,W-6,60),np.linspace(.3,158,41)))}
    results={}
    for name,(axis,band,points) in faces.items():
        covered=AxisRays(shell,axis,band).coverage(points)
        misses=[points[i]for i in np.flatnonzero(~covered)]
        assert not misses,(name,"uncovered exterior",misses[:8])
        results[name]={"samples":len(points),"uncovered":0,"exterior_band_mm":band}
    old=ROOT/"reference/p1-open-cover"
    baseline=trimesh.util.concatenate([trimesh.load_mesh(old/"body.stl"),trimesh.load_mesh(old/"lid.stl")])
    axis,band,points=faces["front"]
    old_missing=int((~AxisRays(baseline,axis,band).coverage(points)).sum())
    assert old_missing>len(points)/2,"The check must reject the original open-front cover"
    # Actual sections establish the front-wall thickness and lapped clearances.
    front=AxisRays(Lm,1,(-10,-.01)).levels(centers(c)[0],12)
    assert len(front)==2 and abs(np.ptp(front)-e["skirt_t"])<1e-4
    side_lid=AxisRays(Lm,0,(-.1,6)).levels(110,25)
    side_body=AxisRays(Bm,0,(-.1,6)).levels(110,25)
    assert len(side_lid)==2 and len(side_body)==2
    neck=side_body[1]-side_body[0];lateral=side_body[0]-side_lid[1]
    assert neck>=2.4-1e-4 and lateral>=.3
    lip_bottom=float(heights(Lm,l["seat_clearance"]+e["skirt_t"]/2,110)[0])
    neck_top=float(heights(Bm,(side_body[0]+side_body[1])/2,110)[-1])
    overlap=neck_top-lip_bottom;assert overlap>2.5
    rear_end=D+c["hinge"]["axis_y_offset"]-7-l["seat_clearance"]
    rear_y=rear_end-e["rear_backing_t"]/2
    backing_top=float(heights(Bm,W/2,rear_y)[-1]);ceiling=float(heights(Lm,W/2,rear_y)[0])
    roof_gap=ceiling-backing_top;assert .3<roof_gap<.5
    # Closed cover blocks withdrawal; open cover clears the full, padded path.
    B=solid(Bm);L=solid(Lm);S=solid(Sm)
    ay=D+c["hinge"]["axis_y_offset"];az=c["hinge"]["axis_z"]
    opened=L.translate([0,-ay,-az]).rotate([-l["open_angle"],0,0]).translate([0,ay,az])
    length=s["length"]+10
    env=trimesh.convex.convex_hull(np.vstack([Sm.vertices,Sm.vertices+[0,-length,0]]))
    pad=solid(trimesh.creation.box([.04,.04,.04]));sweep=solid(env).minkowski_sum(pad)
    for x in centers(c):
        seated=S.translate([x,0,s["z"]])
        assert (seated^L).volume()<1e-5
        assert (seated.translate([0,-2,0])^L).volume()>1
        assert (sweep.translate([x,0,s["z"]])^opened).volume()<1e-5
    assert (B^L).volume()<1e-5
    report={"prototype":c["prototype"],"status":"pass","scope":"Closed exterior sampled coverage and independent exported sections; no airtight, liquid-tight or fine-fragment seal claim.","face_coverage":results,"negative_original_cover_uncovered_front_samples":old_missing,"measurements_mm":{"front_apron_t":float(np.ptp(front)),"side_neck_t":float(neck),"side_running_gap":float(lateral),"side_overlap":overlap,"rear_wall_to_roof_gap":roof_gap},"closed_lid_blocks_all_seven_scoops":True,"opened_lid_clears_all_seven_continuous_withdrawal_paths":True,"physical_fit":"UNTESTED","source_sha256":{p:sha(ROOT/p)for p in ["config.json","exports/body.stl","exports/lid.stl","exports/scoop_unlabelled.stl","reference/p1-open-cover/body.stl","reference/p1-open-cover/lid.stl"]}}
    (ROOT/"validation/enclosure.json").write_text(json.dumps(report,indent=2)+"\n")
    print(f"Enclosure: {sum(v['samples']for v in results.values())} exterior samples covered; old canopy rejected ({old_missing} front misses). Side overlap {overlap:.2f} mm; rear roof gap {roof_gap:.2f} mm.")
if __name__=="__main__":main()
