"""Check P13 fit changes against the unchanged P12 receiver meshes."""
import sys
import json
import numpy as np
from build import ROOT, C, P12, base, components, shoulders, guide_pads, mesh, sha

sys.path.insert(0, str(P12 / '../redesign-p8'))
from check_revision import motion_certificate


def free_travel(part, case, direction):
    def overlap(t):
        return abs((part.translate((np.asarray(direction) * t).tolist()) ^ case).volume()) > 1e-5
    hi = next((i * .025 for i in range(1, 161) if overlap(i * .025)), None)
    assert hi is not None
    lo = hi - .025
    for _ in range(22):
        mid = (lo + hi) / 2
        if overlap(mid):
            hi = mid
        else:
            lo = mid
    return hi


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for name, digest in manifest['source_sha256'].items():
        assert sha(ROOT / name) == digest
    for name, digest in manifest['input_sha256'].items():
        assert sha(base.Path(name)) == digest
    for name, digest in manifest['exports_sha256'].items():
        m = base.read(ROOT / 'exports' / name)
        assert sha(ROOT / 'exports' / name) == digest
        assert m.is_watertight and m.is_winding_consistent and m.volume > 0
        assert len(m.split()) == 1
    report = {'status': 'running', 'printed': False,
              'scope': 'Nominal fit, unchanged latch geometry, prescribed motion and print orientation. Physical wiggle and pull force remain untested.',
              'receiver_changed': False, 'checks': {}}
    body = base.solid(base.read(P12 / 'exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    lid = base.solid(base.read(P12 / '../redesign-p8/exports/lid.stl'))
    for family in ['daily', 'overflow']:
        rigid, leaf = components(family)
        crop = base.cube([-.1, -30, -.1], [39, 30, 12])
        r = rigid ^ crop
        sample = base.solid(base.read(ROOT / 'exports' / f'{family}_slider_PETG.stl'))
        assert abs((sample - (r + leaf)).volume()) + abs(((r + leaf) - sample).volume()) < .005
        case = base.solid(base.read(P12 / 'exports' / f'{family}_receiver_PLA.stl'))
        old = base.solid(base.read(P12 / 'exports' / f'{family}_slider_PETG.stl'))
        old_leaf = base.solid(base.read(P12 / 'exports' / f'{family}_spring_INSPECTION.stl'))
        assert abs((old_leaf - leaf).volume()) + abs((leaf - old_leaf).volume()) < .005
        seated = sample.translate([0, 0, C['closed_seat_z']])
        assert abs((seated ^ case).volume()) < 1e-5
        full_seated = (rigid + leaf).translate([0, 0, C['closed_seat_z']])
        assert abs((body ^ base.pose(full_seated, family)).volume()) < 1e-5
        assert abs((lid ^ base.pose(full_seated, family)).volume()) < 1e-5
        old_vertical = free_travel(old, case, [0, 0, 1]) + free_travel(old, case, [0, 0, -1])
        new_vertical = free_travel(seated, case, [0, 0, 1])
        assert .14 < new_vertical < .21
        assert old_vertical - new_vertical > .45
        # Guides lie ahead of the catch window, above the spring relief.
        pad = guide_pads(family)
        f = base.C[family]
        assert C[family]['guide_u1'] < base.P['pocket_u0'] + f['retention_offset_u']
        assert C['guide_bottom_z'] > base.P['relief_top'] + .5
        v = np.asarray(pad.to_mesh().vert_properties)[:, 1]
        guide_gap = f['width'] / 2 + f['clearance'] - float(v.max())
        assert abs(guide_gap - C['guide_running_gap_per_side']) < .002
        # Start withdrawal 0.08 mm above the bearing floor, within the
        # seated free travel just measured. Exact shoulder
        # sweeps handle the initial touching closed-position stop; the rest
        # of the path uses bounded-distance intervals, not discrete poses.
        z = C['closed_seat_z'] + .08
        d1 = base.required_deflection(family, False)
        def displacement(t):
            if t <= 1:
                return d1 * t * t * (3 - 2 * t)
            if t <= 36:
                return d1
            if t < 38:
                q = (t - 36) / 2
                return d1 * (1 - q * q * (3 - 2 * q))
            return 0.
        remainder = r
        for shoulder in shoulders(family):
            points = np.asarray(shoulder.to_mesh().vert_properties)[:, :3] + [0, 0, z]
            swept = base.solid(base.trimesh.convex.convex_hull(np.vstack([points, points + [-.02, 0, 0]])))
            assert abs((swept ^ case).volume()) < 1e-5
            remainder = remainder - shoulder
        points = np.asarray(leaf.to_mesh().vert_properties)[:, :3]
        maxscale = float(np.max(base.p11.deflection_scale(points[:, 0], family)))
        def moving(rigid_part, t):
            return (rigid_part + base.flex(leaf, displacement(t), family)).translate([-t, 0, z])
        near = motion_certificate(remainder, case, lambda _, t: moving(remainder, t),
                                  lambda dt: (1 + 1.5 * d1 * maxscale) * dt / 2, 0, .02)
        paths = []
        for a, b, k in [(.02, 1, 1 + 1.5 * d1 * maxscale), (1, 36, 1),
                        (36, 38, 1 + .75 * d1 * maxscale), (38, 43, 1)]:
            paths.append(motion_certificate(sample, case, lambda _, t: moving(r, t),
                                            lambda dt, k=k: k * dt / 2, a, b))
        m = base.read(ROOT / 'exports' / f'{family}_slider_PETG.stl')
        bottom = m.bounds[0, 2]
        unsupported = ((m.face_normals[:, 2] < -2 ** -.5 - .001)
                       & (m.triangles[:, :, 2].min(axis=1) > bottom + .21))
        assert not unsupported.any(), int(unsupported.sum())
        report['checks'][family] = {
            'old_total_vertical_translation_mm': old_vertical,
            'new_total_vertical_translation_mm': new_vertical,
            'rear_guide_gap_per_side_mm': guide_gap,
            'old_rear_running_gap_per_side_mm': f['clearance'],
            'retention_spring_and_bump_unchanged': True,
            'full_body_and_lid_overlap_mm3': 0,
            'near_seat_path': near, 'withdrawal_paths': paths,
            'downward_faces_steeper_than_45_degrees_above_first_layer': 0}
        print(f'{family}: vertical clearance {old_vertical:.3f} → {new_vertical:.3f} mm; rear guide gap {guide_gap:.3f} mm/side', flush=True)
        (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')
    report['status'] = 'pass'
    report['source_sha256'] = {name: sha(ROOT / name) for name in ['config.json', 'build.py', 'check_geometry.py', 'manifest.json']}
    (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
