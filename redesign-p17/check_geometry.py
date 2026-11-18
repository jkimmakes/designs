"""Measure the actual exported mating surfaces, including a negative control."""
import json
from pathlib import Path
import sys

import numpy as np
import trimesh
from shapely.geometry import Polygon

from build import (ROOT, PROJECT, C, CENTERS, prior, solid, cube, read, sha,
                   PROFILE_U, PROFILE_WIDTH)

sys.path.insert(0, str(PROJECT / 'redesign-p8'))
from axis_rays import AxisRays


def difference(a, b):
    return abs((a - b).volume()) + abs((b - a).volume())


def main():
    manifest = json.loads((ROOT / 'manifest.json').read_text())
    for name, digest in manifest['inputs_sha256'].items():
        assert sha(name) == digest, name
    for name, digest in manifest['exports_sha256'].items():
        p = ROOT / 'exports' / name
        m = read(p)
        assert sha(p) == digest and m.is_watertight and m.is_winding_consistent and m.volume > 0, name
        assert len(m.split()) == 1, name
    report = {'status': 'running', 'physical_testing': 'NOT RUN',
              'scope': 'Full-size surface review, no print job created.', 'checks': {}}

    def record(name, values):
        report['checks'][name] = values
        (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')
        print(name + ': pass', flush=True)

    bm = read(ROOT / 'exports/body_PLA_REVIEW.stl')
    oldm = read(PROJECT / 'redesign-p15/exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl')
    body, old = solid(bm), solid(oldm)
    daym = read(ROOT / 'exports/daily_seated_REVIEW.stl')
    day = solid(daym)
    overflow = solid(read(ROOT / 'exports/overflow_seated_REVIEW.stl'))
    lid = solid(read(PROJECT / 'redesign-p8/exports/lid.stl'))
    assert np.allclose(bm.bounds, oldm.bounds, atol=.00002)
    copies = [
        ('daily_scoop_PETG_REVIEW.stl', 'redesign-p14/exports/daily_full_PETG_INSPECTION.stl'),
        ('daily_seated_REVIEW.stl', 'redesign-p14/exports/daily_closed_FULL_INSPECTION.stl'),
        ('overflow_drawer_PETG_REVIEW.stl', 'redesign-p15/exports/overflow_full_PETG_INSPECTION.stl'),
        ('overflow_seated_REVIEW.stl', 'redesign-p15/exports/overflow_closed_FULL_INSPECTION.stl'),
    ]
    for dest, source in copies:
        assert sha(ROOT / 'exports' / dest) == sha(PROJECT / source)
    # All surfaces containing daily spring pockets/rigid stops are below
    # this datum. The overflow bay is outside the modified body region.
    hardware = cube([0, 0, -1], [244, 40, C['retention_preserve_below_z_mm'] - .0001])
    retention_difference = difference(body ^ hardware, old ^ hardware)
    overflow_region = cube([-1, 127, -1], [65, 181, 50])
    overflow_difference = difference(body ^ overflow_region, old ^ overflow_region)
    assert retention_difference < .002 and overflow_difference < .002
    record('preserved_shapes_and_retention', {
        'moving_parts_and_seated_inspection_meshes_bitwise_unchanged': True,
        'body_bounds_unchanged': True,
        'daily_lower_receiver_difference_mm3': retention_difference,
        'overflow_receiver_region_difference_mm3': overflow_difference})

    overlaps = []
    for center in CENTERS:
        part = prior.base.pose(day, 'daily', center)
        overlaps.append(abs((part ^ body).volume()))
        assert abs((part ^ lid).volume()) < 1e-5
    ov_pose = prior.base.pose(overflow, 'overflow')
    ov_overlap = abs((ov_pose ^ body).volume())
    assert max(overlaps) < 1e-5 and ov_overlap < 1e-5
    assert abs((body ^ lid).volume()) < 1e-5 and abs((ov_pose ^ lid).volume()) < 1e-5
    record('closed_assembly', {'seven_daily_body_overlaps_mm3': overlaps,
                              'overflow_body_overlap_mm3': ov_overlap, 'lid_clear': True})

    br = AxisRays(bm, 2, (-1, 50))
    oldr = AxisRays(oldm, 2, (-1, 50))
    # Use the actual nose cross-section at U=88, not the construction
    # function used for the new ramp. U is the daily drawer length axis.
    dr = AxisRays(daym, 2, (-1, 40))
    handoff_errors, old_handoff_errors = [], []
    for center in CENTERS:
        for dx in np.linspace(-11.7, 11.7, 81):
            z = dr.levels(C['scoop_length_mm'], -dx)[-1] + 6.3
            x, y = center + dx, C['scoop_length_mm'] + C['handoff_seam_mm'] + .00005
            new = br.levels(x, y)[-1]
            previous = oldr.levels(x, y)[-1]
            handoff_errors.append(abs(new - z))
            old_handoff_errors.append(abs(previous - z))
    assert max(handoff_errors) < .035, max(handoff_errors)
    assert max(old_handoff_errors) > 10
    record('entry_surface_heights', {'samples': len(handoff_errors),
        'new_maximum_height_step_mm': max(handoff_errors),
        'previous_maximum_height_step_mm': max(old_handoff_errors),
        'longitudinal_sliding_seam_mm': C['handoff_seam_mm'],
        'note': 'Height continuity across a running seam; original rounded nose is retained.'})

    # Independent cross-sections of the actual scoop mesh give its outer
    # rim edge and crown, including the original faceted roundovers.
    side_errors, crown_errors, old_crown_errors = [], [], []
    for u in [40.1, 45, 50, 58, 65, 68, 72, 75, 78, 81, 83, 85, 86, 87, 87.2]:
        section = trimesh.intersections.mesh_plane(daym, [1, 0, 0], [u, 0, 0]).reshape(-1, 3)
        width = float(section[:, 1].max())
        rim_z = float(section[section[:, 1] > width - .00005, 2].max()) + 6.3
        crown_z = float(section[:, 2].max()) + 6.3
        for i, center in enumerate(CENTERS):
            for sign in [-1, 1]:
                # A 0.0001 mm inset avoids a tangent ray on a vertical face
                # and samples the rising fixed roundover just above it.
                x = center + sign * (width + C['scoop_side_clearance_mm'] + .0001)
                z = br.levels(x, u)[-1]
                side_errors.append(abs(z - rim_z))
            if i < len(CENTERS) - 1:
                x = (center + CENTERS[i + 1]) / 2
                crown_errors.append(abs(br.levels(x, u)[-1] - crown_z))
                old_crown_errors.append(abs(oldr.levels(x, u)[-1] - crown_z))
    assert max(side_errors) < .13, max(side_errors)
    assert max(crown_errors) < .065, max(crown_errors)
    assert max(old_crown_errors) > 10
    record('side_rims', {'edge_samples': len(side_errors), 'crown_samples': len(crown_errors),
        'maximum_edge_height_residual_mm': max(side_errors),
        'maximum_crown_height_residual_mm': max(crown_errors),
        'previous_maximum_crown_mismatch_mm': max(old_crown_errors),
        'side_running_seam_mm': C['scoop_side_clearance_mm'],
        'scope': 'Bowl/taper region; the rounded front grips retain their required swept withdrawal clearance.'})

    # The overflow's finished face was already at the correct outside
    # datum. Verify its full top, rebate, inner cove and outer face against
    # the actual complete body, rather than a height-truncated test piece.
    ovm = read(ROOT / 'exports/overflow_seated_REVIEW.stl')
    ovm.apply_translation([0, C['overflow_center_y_mm'], C['overflow_seat_z_mm']])
    wall_rays, body_rays = AxisRays(ovm, 0, (-1, 15)), AxisRays(bm, 0, (-1, 15))
    outer_errors, inner_errors = [], []
    for yd, yb in [(134.2501, 133.9), (173.7499, 174.1)]:
        for z in np.r_[np.linspace(24, 31.8, 40), np.linspace(32.2, 34.9, 15)]:
            a, b = wall_rays.levels(yd, z), body_rays.levels(yb, z)
            assert len(a) == len(b) == 2, (yd, z, a, b)
            outer_errors.append(abs(a[0] - b[0]))
            inner_errors.append(abs(a[1] - b[1]))
    assert max(outer_errors) < .0001 and max(inner_errors) < .035
    sample = read(ROOT / 'exports/overflow_surround_FULL_HEIGHT_REVIEW.stl')
    assert abs(ovm.bounds[1, 2] - 35) < .00001 and abs(sample.bounds[1, 2] - 35) < .00001
    record('full_height_flush_overflow', {'outer_face_max_residual_mm': max(outer_errors),
        'inner_cove_max_residual_mm': max(inner_errors),
        'drawer_and_surround_top_mm': 35,
        'lateral_sliding_seam_each_side_mm': C['overflow_seam_each_side_mm'],
        'earlier_short_sample_surround_was_taller_by_mm': 19 - (12 + 3.4)})

    # A conservative swept envelope certifies all outward translations,
    # rather than sampling many poses of a densely tessellated body.
    # Above the front hardware the whole scoop stays within its widest
    # ordinary wall. After U=40 its section width only decreases, so the
    # seated section at a fixed Y bounds every later outward position.
    added = body - old
    moving = solid(read(ROOT / 'exports/daily_scoop_PETG_REVIEW.stl'))
    split, datum = C['retention_preserve_until_y_mm'], C['retention_preserve_below_z_mm']
    eps = .0001
    widths = np.asarray(PROFILE_WIDTH)
    indices = PROFILE_U >= split
    assert np.all(np.diff(widths[indices]) <= .00001)
    stations = np.r_[split, PROFILE_U[PROFILE_U > split]]
    half = np.interp(stations, PROFILE_U, widths) + eps
    outline = Polygon([*zip(stations, -half), *zip(stations[::-1], half[::-1])])
    local_envelope = prior.base.extrude(outline, -.31, 65)
    rear_actual = moving ^ cube([split, -30, -.1], [89, 30, 40])
    outside_envelope = abs((rear_actual - local_envelope).volume())
    assert outside_envelope < 1e-5, outside_envelope
    front_actual = moving ^ cube([-1, -30, datum - 6.3], [89, 30, 40])
    bounds = np.asarray(front_actual.bounding_box()).reshape(2, 3)
    upper_half = max(abs(bounds[0, 1]), abs(bounds[1, 1])) + eps
    assert upper_half < 14.801
    assert abs((added ^ cube([-1, -1, -1], [245, split, datum - eps])).volume()) < 1e-5
    assert abs((added ^ cube([-1, split, -1], [245, 115, 6 - eps])).volume()) < 1e-5
    assert abs((added ^ cube([-1, 114 + eps, -1], [245, 205, 60])).volume()) < 1e-5
    envelopes = []
    for center in [CENTERS[0], CENTERS[len(CENTERS) // 2], CENTERS[-1]]:
        front = cube([center - upper_half, 0, datum], [center + upper_half, split, 60])
        swept = front + prior.base.pose(local_envelope, 'daily', center)
        overlap = abs((swept ^ added).volume())
        gap = float(swept.min_gap(added, 10))
        # The 0.3 mm design gap is measured across the bay. At the rounded
        # plan corner a diagonal shortest distance is smaller; this swept
        # prism also includes empty volume above the actual low nose.
        # Require positive geometric clearance with a numerical reserve,
        # and report the measured bound rather than calling it 0.3 mm.
        assert overlap < 1e-5 and gap > .10, (center, overlap, gap)
        envelopes.append({'center_mm': center, 'overlap_mm3': overlap, 'minimum_gap_mm': gap})
    record('withdrawal_past_new_fixed_surfaces', {
        'range_mm': [0, 89], 'method': 'Conservative monotone-width swept envelope',
        'actual_rear_part_outside_envelope_mm3': outside_envelope,
        'actual_front_upper_halfwidth_mm': upper_half - eps,
        'rear_width_nonincreasing': True, 'envelopes': envelopes,
        'scope': 'Continuous centered rigid withdrawal relative to added surfaces; original retention geometry is unchanged.'})
    report['status'] = 'pass'
    report['limitations'] = [
        'Running seams remain; this is not a seamless seal or a monolithic part.',
        'Original rim and nose roundovers remain; height matching does not eliminate the narrow rounded seam valley.',
        'Physical pill sweeping, printer tolerance and visual finish need review/testing.',
        'No slicing, G-code, upload or print was performed for this revision.']
    report['source_sha256'] = {p.name: sha(p) for p in [ROOT / 'build.py', ROOT / 'config.json', ROOT / 'check_geometry.py']}
    (ROOT / 'validation/geometry.json').write_text(json.dumps(report, indent=2) + '\n')


if __name__ == '__main__':
    main()
