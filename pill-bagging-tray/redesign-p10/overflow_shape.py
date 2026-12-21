"""Longitudinal loft: diagonal pour bowl and a smooth rear-wall cove."""
import math
import numpy as np
import trimesh
import manifold3d as mf
from shapely.geometry import box,LineString

def mesh(kind='corner',rear_cove=True,cove_radius=8.6,low_rim=6.2):
    assert kind=='corner'
    poly=box(0,-19.6,62,19.6).buffer(-8).buffer(8,quad_segs=32)
    inner=poly.buffer(-2.4,quad_segs=24);center=np.array([24.,0.])
    angles=np.linspace(0,2*math.pi,720,endpoint=False);radii=[];heights=[]
    for a in angles:
        d=np.array([math.cos(a),math.sin(a)])
        i=np.asarray(LineString([center,center+120*d]).intersection(inner).coords[-1])
        radii.append(np.linalg.norm(i-center))
        q=np.clip(((i[0]+i[1])/math.sqrt(2)-32)/7,0,1)
        heights.append(13-(13-low_rim)*q*q*(3-2*q))
    def top(u,v):
        v=np.asarray(v);theta=np.arctan2(v,u-24)%(2*math.pi)
        radius=np.interp(theta,angles,radii,period=2*math.pi)
        h=np.interp(theta,angles,heights,period=2*math.pi)
        r=np.minimum(1,np.hypot(u-24,v)/radius)
        z=2.4+h*r**4
        if rear_cove and u<=6.1+cove_radius:
            x=np.clip(u-6.1,0,cove_radius)
            c=2.4+cove_radius-math.sqrt(max(0,cove_radius**2-(x-cove_radius)**2))
            blend=.6
            raised=np.maximum(z,c)+np.maximum(0,blend-np.abs(z-c))**2/(4*blend)
            q=np.clip((x-(cove_radius-1)),0,1);fade=1-q*q*(3-2*q)
            z=z+fade*(raised-z)
        return z
    positions=np.unique(np.r_[np.linspace(0,62,249),6.1,
        6.1+cove_radius*(1-np.cos(np.linspace(0,math.pi/2,97)))])
    rows=[]
    for u in positions:
        if u<8:ho=11.6+math.sqrt(max(0,64-(u-8)**2))
        elif u>54:ho=11.6+math.sqrt(max(0,64-(u-54)**2))
        else:ho=19.6
        hi=ho-2.4;vs=np.linspace(-hi,hi,97);zz=top(u,vs)
        arcs=[]
        for side in [-1,1]:
            z=float(top(u,np.array([side*hi]))[0])
            near=float(top(u,np.array([side*(hi-.01)]))[0])
            phi=math.atan2(z-near,.01)
            rr=2.4/(1+math.sin(phi));cv=hi+rr*math.sin(phi);cz=z-rr*math.cos(phi)
            arcs.append([[u,side*(cv+rr*math.cos(a)),cz+rr*math.sin(a)]for a in np.linspace(phi+math.pi/2,0,25)])
        row=arcs[0][::-1]+[[u,float(v),float(z)]for v,z in zip(vs[1:],zz[1:])]+arcs[1][1:]
        row += [[u,ho,.8],[u,ho-.8,0],[u,-ho+.8,0],[u,-ho,.8]]
        rows.append(row)
    n=len(rows[0]);vertices=np.asarray(rows).reshape(-1,3);faces=[]
    for j in range(len(rows)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;c=(j+1)*n+(k+1)%n;d=(j+1)*n+k
            faces.extend([[a,c,b],[a,d,c]])
    # The pouring-end section is concave. Ear-clip its true outline rather
    # than using a center fan that could cut through the open interior.
    for j,direction in [(0,-1),(len(rows)-1,1)]:
        row=np.asarray(rows[j]);flat=row[:,[1,2]]
        signed=np.sum(flat[:,0]*np.roll(flat[:,1],-1)-np.roll(flat[:,0],-1)*flat[:,1])
        order=np.arange(n)if signed>0 else np.arange(n)[::-1]
        tris=mf.triangulate([flat[order]],allow_convex=False)
        for tri in tris:
            idx=order[tri]+j*n
            p=vertices[idx]
            if np.cross(p[1]-p[0],p[2]-p[0])[0]*direction<0:idx=idx[::-1]
            faces.append(idx.tolist())
    m=trimesh.Trimesh(vertices,faces,process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0
    assert len(m.split())==1
    return m
