"""Validate the opposed overflow catches and the matching future PLA receiver."""
import sys
import json
from pathlib import Path
import numpy as np
import trimesh
from build import (ROOT, C, P12, P14, base, read, solid, cube, components,
                   reinforced_source, shoulders, required_contact, sha)

sys.path.insert(0, str(P12 / '../redesign-p8'))
from axis_rays import AxisRays
from check_revision import motion_certificate


def travel(part, case, vector):
    def hit(t):
        return abs((part.translate((np.asarray(vector) * t).tolist()) ^ case).volume()) > 1e-5
    hi = next(i * .025 for i in range(1, 161) if hit(i * .025))
    lo = hi - .025
    for _ in range(22):
        mid = (lo + hi) / 2
        if hit(mid): hi = mid
        else: lo = mid
    return hi


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for name, digest in manifest['source_sha256'].items(): assert sha(ROOT / name) == digest
    for name, digest in manifest['input_sha256'].items(): assert sha(Path(name)) == digest
    for name, digest in manifest['exports_sha256'].items():
        m = read(ROOT / 'exports' / name)
        assert sha(ROOT / 'exports' / name) == digest
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
        assert len(m.split()) == 1
    report = {'status': 'running', 'printed': False,
              'scope': 'One opposed-spring overflow sample in PETG now; matching PLA receiver later. Imposed deflection only; printed force, fit and durability remain untested.',
              'daily_changed': False, 'checks': {}}
    def record(name, values):
        report['checks'][name] = values
        (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')
        print(name + ': pass', flush=True)
    body = solid(read(ROOT / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    case_mesh = read(ROOT / 'exports/overflow_receiver_PLA_FOR_LATER.stl')
    case = solid(case_mesh)
    lid = solid(read(P12 / '../redesign-p8/exports/lid.stl'))
    old_body = solid(read(P12 / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    region = cube([-1, -1, -1], [250, 114, 60])
    old_days, new_days = old_body ^ region, body ^ region
    daily_difference = abs((old_days - new_days).volume()) + abs((new_days - old_days).volume())
    assert daily_difference < .001
    daily = solid(read(P14 / 'exports/daily_closed_FULL_INSPECTION.stl'))
    for center in [21.5 + i * 33.5 for i in range(7)]:
        assert abs((base.pose(daily, 'daily', center) ^ body).volume()) < 1e-5
        assert abs((base.pose(daily, 'daily', center) ^ lid).volume()) < 1e-5
    assert np.allclose(read(ROOT / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl').bounds,
                       read(P12 / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl').bounds, atol=.00002)
    record('daily_and_envelope_preserved', {'daily_receiver_region_difference_mm3': daily_difference,
                                           'all_seven_P14_daily_closed_poses_clear': True,
                                           'body_bounds_unchanged': True})
    rigid, pair = components()
    source = reinforced_source()
    old_source = base.source('overflow')
    assert np.allclose(np.asarray(source.bounding_box()), np.asarray(old_source.bounding_box()), atol=.00002)
    tip = cube([41, -40, -1], [70, 40, 40])
    assert abs(((source ^ tip) - (old_source ^ tip)).volume()) + abs(((old_source ^ tip) - (source ^ tip)).volume()) < .0001
    h = base.C['overflow']['width'] / 2
    cavity = cube([3, -h + 2.4, 2.4], [39, h - 2.4, 30]) - source
    relief = base.p11.relief_volume('overflow')
    walls = []
    leaves = []
    for sign in [-1, 1]:
        half = cube([-1, -40 if sign < 0 else 0, -1], [50, 0 if sign < 0 else 40, 40])
        gap = float((source ^ (relief ^ half)).min_gap(cavity, 10))
        assert gap >= 2.4, gap
        walls.append(gap)
        leaves.append(pair ^ half)
    assert abs((leaves[0].mirror([0, 1, 0]) - leaves[1]).volume()) < 1e-5
    record('sturdy_opposed_springs', {'spring_count': 2, 'root_thickness_mm': base.P['leaf_root_thickness'],
        'tip_thickness_mm': base.P['leaf_tip_thickness'], 'inner_pill_wall_separations_mm': walls,
        'tip_after_U41_unchanged': True, 'source_added_volume_mm3': source.volume() - old_source.volume()})
    # The short receiver is a true crop of the new full body, with broad
    # blind pockets and a 45-degree roof on both sides.
    station = (base.P['pocket_u0'] + base.P['pocket_u1']) / 2 + base.C['overflow']['retention_offset_u']
    levels = AxisRays(case_mesh, 1, (-40, 40)).levels(station, 3)
    assert len(levels) == 4, levels
    backing = [float(levels[1] - levels[0]), float(levels[3] - levels[2])]
    assert min(backing) >= 4.69
    edge = h + C['running_clearance_per_side_mm']
    crowns = []
    for sign in [-1, 1]:
        z = AxisRays(case_mesh, 2, (-10, 40)).levels(station, sign * (edge + .5))
        assert len(z) == 4, z
        crowns.append(float(z[-1] - z[-2]))
    assert min(crowns) >= 4.19
    record('receiver_frames', {'backing_behind_blind_pockets_mm': backing, 'window_crowns_mm': crowns,
                               'running_gap_each_side_mm': C['running_clearance_per_side_mm']})
    d0 = required_contact(case, pair)
    d1 = base.required_deflection('overflow', False)
    assert .28 < d0 < .38 and 1.39 < d1 < 1.43
    # Both springs remain engaged through the nominal lateral stop range.
    closed_by_side = []
    for y in [-.101, 0., .101]:
        values = [required_contact(case, leaf, side=y) for leaf in leaves]
        assert min(values) > .14 and max(values) < .55
        closed_by_side.append({'side_mm': y, 'negative_positive_bends_mm': values})
    stations = [0., .02, .05, .1, .25, .5, 1.]
    curves = [[required_contact(case, leaf, travel=t) for t in stations] for leaf in leaves]
    assert all(all(b > a + .003 for a, b in zip(curve, curve[1:])) for curve in curves)
    installed = rigid + base.flex(pair, d0 + .005, 'overflow')
    assert abs((base.pose(installed, 'overflow') ^ body).volume()) < 1e-5
    assert abs((base.pose(installed, 'overflow') ^ lid).volume()) < 1e-5
    free = base.flex(pair, d1, 'overflow') ^ cube([base.P['free_start_u'] - 4 + .2, -40, -1], [40, 40, 9])
    assert abs((free ^ rigid).volume()) < 1e-5
    free_gap = float(free.min_gap(rigid, 5))
    assert free_gap > .15
    r = rigid ^ cube([-.1, -30, -.1], [C['sample_length_mm'], 30, C['sample_height_mm']])
    vertical = travel(r, case, [0, 0, 1]) + travel(r, case, [0, 0, -1])
    # At Z=0 the top chamfer touches the capture roof. Measure lateral
    # clearance midway through the available vertical range instead.
    midway = r.translate([0, 0, -.1])
    lateral = travel(midway, case, [0, 1, 0]) + travel(midway, case, [0, -1, 0])
    assert .18 < vertical < .26 and .19 < lateral < .22
    record('seating_and_clearances', {'closed_bend_per_spring_mm': d0, 'lateral_envelope': closed_by_side,
        'outward_stations_mm': stations, 'negative_positive_required_bend_curves_mm': curves,
        'sliding_bend_mm': d1, 'free_leaf_gap_at_sliding_mm': free_gap,
        'total_vertical_rigid_travel_mm': vertical, 'total_front_lateral_rigid_travel_mm': lateral,
        'closed_body_lid_overlap_mm3': 0})
    # Continuous centered withdrawal, with an imposed spring bend, at a
    # height inside the tightened vertical range. Force is not simulated.
    start = d0 + C['motion_extra_deflection_mm']
    def displacement(t):
        if t <= 1: return start + (d1 - start) * t * t * (3 - 2 * t)
        if t <= 36: return d1
        if t < 38:
            q = (t - 36) / 2
            return d1 * (1 - q * q * (3 - 2 * q))
        return 0.
    def moving(part, t): return (part + base.flex(pair, displacement(t), 'overflow')).translate([-t, 0, -.1])
    remainder = r
    for shoulder in shoulders():
        vertices = np.asarray(shoulder.to_mesh().vert_properties)[:, :3] + [0, 0, -.1]
        swept = solid(trimesh.convex.convex_hull(np.vstack([vertices, vertices + [-.02, 0, 0]])))
        assert abs((swept ^ case).volume()) < 1e-5
        remainder = remainder - shoulder
    vertices = np.asarray(pair.to_mesh().vert_properties)[:, :3]
    scale = float(np.max(base.p11.deflection_scale(vertices[:, 0], 'overflow')))
    near = motion_certificate(remainder, case, lambda _, t: moving(remainder, t),
                              lambda dt: (1 + 1.5 * (d1 - start) * scale) * dt / 2, 0, .02)
    paths = []
    sample = solid(read(ROOT / 'exports/overflow_bilateral_slider_PETG.stl'))
    for a, b, k in [(.02, 1, 1 + 1.5 * (d1 - start) * scale), (1, 36, 1),
                    (36, 38, 1 + .75 * d1 * scale), (38, 43, 1)]:
        paths.append(motion_certificate(sample, case, lambda _, t: moving(r, t),
                                        lambda dt, k=k: k * dt / 2, a, b))
    for name in ['overflow_bilateral_slider_PETG', 'overflow_receiver_PLA_FOR_LATER']:
        m = read(ROOT / 'exports' / (name + '.stl'))
        bad = ((m.face_normals[:, 2] < -2 ** -.5 - .001)
               & (m.triangles[:, :, 2].min(axis=1) > m.bounds[0, 2] + .21))
        assert not bad.any(), (name, int(bad.sum()))
    record('motion_and_print_orientation', {'near_seat': near, 'withdrawal_paths': paths,
        'both_material_parts_support_free_at_model_orientation': True})
    report['status'] = 'pass'
    report['source_sha256'] = {n: sha(ROOT / n) for n in ['config.json', 'build.py', 'check_geometry.py', 'manifest.json']}
    (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__': main()
