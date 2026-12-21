#!/usr/bin/env python3
"""Deterministic checks on actual exports. Physical behavior is never inferred."""
import json,hashlib,math,time,zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np,trimesh,manifold3d as mf
from scipy.spatial import cKDTree
from design import ROOT,load,centers,body_width,validate_config,axle_length
def mesh(name):return trimesh.load_mesh(ROOT/"exports"/(name+".stl"),process=True)
def solid(m):
    a=mf.Manifold(mf.Mesh(np.asarray(m.vertices,dtype=np.float32),np.asarray(m.faces,dtype=np.uint32)))
    if str(a.status())!="Error.NoError":raise ValueError(str(a.status()))
    return a
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def volume(a):return float(a.volume())
def cylinder_x(length,r):
    return mf.Manifold.cylinder(length,r,r,64).rotate([0,90,0])
def heights(m,x,y):
    t=m.triangles
    a,b,c=t[:,0],t[:,1],t[:,2]
    den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    good=np.abs(den)>1e-10
    a,b,c,den=a[good],b[good],c[good],den[good]
    u=((b[:,1]-c[:,1])*(x-c[:,0])+(c[:,0]-b[:,0])*(y-c[:,1]))/den
    v=((c[:,1]-a[:,1])*(x-c[:,0])+(a[:,0]-c[:,0])*(y-c[:,1]))/den
    hit=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
    z=u*a[:,2]+v*b[:,2]+(1-u-v)*c[:,2]
    return np.unique(np.round(z[hit],6))
