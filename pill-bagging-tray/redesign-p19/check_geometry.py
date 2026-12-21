"""Check actual shelf flatness and preserve the validated P17 interfaces."""
import json
import sys

import numpy as np

from build import ROOT, PROJECT, P17, C, CENTERS, DIVIDERS, read, solid, cube, sha, source
sys.path.insert(0, str(PROJECT / 'redesign-p8'))
from axis_rays import AxisRays


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for name, digest in manifest['inputs_sha256'].items(): assert sha(name) == digest, name
    for name, digest in manifest['exports_sha256'].items():
        p = ROOT / 'exports' / name
        m = read(p)
        assert sha(p) == digest and m.is_watertight and m.is_winding_consistent and m.volume > 0
        assert len(m.split()) == 1
        if name != 'body_PLA_REVIEW.stl': assert sha(p) == sha(P17 / 'exports' / name)
    report = {'status': 'running', 'physical_testing': 'NOT RUN', 'checks': {}}
    def record(name, values):
        report['checks'][name] = values
        (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')
        print(name + ': pass', flush=True)

    bm = read(ROOT / 'exports/body_PLA_REVIEW.stl')
    oldm = read(P17 / 'exports/body_PLA_REVIEW.stl')
    body, old = solid(bm), solid(oldm)
    assert np.allclose(bm.bounds, oldm.bounds, atol=.00002)
    d = C['flat_dividers']
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    end = C['guide_end_y_mm']
    boxes = cube([C['side_wall_mm'] - .01, start - .01, d['root_bottom_z_mm'] - .01],
                 [C['body_width_mm'] - C['side_wall_mm'] + .01, end + .01, d['top_z_mm'] + .01])
    root = cube([C['side_wall_mm'] + .01, start + .01, 7],
                [C['body_width_mm'] - C['side_wall_mm'] - .01, end - .01, 7.1])
    gap = abs((root - old).volume())
    assert gap < .0001
    roots = [gap]
    removed = abs((old - body).volume())
    removed_outside = abs(((old - body) - boxes).volume())
    outside = abs(((body - old) - boxes).volume())
    assert removed_outside < .001 and outside < .001, (removed_outside, outside)
    assert len(DIVIDERS) == 6
    record('only_divider_and_ramp_banks_changed', {
        'removed_material_mm3': removed, 'added_material_outside_divider_region_mm3': outside,
        'removed_material_outside_guide_region_mm3': removed_outside,
        'buried_root_missing_volume_mm3': roots,
        'body_bounds_and_copied_moving_parts_unchanged': True})

    rays = AxisRays(bm, 2, (-1, 50))
    old_rays = AxisRays(oldm, 2, (-1, 50))
    previous = AxisRays(read(PROJECT / 'redesign-p18/exports/body_PLA_REVIEW.stl'), 2, (-1, 50))
    heights, old_heights = [], []
    ys = [89.5, 92, 96, 100, 104, 108, 112, 113.9, 114]
    for x in DIVIDERS:
        for y in ys:
            old_heights.append(float(previous.levels(x, y)[-1]))
            for dx in [-2, 0, 2]: heights.append(float(rays.levels(x + dx, y)[-1]))
    residual = max(abs(z - d['top_z_mm']) for z in heights)
    assert residual < .002 and max(heights) - min(heights) < .002
    old_range = max(old_heights) - min(old_heights)
    assert old_range > 5, old_range
    record('flat_tops_without_a_longitudinal_valley', {
        'samples': len(heights), 'top_z_mm': d['top_z_mm'],
        'maximum_height_error_mm': residual,
        'top_height_range_mm': max(heights) - min(heights),
        'previous_P18_height_range_mm': old_range,
        'deck_joint_sampled_at_Y_mm': end,
        'flat_top_width_mm': d['width_mm']})

    # Across each ramp, height must only rise toward a divider. This
    # catches the narrow low gutters present in the earlier nose-matched
    # ramp surface, independently of longitudinal divider flatness.
    largest_drop, old_gutter = 0., 0.
    edge = (C['pitch_mm'] - d['width_mm']) / 2
    for center in CENTERS:
        for y in [90, 98, 106]:
            for sign in [-1, 1]:
                values = [float(rays.levels(center + sign * dx, y)[-1])
                          for dx in np.linspace(0, edge, 65)]
                largest_drop = max(largest_drop, float(max(0, -np.min(np.diff(values)))))
                assert min(values) >= values[0] - .003
                previous_values = [float(previous.levels(center + sign * dx, y)[-1])
                                   for dx in np.linspace(0, edge, 65)]
                old_gutter = max(old_gutter, previous_values[0] - min(previous_values))
    assert largest_drop < .003 and old_gutter > .5, (largest_drop, old_gutter)
    record('no_side_gutters', {'largest_sampled_outward_height_drop_mm': largest_drop,
                              'previous_P18_gutter_depth_mm': old_gutter})

    core_errors = []
    for center in CENTERS:
        for dx in np.linspace(-9.4, 9.4, 41):
            a = rays.levels(center + dx, start + .0001)[-1]
            b = old_rays.levels(center + dx, start + .0001)[-1]
            core_errors.append(abs(a - b))
    assert max(core_errors) < .01
    record('flat_pill_handoff_preserved', {'maximum_core_height_change_mm': max(core_errors)})

    previous_manifest = json.loads((P17 / 'manifest.json').read_text())
    previous_checks = json.loads((P17 / 'validation/geometry.json').read_text())
    assert previous_checks['status'] == 'pass'
    assert sha(P17 / 'exports/body_PLA_REVIEW.stl') == previous_manifest['exports_sha256']['body_PLA_REVIEW.stl']
    day = solid(read(ROOT / 'exports/daily_seated_REVIEW.stl'))
    ov = solid(read(ROOT / 'exports/overflow_seated_REVIEW.stl'))
    lid = solid(read(PROJECT / 'redesign-p8/exports/lid.stl'))
    pose = source.prior.base.pose
    overlaps = [abs((pose(day, 'daily', x) ^ body).volume()) for x in CENTERS]
    overflow_overlap = abs((pose(ov, 'overflow') ^ body).volume())
    lid_overlap = abs((lid ^ body).volume())
    assert max(overlaps) < 1e-5 and overflow_overlap < 1e-5 and lid_overlap < 1e-5
    maximum_scoop_y = float(read(ROOT / 'exports/daily_scoop_PETG_REVIEW.stl').bounds[1, 0])
    minimum_new_y = float(np.asarray(boxes.bounding_box()).reshape(2, 3)[0, 1])
    assert minimum_new_y - maximum_scoop_y > .28
    assert C['pitch_mm'] - d['width_mm'] >= 27.5
    record('fit_lid_and_complete_outward_sweep', {
        'daily_closed_overlap_mm3': overlaps, 'overflow_overlap_mm3': overflow_overlap,
        'body_lid_overlap_mm3': lid_overlap,
        'minimum_Y_separation_from_complete_outward_sweep_mm': minimum_new_y - maximum_scoop_y,
        'clear_lane_width_between_bases_mm': C['pitch_mm'] - d['width_mm'],
        'P17_interface_and_withdrawal_checks_preserved': True})
    report['status'] = 'pass'
    report['scope'] = 'CAD review only. Flatness, supported roots and clearances; no physical print or pill-flow test.'
    report['source_sha256'] = {n: sha(ROOT / n) for n in ['build.py', 'config.json', 'check_geometry.py']}
    (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__': main()
