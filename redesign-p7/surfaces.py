#!/usr/bin/env python3
"""Parametric analytic scoop surfaces + OpenSCAD body, cover and fit samples."""
from pathlib import Path
import json, math, argparse, hashlib, subprocess, os, platform, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
def load():
    return json.loads((ROOT/"config.json").read_text())
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def width_at(y,c):
    s=c["scoop"]; h=s["width"]/2; r=s["plan_corner"]; L=s["length"]
    if y<5:
        return h-5+math.sqrt(max(0,25-(y-5)**2))
    target=h*s["mouth_ratio"]+r
    q=(y-(L*(1-s["nose_fraction"])))/(L*s["nose_fraction"]-r)
    h=h+(target-h)*float(smooth(q))
    if y>L-r: h-=r-math.sqrt(max(0,r*r-(y-(L-r))**2))
    return h
def floor_at(y,c):
    s=c["scoop"]; t=s["floor_t"]; dep=s["depth"]; L=s["length"]; g=s["grip_length"]
    if y<=g:return t+dep-edge_drop(y,0,.8)
    if y<g+15:return t+dep*(1+math.cos(math.pi*(y-g)/15))/2
    return t+s["nose_rise"]*float(smooth((y-(L-22))/22))-edge_drop(L-y,0,.8)
def edge_drop(y,start,r):
    if y>=start+r:return 0.0
    return r-math.sqrt(max(0,r*r-(y-start-r)**2))
def rim_at(y,c):
    s=c["scoop"]; t=s["floor_t"]
    value=t+s["depth"]+(s["nose_rise"]-s["depth"])*float(smooth((y-s["length"]*(1-s["nose_fraction"]))/(s["length"]*s["nose_fraction"])))
    return value-edge_drop(y,0,.8)-edge_drop(s["length"]-y,0,.8)
def clean(mesh):
    mesh.merge_vertices(digits_vertex=7)
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.remove_unreferenced_vertices()
    mesh.fix_normals()
    if mesh.volume<0:mesh.invert()
    return mesh
def closed_loft(rows):
    n=len(rows[0]); v=np.array(rows).reshape((-1,3)); faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            k=(i+1)%n;a=j*n+i;b=j*n+k;d=(j+1)*n+i;e=(j+1)*n+k
            faces.extend([[a,b,e],[a,e,d]])
    for j,reverse in [(0,True),(len(rows)-1,False)]:
        row=np.array(rows[j]); center=[0,row[0,1],(row[:,2].min()+row[:,2].max())/2]
        ci=len(v);v=np.vstack([v,center])
        for i in range(n):
            tri=[ci,j*n+i,j*n+(i+1)%n]
            faces.append(tri[::-1] if reverse else tri)
    return clean(trimesh.Trimesh(v,faces,process=False))
def scoop_mesh(c):
    s=c["scoop"]; rows=[]
    for y in np.linspace(0,s["length"],157):
        ho=width_at(y,c); hi=ho-s["wall_t"]
        f=floor_at(y,c); rim=rim_at(y,c); h=max(0,rim-f)
        # Quartic interior is tangent to a circular rim arc. The arc adapts
        # continuously as the sidewall fades out at the open nose; unlike a
        # fixed semicircular rim, it leaves no sharp crease at zero depth.
        phi=math.atan2(4*h,hi);r=s["wall_t"]/(1+math.sin(phi))
        centerx=hi+r*math.sin(phi);centerz=rim-r*math.cos(phi)
        arc=[[centerx+r*math.cos(a),y,centerz+r*math.sin(a)] for a in np.linspace(phi+math.pi/2,0,17)]
        pts=[[-p[0],p[1],p[2]] for p in arc[::-1]]
        for u in np.linspace(-1,1,81)[1:]:pts.append([hi*u,y,f+h*u**4])
        pts+=arc[1:]
        # Flat supported bottom with a 45-degree 0.8 mm print chamfer.
        br=.8
        pts.extend([[ho,y,br],[ho-br,y,0],[-ho+br,y,0],[-ho,y,br]])
        rows.append(pts)
    return closed_loft(rows)
def body_width(c):
    return c["days"]*c["day_pitch"]+2*c["side_margin"]
def centers(c):
    return [c["side_margin"]+(i+.5)*c["day_pitch"] for i in range(c["days"])]
def hinge_span(c):
    h=c["hinge"];return 2*h["body_knuckle_l"]+h["lid_knuckle_l"]+2*h["gap"]
def hinge_groups(c):
    W=body_width(c)
    return [W/2] if c["days"]<3 else [hinge_span(c)/2+8,W/2,W-hinge_span(c)/2-8]
def axle_length(c):return hinge_groups(c)[-1]-hinge_groups(c)[0]+hinge_span(c)+1.2
def coupon_width(c):return hinge_span(c)+12
def guide_z(x,y,c):
    s=c["scoop"]; g=c["guide"]; W=body_width(c)
    front=s["length"]+g["start_gap"]
    f=s["z"]+s["floor_t"]+s["nose_rise"]+g["handoff_downstep"]
    depth=(c["deck_z"]-f)*(1-float(smooth((y-front)/(g["end_y"]-front))))
    center=min(centers(c),key=lambda a:abs(a-x))
    u=abs(x-center)/(s["width"]/2+s["running_clearance"])
    w=max(0,1-u*u)**2
    return c["deck_z"]-depth*w-edge_drop(y,front,.8)
def guide_mesh(c):
    W=body_width(c); front=c["scoop"]["length"]+c["guide"]["start_gap"]
    xs=np.unique(np.r_[np.linspace(0,W,max(3,int(W/.65))),centers(c)])
    ys=np.linspace(front,c["guide"]["end_y"]+.02,66)
    rows=[]
    for y in ys:
        top=[[float(x),float(y),guide_z(float(x),float(y),c)] for x in xs]
        rows.append(top+[[float(x),float(y),c["base_t"]-.1] for x in xs[::-1]])
    # cap triangulation for these non-centered wide rows is handled separately
    n=len(rows[0]);v=np.array(rows).reshape((-1,3));faces=[]
    for j in range(len(rows)-1):
        for i in range(n):
            k=(i+1)%n; a=j*n+i;b=j*n+k;d=(j+1)*n+i;e=(j+1)*n+k
            faces.extend([[a,b,e],[a,e,d]])
    # Cap each terrain strip independently: a center fan would cross the
    # concave loading valleys and is not a valid triangulation.
    for j,reverse in [(0,True),(len(rows)-1,False)]:
        for i in range(len(xs)-1):
            a=j*n+i;b=a+1;d=j*n+n-1-i;e=d-1
            for tri in [[a,b,e],[a,e,d]]:
                faces.append(tri[::-1] if reverse else tri)
    return clean(trimesh.Trimesh(v,faces,process=False))
