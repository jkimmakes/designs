#!/usr/bin/env python3
"""Pure form study of two removable overflow scoops. No production changes."""
from pathlib import Path
import sys,json,math
import numpy as np
import trimesh
from shapely.geometry import Polygon,box,LineString
ROOT=Path(__file__).resolve().parent

def bezier(points,n=60):
    points=np.asarray(points,float);degree=len(points)-1
    t=np.linspace(0,1,n,endpoint=False)
    return sum(math.comb(degree,k)*(1-t[:,None])**(degree-k)*t[:,None]**k*p for k,p in enumerate(points))

def footprint(kind):
    if kind=='corner': return box(0,-19.6,62,19.6).buffer(-8).buffer(8,quad_segs=32)
    parts=[[(0,0),(0,-14),(8,-19.6),(20,-19.6)],
           [(20,-19.6),(36,-19.6),(50,-12),(60,-3)],
           [(60,-3),(63,0),(60,3)],
           [(60,3),(50,12),(36,19.6),(20,19.6)],
           [(20,19.6),(8,19.6),(0,14),(0,0)]]
    return Polygon(np.vstack([bezier(p)for p in parts]))

def mesh(kind):
    poly=footprint(kind);inner=poly.buffer(-2.4,quad_segs=24)
    center=np.array([24.,0.])
    angles=np.linspace(0,2*np.pi,240,endpoint=False)
    inside=[];outside=[];heights=[]
    for a in angles:
        d=np.array([math.cos(a),math.sin(a)])
        ray=LineString([center,center+120*d])
        i=np.asarray(ray.intersection(inner).coords[-1]);o=np.asarray(ray.intersection(poly).coords[-1])
        inside.append(i);outside.append(o)
        if kind=='point':
            t=np.clip((o[0]-32)/29,0,1);t=t*t*(3-2*t)
            h=13-11*t
        else:
            # The broad pouring end stays open; its rounded corner is a
            # low aiming edge rather than a small funnel throat.
            t=np.clip((o[0]-38)/24,0,1);t=t*t*(3-2*t)
            side=np.clip((o[1]+19.6)/39.2,0,1)
            h=13-t*(8+3*side)
        heights.append(h)
    inside=np.array(inside);outside=np.array(outside);H=np.array(heights)
    rings=[]
    # A broad central floor blends smoothly into the continuous sidewalls.
    for r in np.linspace(.015,1,65):
        xy=center+r*(inside-center)
        rings.append(np.c_[xy,2.4+H*r**4])
    # Adapt the circular rim to the interior slope, as in the earlier CAD.
    dist=np.linalg.norm(inside-center,axis=1)
    phi=np.arctan2(4*H,dist);w=np.linalg.norm(outside-inside,axis=1)
    rr=w/(1+np.sin(phi));normal=(outside-inside)/w[:,None]
    cc=inside+normal*(rr*np.sin(phi))[:,None]
    cz=2.4+H-rr*np.cos(phi)
    for t in np.linspace(0,1,21)[1:]:
        a=(phi+np.pi/2)*(1-t)
        xy=cc+normal*(rr*np.cos(a))[:,None]
        rings.append(np.c_[xy,cz+rr*np.sin(a)])
    rings.append(np.c_[outside,np.full(len(angles),.8)])
    for t in np.linspace(0,1,3)[1:]:
        xy=outside+t*(center-outside)*(.8/np.linalg.norm(center-outside,axis=1))[:,None]
        rings.append(np.c_[xy,np.full(len(angles),.8*(1-t))])
    bottom=rings[-1][:,:2]
    for r in np.linspace(.98,.015,30):
        rings.append(np.c_[center+r*(bottom-center),np.zeros(len(angles))])
    N=len(angles);v=np.vstack(rings);f=[]
    for j in range(len(rings)-1):
        for k in range(N):
            a=j*N+k;b=j*N+(k+1)%N;c=(j+1)*N+(k+1)%N;d=(j+1)*N+k
            f.extend([[a,c,b],[a,d,c]])
    for j,up in [(0,True),(len(rings)-1,False)]:
        ci=len(v);v=np.vstack([v,[*center,2.4 if up else 0]])
        for k in range(N):
            tri=[ci,j*N+k,j*N+(k+1)%N]
            f.append(tri if up else tri[::-1])
    m=trimesh.Trimesh(v,f,process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    assert len(m.split())==1
    return m

def main():
    (ROOT/'renders').mkdir(parents=True,exist_ok=True)
    report={}
    for kind in ['point','corner']:
        m=mesh(kind);m.export(ROOT/f'{kind}.stl')
        report[kind]=dict(watertight=True,connected_components=1,extents_mm=m.extents.tolist())
    report['scope']='Standalone form studies. Docking wall, retention, case fit, capsule flow and print settings are not part of this study.'
    (ROOT/'shape-check.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Two closed form-study meshes generated.',flush=True)
if __name__=='__main__':main()
