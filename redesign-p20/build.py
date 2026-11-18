"""Blend the flat ramp separators into the scoop webs; flush overflow cove."""
from pathlib import Path
import importlib.util
import json
import math
import shutil
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
P19 = PROJECT / 'redesign-p19'
spec = importlib.util.spec_from_file_location('p20_previous', P19 / 'build.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
base = previous.source.source.base
C = json.loads((ROOT / 'config.json').read_text())
CENTERS, DIVIDERS = previous.CENTERS, previous.DIVIDERS
read, solid, cube, sha = previous.read, previous.solid, previous.cube, previous.sha
pose = previous.source.prior.base.pose
sys.path.insert(0, str(PROJECT / 'redesign-p8'))
from axis_rays import AxisRays


def guide():
    d = C['flat_dividers']
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    end = C['guide_end_y_mm']
    left, right = C['side_wall_mm'] - .1, C['body_width_mm'] - C['side_wall_mm'] + .1
    inner = base.scoop_width(88) - base.SC['scoop']['wall_t']
    side = base.scoop_width(88) + C['scoop_side_clearance_mm']
    edge = (C['pitch_mm'] - d['width_mm']) / 2
    joint_rows = [connector_row(float(np.float32(start)),i) for i in range(1,7)]
    xs = np.unique(np.asarray(np.r_[np.linspace(left, right, math.ceil((right-left)/.3)+1),
        DIVIDERS, np.concatenate([r[0] for r in joint_rows]),
        np.concatenate([x + np.array([-edge,-side,-inner,0,inner,side,edge]) for x in CENTERS])], dtype=np.float32)).astype(float)
    ys = np.unique(np.asarray(np.linspace(start, end, math.ceil((end-start)/.2)+1), dtype=np.float32)).astype(float)
    distances = np.min(np.abs(xs[:,None] - np.asarray(CENTERS)[None,:]), axis=1)
    bulk = base.smooth((distances-inner)/(edge-inner))
    front = base.smooth((distances-side)/(edge-side))
    # The outside margins disappear into the existing tall side walls.
    outside = (xs < CENTERS[0]) | (xs > CENTERS[-1])
    front[outside] = bulk[outside]
    nose = base.rim_crown(88)
    for row,zrow in joint_rows:
        use = (xs>=row[0]) & (xs<=row[-1])
        front[use] = (np.interp(xs[use],row,zrow)-nose)/(d['top_z_mm']-nose)
    zs = []
    for y in ys:
        along = base.smooth((y-start)/(end-start))
        mix = base.smooth((y-start)/C['divider_transition']['bank_blend_mm'])
        across = front + (bulk-front)*mix
        floor = nose + (d['top_z_mm']-nose)*along
        zs.append(floor + (d['top_z_mm']-floor)*across)
    return base.terrain(np.tile(xs, (len(ys),1)), ys, zs, d['root_bottom_z_mm'])


def connector_row(y,index):
    a = C['divider_transition']['start_y_mm']
    b = C['scoop_length_mm'] + C['handoff_seam_mm']
    left,right = base.web_limits(y,index)
    left,right = float(np.float32(left)),float(np.float32(right))
    run = max(C['fixed_edge_blend_width_mm'],(right-left-C['flat_dividers']['width_mm'])/2)
    run = min(run,(right-left)/2)
    row = np.r_[np.linspace(left,left+run,33)[:-1],
                np.linspace(left+run,right-run,33)[:-1],
                np.linspace(right-run,right,33)]
    old = base.web_top(y,row,index)
    crown,outer,rise = base.rim_profile(y)
    distance = np.minimum(row-left,right-row)
    weight = base.smooth((y-a)/(b-a))
    edge_z = outer + (max(outer,base.rim_crown(88))-outer)*weight
    crest = base.rim_crown(a) + (C['flat_dividers']['top_z_mm']-base.rim_crown(a))*weight
    shape = (old-outer)/rise
    shape += weight*(base.smooth(distance/run)-shape)
    return row,edge_z+(crest-edge_z)*shape


def connector(index):
    a = C['divider_transition']['start_y_mm']
    b = C['scoop_length_mm'] + C['handoff_seam_mm']
    ys = np.unique(np.asarray(np.r_[base.y_samples(a,b),a,b], dtype=np.float32)).astype(float)
    rows = [connector_row(y,index) for y in ys]
    return base.terrain([r[0] for r in rows],ys,[r[1] for r in rows],C['flat_dividers']['root_bottom_z_mm'])


def overflow_closure():
    """Share the actual well profile across the entire removable wall.

    The previous closure matched the case only near its ends and had a
    4.2 mm central flare. Sample both neighboring fixed walls, rather than
    testing only the ends of that flare again.
    """
    bm = read(P19 / 'exports/body_PLA_REVIEW.stl')
    rays = AxisRays(bm,0,(-1,14))
    sections = []
    for y in [133.9,174.1]:
        s = trimesh.intersections.mesh_plane(bm,[0,1,0],[0,y,0]).reshape(-1,3)
        sections.extend(s[(s[:,0]>6)&(s[:,0]<13)&(s[:,2]>23.4)&(s[:,2]<=35.00001),2])
    floor = min(sections)
    zs = np.unique(np.r_[floor+.0001, np.linspace(floor+.0001,35,241),sections])
    zs = zs[zs>=floor+.00005]
    xs = []
    for z in zs:
        levels = [rays.levels(y,z) for y in [133.9,174.1]]
        assert all(len(v)>=2 for v in levels),(z,levels)
        xs.append(float(np.mean([v[-1] for v in levels])))
    seat = C['overflow_seat_z_mm']
    # The 45 degree lower flank grows out of the existing solid wall.
    # Exterior face and lid rebate retain their original datums.
    points = [(0,0),(0,32-seat),(3.6,32-seat),(3.6,35-seat)]
    points.extend((x,z-seat) for x,z in zip(xs[::-1],zs[::-1]))
    points.extend([(6.1,17.4-seat),(6.1,0)])
    new = base.prior.base.extrude(Polygon(points),-19.75,39.5).rotate([90,0,0])
    profile = {'z_global_mm':zs.tolist(),'inner_x_mm':xs,
               'reference_body_y_mm':[133.9,174.1], 'replaces_central_flare_mm':4.2,
               'lower_flank_start_global_z_mm':17.4}
    (ROOT/'validation/overflow-profile.json').write_text(json.dumps(profile,indent=2)+'\n')
    return new


def overflow_sweep(clearance=0.,half_width=19.75):
    p=json.loads((ROOT/'validation/overflow-profile.json').read_text())
    z=np.r_[17.4,p['z_global_mm']]
    x=np.r_[6.1,p['inner_x_mm']]+clearance
    points=[(-65,float(z[0])),(-65,float(z[-1]))]
    points.extend((float(u),float(v)) for u,v in zip(x[::-1],z[::-1]))
    return base.prior.base.extrude(Polygon(points),-half_width,2*half_width).rotate([90,0,0]).translate([0,154,0])


def save(a,name):
    q = a.to_mesh()
    m = trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=True)
    m.update_faces(m.nondegenerate_faces(height=1e-10))
    m.update_faces(m.unique_faces())
    m.remove_unreferenced_vertices()
    adjacent = m.face_adjacency
    rows,cols = np.r_[adjacent[:,0],adjacent[:,1]],np.r_[adjacent[:,1],adjacent[:,0]]
    graph = coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(len(m.faces),len(m.faces))).tocsr()
    count,labels = connected_components(graph,directed=False)
    sizes = np.bincount(labels)
    main = sizes.argmax()
    discarded = []
    for label in range(count):
        if label==main:continue
        sheet = trimesh.Trimesh(m.vertices,m.faces[labels==label],process=True)
        sheet.remove_unreferenced_vertices()
        v = sheet.vertices-sheet.vertices.mean(axis=0)
        _,_,axes = np.linalg.svd(v,full_matrices=False)
        thickness = float(np.ptp(v@axes[-1]))
        assert thickness<.001 and sheet.area<.25 and sizes[label]<=128,(name,thickness,sheet.area,int(sizes[label]))
        discarded.append({'faces':int(sizes[label]),'normal_thickness_mm':thickness,'area_mm2':float(sheet.area)})
    m = trimesh.Trimesh(m.vertices,m.faces[labels==main],process=True)
    m = previous.conform(m)
    assert m.is_watertight and m.is_winding_consistent and m.volume>0 and len(m.split())==1,name
    path = ROOT/'exports'/f'{name}.stl'
    m.export(path)
    loaded = read(path)
    assert loaded.is_watertight and loaded.is_winding_consistent and len(loaded.split())==1,name
    (ROOT/'validation'/f'{name}-export.json').write_text(json.dumps({
        'status':'pass','discarded_numerical_sheets':discarded,
        'maximum_allowed_normal_thickness_mm':.001,'watertight_binary_STL':True},indent=2)+'\n')
    print(name,flush=True)


def main():
    for folder in ['exports','validation','renders']:(ROOT/folder).mkdir(exist_ok=True)
    # Save moving parts first, since the generic robust exporter writes a
    # temporary body filename. Final body is exported last.
    oldwall = solid(read(PROJECT/'redesign-p10/exports/closure.stl'))
    newwall = overflow_closure()
    upper = cube([-.1,-20,17.4-C['overflow_seat_z_mm']],[13.2,20,40])
    for name in ['overflow_drawer_PETG_REVIEW','overflow_seated_REVIEW']:
        moving = solid(read(P19/'exports'/f'{name}.stl'))
        save((moving-((oldwall-newwall)^upper))+(newwall^upper),name)
    for name in ['daily_scoop_PETG_REVIEW.stl','daily_seated_REVIEW.stl']:
        shutil.copyfile(P19/'exports'/name,ROOT/'exports'/name)
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    cut = cube([float(np.float32(C['side_wall_mm'])),float(np.float32(start)),7.05],
               [float(np.float32(C['body_width_mm']-C['side_wall_mm'])),114,60])
    body = (solid(read(P19/'exports/body_PLA_REVIEW.stl'))-cut)+guide()
    for index in range(1,7):body = body+connector(index)
    # Clear the curved closure underneath the deck for its entire outward
    # path, with 0.3 mm horizontal and 0.25 mm end running clearances.
    body = body-overflow_sweep(C['overflow_pocket']['horizontal_clearance_mm'],
                              19.75+C['overflow_pocket']['end_clearance_mm'])
    save(body,'body_PLA_REVIEW')
    # The full body is authoritative; use a direct Boolean crop for review.
    review = body ^ cube([0,128,0],[38,180,35])
    m = base.mesh(review)
    assert m.is_watertight and m.is_winding_consistent
    m.export(ROOT/'exports/overflow_surround_FULL_HEIGHT_REVIEW.stl')
    deps = [ROOT/'build.py', ROOT/'config.json',P19/'build.py',P19/'config.json',
            PROJECT/'redesign-p17/build.py',PROJECT/'redesign-p17/config.json',
            PROJECT/'redesign-p17/stl_conformity.py', PROJECT/'redesign-p16/build.py',
            PROJECT/'redesign-p18/build.py',PROJECT/'redesign-p8/config.json',
            PROJECT/'redesign-p8/raw/scoop.stl',PROJECT/'redesign-p10/exports/closure.stl',
            *[P19/'exports'/n for n in ['body_PLA_REVIEW.stl','daily_scoop_PETG_REVIEW.stl',
              'daily_seated_REVIEW.stl','overflow_drawer_PETG_REVIEW.stl','overflow_seated_REVIEW.stl']]]
    manifest = {'prototype':C['prototype'],'status':'CAD review only; no print job',
                'daily_scoops_changed':False,'overflow_bowl_and_springs_preserved_below_global_z_mm':17.4,
                'inputs_sha256':{str(p.resolve()):sha(p) for p in deps},
                'exports_sha256':{p.name:sha(p) for p in (ROOT/'exports').glob('*.stl')}}
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':main()
