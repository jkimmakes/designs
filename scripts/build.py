#!/usr/bin/env python3
"""Export real OpenSCAD meshes. No third-party Python dependencies required."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]

def executable():
    exe = os.environ.get("OPENSCAD") or shutil.which("openscad")
    if not exe:
        raise SystemExit("Install OpenSCAD or set OPENSCAD to its executable.")
    # The installed universal 2026.09.30 macOS build fails its ARM Qt NEON check.
    # Its Intel CLI works under Rosetta; override with OPENSCAD_NATIVE=1 if fixed.
    if platform.system()=="Darwin" and platform.machine()=="arm64" and not os.environ.get("OPENSCAD_NATIVE"):
        return ["arch", "-x86_64", exe]
    return [exe]

def mesh_info(path):
    data=path.read_bytes()
    count=struct.unpack_from("<I",data,80)[0]
    if len(data)!=84+50*count:
        raise ValueError(f"Not a binary STL: {path}")
    edges={}; vertices={}; parent={}; volume=0.0
    low=[float("inf")]*3; high=[float("-inf")]*3
    def find(a):
        while parent[a]!=a:
            parent[a]=parent[parent[a]]; a=parent[a]
        return a
    def vid(v):
        key=tuple(round(t,4) for t in v)
        if key not in vertices:
            vertices[key]=len(vertices); parent[vertices[key]]=vertices[key]
        return vertices[key]
    for i in range(count):
        f=struct.unpack_from("<12fH",data,84+i*50)
        a,b,c=tuple(f[3:6]),tuple(f[6:9]),tuple(f[9:12])
        volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
        ids=[vid(v) for v in [a,b,c]]
        for j in range(3):
            u,v=ids[j],ids[(j+1)%3]
            if u==v: raise ValueError(f"Collapsed triangle in {path}")
            edge=tuple(sorted((u,v)))
            total,direction=edges.get(edge,(0,0))
            edges[edge]=(total+1,direction+(1 if u<v else -1))
            parent[find(u)]=find(v)
        for v in [a,b,c]:
            for j in range(3): low[j]=min(low[j],v[j]); high[j]=max(high[j],v[j])
    closed=all(n==2 and direction==0 for n,direction in edges.values())
    components=len({find(v) for v in vertices.values()})
    size=[round(b-a,3) for a,b in zip(low,high)]
    # All STLs are already in their documented print orientation.
    fits=size[2]<=210 and ((size[0]<=250 and size[1]<=210) or (size[1]<=250 and size[0]<=210))
    if not closed or volume<=0 or not fits:
        raise ValueError(f"Mesh failed: {path}: closed={closed}, volume={volume}, size={size}")
    return dict(triangles=count,closed_oriented_manifold=closed,connected_components=components,
                bounds_min_mm=[round(v,3) for v in low],size_mm=size,
                solid_volume_cm3=round(volume/1000,3),fits_mk3s=True,
                sha256=hashlib.sha256(data).hexdigest())

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--part",action="append",choices=["tray","rigid_plate","inserts_plate","fit_sample","clip","comb","clips","pour_spout","spout_fit_sample"],help="Export selected parts for iteration; does not update the full manifest")
    args=ap.parse_args()
    out=ROOT/"stl"; optional=ROOT/"optional-fit-test"; individual=ROOT/"individual-parts"
    out.mkdir(exist_ok=True); optional.mkdir(exist_ok=True); individual.mkdir(exist_ok=True)
    source=ROOT/"scad/pill_bagging_tray.scad"
    jobs=[(out/"01_sorting_tray_7_days_PLA.stl","tray",1),
          (out/"02_retaining_stand_PLA.stl","rigid_plate",1),
          (out/"03_dividers_spout_and_7_clips_PETG.stl","inserts_plate",9),
          (individual/"divider_insert_PETG.stl","comb",1),
          (individual/"seven_clips_PETG.stl","clips",7),
          (individual/"wide_latch_spout_PETG.stl","pour_spout",1),
          (optional/"narrow_funnel_fit_sample.stl","fit_sample",1),
          (optional/"single_petg_clip.stl","clip",1),
          (optional/"spout_receiver_trial_PLA.stl","spout_fit_sample",1)]
    if args.part:jobs=[job for job in jobs if job[1] in args.part]
    def export(job):
        target,part,count=job
        errors=[]
        for backend in ("Manifold","CGAL"):
            p=subprocess.run(executable()+["--hardwarnings","--backend",backend,"--export-format","binstl",
                 "-D",f'part="{part}"',"-o",str(target),str(source)],capture_output=True,text=True)
            try:
                if p.returncode:raise RuntimeError(p.stdout+p.stderr)
                info=mesh_info(target)
                info["export_backend"]=backend
                break
            except (ValueError,RuntimeError) as e:errors.append(str(e))
        else:raise RuntimeError("Both mesh exporters failed: "+"\n".join(errors))
        if info["connected_components"]!=count: raise ValueError(f"Unexpected part count: {target}")
        print(target.name+": "+str(info["size_mm"])+" mm; "+str(count)+" part(s)",flush=True)
        return str(target.relative_to(ROOT)),info
    with ThreadPoolExecutor(max_workers=4) as pool: meshes=dict(pool.map(export,jobs))
    if args.part:return
    manifest={"version":"wide-tabs-v20","days":7,"production_prints":3,
       "production_parts":{"tray_with_integral_funnels_and_recessed_clip_sockets":1,"arched_wall_stand_and_rim":1,"ledge_captured_flexible_divider_insert":1,"integral_raised_latch_spout_PETG":1,"vertical_PETG_clips":7},
       "workflow":"Broad working surface; seven fore-aft bags along one edge; enclosed thick-walled clip sockets with open paddle recesses; overlapping retaining ledges and releasable divider frame; broad inset spout cheeks latch into enclosed holes in thickened corner walls, smooth bag necks, dry clip sockets, aligned pour spout; PLA structure and a separate insert/clip plate.",
       "source_sha256":{"scad/pill_bagging_tray.scad":hashlib.sha256(source.read_bytes()).hexdigest()},
       "meshes":meshes,"physical_testing":"NOT PERFORMED"}
    (ROOT/"validation/meshes.json").write_text(json.dumps(manifest,indent=2)+"\n")

if __name__=="__main__": main()
