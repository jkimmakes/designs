"""Check that P14 takes up axial slack in the unchanged P12 receivers."""
import sys
import json
from pathlib import Path
import numpy as np
import trimesh
from build import (ROOT, C, P12, base, read, solid, cube, sha,
                   components, required_contact_deflection)

sys.path.insert(0, str(P12 / '../redesign-p8'))
from check_revision import motion_certificate


def old_dead_travel(sample, case):
    def overlap(t):
        return abs((sample.translate([-t, 0, 0]) ^ case).volume()) > 1e-5
    hi = next(i * .025 for i in range(1, 161) if overlap(i * .025))
    lo = hi - .025
    for _ in range(24):
        mid = (lo + hi) / 2
        if overlap(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for n, digest in manifest['source_sha256'].items():
        assert sha(ROOT / n) == digest
    for n, digest in manifest['input_sha256'].items():
        assert sha(Path(n)) == digest
    for n, digest in manifest['exports_sha256'].items():
        m = read(ROOT / 'exports' / n)
        assert sha(ROOT / 'exports' / n) == digest
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
        assert len(m.split()) == 1
    report = {'status': 'running', 'printed': False,
              'scope': 'Axial contact geometry and imposed spring motion. No contact-force, creep, fatigue or printed-tolerance prediction.',
              'receiver_geometry_changed': False, 'P13_guide_changes_included': False,
              'checks': {}}
    body = solid(read(P12 / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    lid = solid(read(P12 / '../redesign-p8/exports/lid.stl'))
    for family in ['daily', 'overflow']:
        f, p = base.C[family], base.P
        rigid, leaf = components(family)
        case = solid(read(P12 / 'exports' / f'{family}_receiver_PLA.stl'))
        old = solid(read(P12 / 'exports' / f'{family}_slider_PETG.stl'))
        old_rigid = solid(read(P12 / 'exports' / f'{family}_rigid_INSPECTION.stl'))
        rigid_difference = abs((rigid - old_rigid).volume()) + abs((old_rigid - rigid).volume())
        assert rigid_difference < .0001
        sample = solid(read(ROOT / 'exports' / f'{family}_slider_PETG.stl'))
        r = rigid ^ cube([-.1, -30, -.1], [39, 30, 12])
        assert abs((sample - (r + leaf)).volume()) + abs(((r + leaf) - sample).volume()) < .005
        old_slack = old_dead_travel(old, case)
        assert 1.5 < old_slack < 1.9
        side = C[family]['nominal_side_envelope_mm']
        travels = [0., .02, .05, .1, .25, .5, 1.]
        contacts = []
        min_engagement = 100.
        for y in [-side, 0., side]:
            curve = [required_contact_deflection(family, case, leaf, travel=t, side=y)
                     for t in travels]
            assert .15 < curve[0] < .9
            assert all(b > a + .003 for a, b in zip(curve, curve[1:])), curve
            contacts.append({'side_offset_mm': y, 'outward_travel_mm': travels,
                             'required_load_station_deflection_mm': curve})
            fitted = base.flex(leaf, curve[0] + .005, family).translate([0, y, 0])
            assert abs((fitted ^ case).volume()) < 1e-5
            vertices = np.asarray(fitted.to_mesh().vert_properties)[:, :3]
            engagement = -float(vertices[:, 1].min()) - f['width'] / 2 - f['clearance']
            min_engagement = min(min_engagement, engagement)
        assert min_engagement > .65
        # A witness slab of the unbent leading flank intersects the straight
        # wall at the greatest lateral separation. It remains within the
        # vertical part of that wall over the whole nominal seated Z range.
        front = p['pocket_u0'] + f['retention_offset_u']
        h = f['width'] / 2
        wall = cube([front - .1, -h - f['clearance'] - 1., 2.5],
                    [front, -h - f['clearance'] - .001, 4.])
        assert abs((wall - case).volume()) < 1e-5
        slab = leaf ^ cube([front - .1, -40, 2.8], [front, 0, 3.2])
        assert abs((slab.translate([0, side, 0]) ^ wall).volume()) > .001
        d0 = required_contact_deflection(family, case, leaf)
        d1 = base.required_deflection(family, False)
        assert 1.39 < d1 < 1.43
        closed_full = rigid + base.flex(leaf, d0 + .005, family)
        for center in ([21.5 + i * 33.5 for i in range(7)] if family == 'daily' else [None]):
            assert abs((base.pose(closed_full, family, center) ^ body).volume()) < 1e-5
            assert abs((base.pose(closed_full, family, center) ^ lid).volume()) < 1e-5
        free = base.flex(leaf, d1, family) ^ cube(
            [p['free_start_u'] + f['retention_offset_u'] + .2, -40, -1], [40, 40, 9])
        assert abs((free ^ rigid).volume()) < 1e-5
        free_gap = free.min_gap(rigid, 5)
        assert free_gap > .15
        # The route starts with 0.08 mm additional imposed inward bending,
        # opening a small clearance at the spring/case contact. This is an
        # existence check for a clear route, not a simulation of actuation.
        start = d0 + C['motion_extra_deflection_mm']
        def displacement(t):
            if t <= 1:
                return start + (d1 - start) * t * t * (3 - 2 * t)
            if t <= 36:
                return d1
            if t < 38:
                q = (t - 36) / 2
                return d1 * (1 - q * q * (3 - 2 * q))
            return 0.
        def moving(rigid_part, t):
            return (rigid_part + base.flex(leaf, displacement(t), family)).translate([-t, 0, 0])
        remainder = r
        for shoulder in base.shoulders(family):
            vertices = np.asarray(shoulder.to_mesh().vert_properties)[:, :3]
            swept = solid(trimesh.convex.convex_hull(np.vstack([vertices, vertices + [-.02, 0, 0]])))
            assert abs((swept ^ case).volume()) < 1e-5
            remainder = remainder - shoulder
        vertices = np.asarray(leaf.to_mesh().vert_properties)[:, :3]
        scale = float(np.max(base.p11.deflection_scale(vertices[:, 0], family)))
        near = motion_certificate(remainder, case, lambda _, t: moving(remainder, t),
                                  lambda dt: (1 + 1.5 * (d1 - start) * scale) * dt / 2, 0, .02)
        paths = []
        for a, b, k in [(.02, 1, 1 + 1.5 * (d1 - start) * scale),
                        (1, 36, 1), (36, 38, 1 + .75 * d1 * scale), (38, 43, 1)]:
            paths.append(motion_certificate(sample, case, lambda _, t: moving(r, t),
                                            lambda dt, k=k: k * dt / 2, a, b))
        m = read(ROOT / 'exports' / f'{family}_slider_PETG.stl')
        bad = ((m.face_normals[:, 2] < -2 ** -.5 - .001)
               & (m.triangles[:, :, 2].min(axis=1) > m.bounds[0, 2] + .21))
        assert not bad.any(), int(bad.sum())
        report['checks'][family] = {
            'old_free_axial_translation_mm': old_slack,
            'centered_closed_contact_deflection_mm': d0,
            'lateral_envelope_contact_checks': contacts,
            'outward_movement_requires_more_bending_at_all_tested_stations': True,
            'unstrained_front_flank_interference_witness': True,
            'minimum_sampled_closed_engagement_mm': min_engagement,
            'sliding_prescribed_deflection_mm': d1,
            'free_leaf_gap_at_sliding_mm': free_gap,
            'rigid_parts_and_stops_unchanged': True,
            'rigid_baseline_STL_rounding_difference_mm3': rigid_difference,
            'all_compatible_full_body_and_lid_closed_poses_overlap_mm3': 0,
            'near_seat_path': near, 'withdrawal_paths': paths,
            'downward_faces_steeper_than_45_degrees_above_first_layer': 0}
        (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')
        print(f'{family}: old axial slack {old_slack:.3f} mm; new centered seated bend {d0:.3f} mm; contact/path checks pass', flush=True)
    report['status'] = 'pass'
    report['source_sha256'] = {n: sha(ROOT / n) for n in ['config.json', 'build.py', 'check_geometry.py', 'manifest.json']}
    (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
