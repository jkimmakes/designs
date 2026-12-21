"""Overflow contour review only. P9 retention preserved visibly as a reference."""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
import trimesh
import manifold3d as mf
from overflow_shape import mesh
ROOT=Path(__file__).resolve().parent
C=json.loads((ROOT/'config.json').read_text())
sys.path.insert(0,str(ROOT/'../redesign-p9'))
import build as baseline

def closure_mesh():
    c=C['closure'];half=c['opening_width']/2-c['side_clearance'];seat=3.4
    def cove(z):
        x=c['case_side_t'];r=c['case_cove_radius'];floor=c['case_basin_floor_z']
        if z>=floor+r:return x
        if z>=floor:return x+r-math.sqrt(max(0,r*r-(z-floor-r)**2))
        return x+max(0,z-(floor-r))
    def flare(z):
        if z<=19.5:return 6.1
        if z<23.8:return 6.1+4.2*(z-19.5)/4.3
        if z<=31:return 10.3
        return 6.1+4.2*max(0,34.4-z)/3.4
    # Beyond the fixed 32 mm-wide spillway, blend into the case's radius.
    # The lower flank is a 45-degree rise, so it grows from the wall in print.
    edge_start=c['inner_flare_blend_start_v']
    zs=np.unique(np.r_[np.linspace(seat,35,254),17.4,19.5,23.4,23.8,29.4,31,32,34.4,35])[::-1]
    vs=np.unique(np.r_[np.linspace(-half,half,161),-edge_start,edge_start])
    rows=[]
    for v in vs:
        q=np.clip((abs(v)-edge_start)/(half-edge_start),0,1);q=q*q*(3-2*q)
        inner=[[(1-q)*flare(z)+q*cove(z),v,z-seat]for z in zs]
        rows.append([[0,v,0],[0,v,32-seat],[3.6,v,32-seat],[3.6,v,35-seat]]+inner)
    n=len(rows[0]);vertices=np.asarray(rows).reshape(-1,3);faces=[]
    for j in range(len(rows)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;d=(j+1)*n+k;e=(j+1)*n+(k+1)%n
            faces.extend([[a,b,e],[a,e,d]])
    for j,side in [(0,-1),(len(rows)-1,1)]:
        flat=np.asarray(rows[j])[:,[0,2]]
        signed=np.sum(flat[:,0]*np.roll(flat[:,1],-1)-np.roll(flat[:,0],-1)*flat[:,1])
        order=np.arange(n)if signed>0 else np.arange(n)[::-1]
        for tri in mf.triangulate([flat[order]],allow_convex=False):
            ids=order[tri]+j*n;p=vertices[ids]
            if np.cross(p[1]-p[0],p[2]-p[0])[1]*side<0:ids=ids[::-1]
            faces.append(ids.tolist())
    m=trimesh.Trimesh(vertices,faces,process=True)
    if m.volume<0:m.invert()
    assert m.is_watertight and m.is_winding_consistent and len(m.split())==1
    return m

def save(a,name):
    q=a.to_mesh();m=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1
    m.export(ROOT/'exports'/f'{name}.stl');return m

def main():
    original=baseline.solid(mesh(low_rim=C['corner_pour']['low_rim_above_floor']))
    wall=baseline.solid(closure_mesh());source=original+wall
    rigid,spring,part=baseline.add_interface(source,'overflow')
    save(original,'overflow_bowl');save(wall,'closure');save(rigid,'overflow_rigid_review')
    save(part,'overflow_review_P9_spring_reference')
    files=['config.json','overflow_shape.py','build_review.py']
    report={'status':'geometry review only; not print released','preserved_receiver':'P9',
      'retention':'Unmodified P9 reference. Stronger PETG retention is pending material architecture selection.',
      'source_sha256':{n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in files},
      'exports_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (ROOT/'exports').glob('*.stl')}}
    (ROOT/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
    print('Overflow contour review exported; P9 reference springs retained, not print released.',flush=True)

if __name__=='__main__':main()
