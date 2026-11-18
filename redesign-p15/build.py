"""Opposed overflow catches, a matched tighter receiver, and no daily changes."""
from pathlib import Path
import importlib.util
import json
import hashlib
import numpy as np
import trimesh
from shapely.geometry import box, Polygon

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT / 'config.json').read_text())
P14 = ROOT / '../redesign-p14'
spec = importlib.util.spec_from_file_location('p14_overflow_baseline', P14 / 'build.py')
p14 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p14)
base = p14.base
P12 = base.ROOT
read, solid, cube = base.read, base.solid, base.cube
base.C['overflow']['clearance'] = C['running_clearance_per_side_mm']
base.C['overflow']['bump_projection'] = C['bump_projection_mm']
p14.C['overflow']['bump_front_u'] = C['bump_front_u']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def mesh(a):
    q = a.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3],
                           np.asarray(q.tri_verts), process=True)


def smoothstep(value):
    t = np.clip(value, 0, 1)
    return t * t * (3 - 2 * t)


def reinforced_source():
    original = base.source('overflow')
    q = original.to_mesh()
    vertices = np.asarray(q.vert_properties)[:, :3].astype(float)
    # Thicken only the inside of the clean source mesh. The outer plan
    # contour and bottom remain fixed; smooth falloffs retain the tip.
    # This monotone transverse mapping avoids unioning nearly coincident
    # copies of the whole bowl.
    u = vertices[:, 0]
    outer_half = np.where(u < 8, 11.6 + np.sqrt(np.maximum(0, 64 - (u - 8) ** 2)),
                          np.where(u > 54, 11.6 + np.sqrt(np.maximum(0, 64 - (u - 54) ** 2)), 19.6))
    inside_distance = outer_half - vertices[:, 1]
    inside_distance[inside_distance < .0001] = 0
    weight = (smoothstep(vertices[:, 0] / 4)
              * smoothstep((40 - vertices[:, 0]) / 6)
              * smoothstep(vertices[:, 1] / 8)
              * smoothstep((14 - vertices[:, 2]) / 4)
              * smoothstep(vertices[:, 2] / 2.4)
              * smoothstep(inside_distance / 2.4))
    vertices[:, 1] -= C['positive_wall_reinforcement_mm'] * weight
    shifted = solid(trimesh.Trimesh(vertices, np.asarray(q.tri_verts), process=False))
    return shifted


def shoulders():
    p = base.P
    h = base.C['overflow']['width'] / 2
    plan = base.p11.rounded(box(p['stop_u0'], h - p['stop_root_depth'],
                                p['stop_u1'], h + C['stop_projection_mm']),
                            p['stop_corner_radius']).simplify(.001, preserve_topology=True)
    height = C['stop_vertical_height_mm']
    chamfer = C['stop_top_chamfer_mm']
    top = plan.buffer(-chamfer, quad_segs=12)
    foot = np.c_[np.asarray(plan.exterior.coords)[:-1], np.zeros(len(plan.exterior.coords) - 1)]
    edge = foot.copy()
    edge[:, 2] = height
    crown = np.c_[np.asarray(top.exterior.coords)[:-1],
                  np.full(len(top.exterior.coords) - 1, height + chamfer)]
    one = solid(trimesh.convex.convex_hull(np.vstack([foot, edge, crown])))
    return [one, one.mirror([0, 1, 0])]


def components():
    # P11 helpers construct both sides; P12's one-sided wrappers are not used.
    rigid = reinforced_source() - base.p11.relief_volume('overflow')
    for shoulder in shoulders():
        rigid = rigid + shoulder
    springs = base.p11.leaves('overflow')
    return rigid, springs


def receiver_body():
    body = solid(read(P12 / '../redesign-p8/exports/body.stl'))
    cy = base.C['overflow']['center_y']
    body = body - cube([55.4, cy - 8.1, 7.8], [63.4, cy + 8.1, 21])
    # The daily interface remains the P12 receiver/P14 moving-part interface.
    for i, center in enumerate([21.5 + i * 33.5 for i in range(7)]):
        depth = base.R['interior_window_depth'] if i < 6 else base.P['pocket_depth']
        body = body - base.pose(base.stop_cuts('daily') + base.window('daily', depth), 'daily', center)
    for u in [0, base.R['overflow_sample_length'] - base.R['overflow_brace_width']]:
        body = body + cube([u, cy - 21, 0],
                           [u + base.R['overflow_brace_width'], cy + 21, base.R['overflow_brace_height']])
    f = base.C['overflow']
    edge = f['width'] / 2 + f['clearance']
    old_edge = f['width'] / 2 + .4
    ramp_start, ramp_end = C['liner_entry_ramp_start_u'], C['liner_entry_ramp_end_u']
    inner = [(0, old_edge), (ramp_start, old_edge)]
    for t in np.linspace(0, 1, 33)[1:]:
        inner.append((ramp_start + (ramp_end - ramp_start) * t,
                      old_edge + (edge - old_edge) * float(smoothstep(t))))
    plan = Polygon(inner + [(C['liner_end_u'], edge),
                            (C['liner_end_u'], old_edge + C['liner_root_overlap_mm']),
                            (0, old_edge + C['liner_root_overlap_mm'])])
    liner = base.extrude(plan, -f['seat_z'], C['liner_top_global_z'])
    body = body + base.pose(liner + liner.mirror([0, 1, 0]), 'overflow')
    window = base.window('overflow', base.P['pocket_depth'])
    cuts = base.stop_cuts('overflow') + window + window.mirror([0, 1, 0])
    return body - base.pose(cuts, 'overflow')


def required_contact(case, leaf, travel=0., side=0., lift=0.):
    return p14.required_contact_deflection('overflow', case, leaf, travel, side, lift)


def save(a, name):
    m = mesh(a)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    assert len(m.split()) == 1, name
    m.export(ROOT / 'exports' / (name + '.stl'))
    return m


def main():
    (ROOT / 'exports').mkdir(exist_ok=True)
    (ROOT / 'validation').mkdir(exist_ok=True)
    full_body = receiver_body()
    save(full_body, 'body_REFERENCE_NOT_FOR_CURRENT_PRINT')
    case = base.unpose(full_body, 'overflow') ^ cube([0, -26, -base.C['overflow']['seat_z']],
                                                   [38, 26, 19 - base.C['overflow']['seat_z']])
    save(case, 'overflow_receiver_PLA_FOR_LATER')
    rigid, springs = components()
    save(rigid, 'overflow_rigid_INSPECTION')
    # The isolated pair has two disconnected leaves by design; it is not exported as a print part.
    full = rigid + springs
    save(full, 'overflow_full_PETG_INSPECTION')
    sample = full ^ cube([-.1, -30, -.1], [C['sample_length_mm'], 30, C['sample_height_mm']])
    save(sample, 'overflow_bilateral_slider_PETG')
    d0 = required_contact(case, springs)
    d1 = base.required_deflection('overflow', False)
    save(rigid + base.flex(springs, d0 + .005, 'overflow'), 'overflow_closed_FULL_INSPECTION')
    inputs = [P14 / 'build.py', P14 / 'config.json', P14 / 'manifest.json',
              P14 / 'exports/daily_closed_FULL_INSPECTION.stl',
              P12 / 'build.py', P12 / 'config.json', P12 / 'manifest.json',
              P12 / 'exports/overflow_receiver_PLA.stl',
              P12 / '../redesign-p8/exports/body.stl', P12 / '../redesign-p8/exports/lid.stl',
              P12 / '../redesign-p11/build.py', P12 / '../redesign-p10/exports/overflow_bowl.stl',
              P12 / '../redesign-p10/exports/closure.stl']
    manifest = {'prototype': C['prototype'], 'printed': False, 'daily_geometry_changed': False,
                'spring_count': 2, 'PETG_print_now': ['overflow_bilateral_slider_PETG'],
                'PLA_print_later': ['overflow_receiver_PLA_FOR_LATER'],
                'states': {'closed_contact_bend_mm': d0, 'sliding_prescribed_bend_mm': d1},
                'source_sha256': {n: sha(ROOT / n) for n in ['config.json', 'build.py']},
                'input_sha256': {str(p.resolve()): sha(p) for p in inputs},
                'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps(manifest['states']), flush=True)


if __name__ == '__main__':
    main()
