"""Extend the leading catch flank to preload it against the closed stop.

Retain the P12 rigid parts, spring root, peak projection, rear entry ramp,
relief and PLA receivers. Do not carry over the P13 locating-fit changes.
"""
from pathlib import Path
import importlib.util
import json
import hashlib
import numpy as np
import trimesh
from shapely.geometry import Polygon
from shapely import affinity

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT / 'config.json').read_text())
P12 = ROOT / C['baseline']
spec = importlib.util.spec_from_file_location('p12_axial_baseline', P12 / 'build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
read, solid, cube = base.read, base.solid, base.cube


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def leaf_polygon(family):
    p, f = base.P, base.C[family]
    h = f['width'] / 2
    inside = h - p['relief_depth']
    root = Polygon([(p['root_start_u'], inside - .3), (p['root_end_u'], inside - .3),
                    (p['free_start_u'], h - p['leaf_root_thickness']),
                    (p['free_end_u'], h - p['leaf_tip_thickness']),
                    (p['free_end_u'], h), (p['root_start_u'], h)])
    r, t = p['root_corner_radius'], p['tip_corner_radius']
    root = root.buffer(r, quad_segs=16).buffer(-r, quad_segs=16)
    root = root.buffer(-t, quad_segs=16).buffer(t, quad_segs=16)
    front = C[family]['bump_front_u']
    bump = Polygon([(front, h - .25), (front, h),
                    (p['bump_crest_start_u'], h + f['bump_projection']),
                    (p['bump_crest_end_u'], h + f['bump_projection']),
                    (p['bump_rear_u'], h), (p['bump_rear_u'], h - .25)])
    bump = base.p11.rounded(bump, p['bump_corner_radius'])
    return affinity.translate(root.union(bump), xoff=f['retention_offset_u'])


base.p11.leaf_polygon = leaf_polygon


def components(family):
    # Reuse the canonical P12 construction, including its original stops.
    # This avoids tiny STL-rounding remnants when subtracting those stops
    # for the continuous motion certificate. Compare against the printed
    # baseline export explicitly in check_geometry.py.
    rigid = base.source(family) - base.relief_volume(family)
    for shoulder in base.shoulders(family):
        rigid = rigid + shoulder
    return rigid, base.leaves(family)


def required_contact_deflection(family, case, leaf, travel=0., side=0., lift=0.):
    """Geometric imposed bend needed to avoid the case; not a force solve."""
    def overlap(d):
        part = base.flex(leaf, d, family).translate([-travel, side, lift])
        return abs((part ^ case).volume()) > C['contact_overlap_tolerance_mm3']
    if not overlap(0):
        return 0.
    lo, hi = 0., 2.
    assert not overlap(hi)
    for _ in range(28):
        mid = (lo + hi) / 2
        if overlap(mid):
            lo = mid
        else:
            hi = mid
    return hi


def save(a, name):
    q = a.to_mesh()
    m = trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3],
                        np.asarray(q.tri_verts), process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert len(m.split()) == 1, name
    m.export(ROOT / 'exports' / (name + '.stl'))


def main():
    (ROOT / 'exports').mkdir(exist_ok=True)
    (ROOT / 'validation').mkdir(exist_ok=True)
    previous = json.loads((P12 / 'manifest.json').read_text())
    inputs = [P12 / 'config.json', P12 / 'build.py', P12 / 'manifest.json']
    states = {}
    for family in ['daily', 'overflow']:
        for suffix in ['rigid_INSPECTION', 'slider_PETG', 'spring_INSPECTION', 'receiver_PLA']:
            path = P12 / 'exports' / f'{family}_{suffix}.stl'
            assert sha(path) == previous['exports_sha256'][path.name]
            inputs.append(path)
        rigid, leaf = components(family)
        case = solid(read(P12 / 'exports' / f'{family}_receiver_PLA.stl'))
        d0 = required_contact_deflection(family, case, leaf)
        d1 = base.required_deflection(family, False)
        full = rigid + leaf
        save(full, family + '_full_PETG_INSPECTION')
        save(leaf, family + '_spring_INSPECTION')
        sample = full ^ cube([-.1, -30, -.1], [39, 30, 12])
        save(sample, family + '_slider_PETG')
        save(rigid + base.flex(leaf, d0 + .005, family), family + '_closed_FULL_INSPECTION')
        states[family] = {'centered_closed_contact_deflection_mm': d0,
                          'sliding_prescribed_deflection_mm': d1}
    for name in ['body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl']:
        inputs.append(P12 / 'exports' / name)
    inputs.append(P12 / '../redesign-p8/exports/lid.stl')
    manifest = {'prototype': C['prototype'], 'printed': False,
                'receiver_geometry_changed': False, 'rigid_parts_changed': False,
                'states': states,
                'source_sha256': {n: sha(ROOT / n) for n in ['config.json', 'build.py']},
                'input_sha256': {str(p.resolve()): sha(p) for p in inputs},
                'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(states, indent=2), flush=True)


if __name__ == '__main__':
    main()
