"""Fit-only PETG revision for the already printed P12 PLA receivers.

Keep the P12 spring and catch exactly as modeled. Taller solid seating
shoulders take up vertical clearance; broad rear pads limit lateral rocking.
"""
from pathlib import Path
import importlib.util
import hashlib
import json

import numpy as np
import trimesh
from shapely.geometry import Polygon, box
from shapely import affinity

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT / 'config.json').read_text())
P12 = ROOT / '../redesign-p12'
spec = importlib.util.spec_from_file_location('p12_fit_baseline', P12 / 'build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh(a):
    q = a.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3],
                           np.asarray(q.tri_verts), process=True)


def shoulders(family):
    h = base.C[family]['width'] / 2
    p = base.P
    plan = base.p11.rounded(box(p['stop_u0'], h - p['stop_root_depth'],
                                p['stop_u1'], h + p['stop_projection']),
                            p['stop_corner_radius']).simplify(.001, preserve_topology=True)
    height = C[family]['shoulder_vertical_height']
    chamfer = C['shoulder_top_chamfer']
    top = plan.buffer(-chamfer, quad_segs=12)
    assert not top.is_empty
    lower = np.c_[np.asarray(plan.exterior.coords)[:-1],
                  np.full(len(plan.exterior.coords) - 1, height - .02)]
    upper = np.c_[np.asarray(top.exterior.coords)[:-1],
                  np.full(len(top.exterior.coords) - 1, height + chamfer)]
    foot = lower.copy()
    foot[:, 2] = 0
    lower[:, 2] = height
    one = base.solid(trimesh.convex.convex_hull(np.vstack([foot, lower, upper])))
    return [one, one.mirror([0, 1, 0])]


def guide_pads(family):
    f = base.C[family]
    h = f['width'] / 2
    extension = f['clearance'] - C['guide_running_gap_per_side']
    z0, z1 = C['guide_bottom_z'], C['guide_top_z']
    inner, outer = h - C['guide_root_depth'], h + extension
    u0, u1 = C[family]['guide_u0'], C[family]['guide_u1']
    plan = base.p11.rounded(box(u0, inner, u1, outer), C['guide_corner_radius'])
    prism = base.extrude(plan, z0, z1 - z0)
    # The underside grows outward at 45 degrees from the existing wall.
    # The top bevel and rounded plan corners give the pad gentle entries.
    bevel = 0.2
    profile = Polygon([(inner - .01, z0), (h, z0), (outer, z0 + extension),
                       (outer, z1 - bevel), (outer - bevel, z1),
                       (inner - .01, z1)])
    clip = base.extrude(profile, u0 - 1, u1 - u0 + 2).rotate([90, 0, 90])
    one = prism ^ clip
    return one + one.mirror([0, 1, 0])


def components(family):
    rigid = base.source(family) - base.relief_volume(family)
    for shoulder in shoulders(family):
        rigid = rigid + shoulder
    rigid = rigid + guide_pads(family)
    return rigid, base.leaves(family)


def save(a, name):
    m = mesh(a)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert len(m.split()) == 1, name
    m.export(ROOT / 'exports' / (name + '.stl'))
    return m


def main():
    (ROOT / 'exports').mkdir(exist_ok=True)
    (ROOT / 'validation').mkdir(exist_ok=True)
    previous = json.loads((P12 / 'manifest.json').read_text())
    inputs = [P12 / 'config.json', P12 / 'build.py', P12 / 'manifest.json',
              P12 / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl',
              P12 / '../redesign-p8/exports/lid.stl']
    for family in ['daily', 'overflow']:
        for suffix in ['slider_PETG', 'receiver_PLA']:
            f = P12 / 'exports' / f'{family}_{suffix}.stl'
            assert sha(f) == previous['exports_sha256'][f.name]
            inputs.append(f)
        rigid, spring = components(family)
        full = rigid + spring
        save(full, f'{family}_full_PETG')
        sample = full ^ base.cube([-.1, -30, -.1], [39, 30, 12])
        save(sample, f'{family}_slider_PETG')
        # The installed pose reflects the existing shoulder floor at -0.2.
        save(sample.translate([0, 0, C['closed_seat_z']]), f'{family}_seated_INSPECTION')
    data = {'prototype': C['prototype'], 'printed': False,
            'retention_geometry_changed': False, 'receiver_geometry_changed': False,
            'source_sha256': {n: sha(ROOT / n) for n in ['config.json', 'build.py']},
            'input_sha256': {str(p.resolve()): sha(p) for p in inputs},
            'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(data, indent=2) + '\n')
    print('P13 locating-fit meshes built; no print job created.', flush=True)


if __name__ == '__main__':
    main()
