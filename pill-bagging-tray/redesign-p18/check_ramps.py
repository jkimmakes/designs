"""Check that this revision only adds six supported ramp separators."""
import json
import sys

import numpy as np

from build import ROOT, P17, C, CENTERS, DIVIDERS, read, solid, cube, sha
sys.path.insert(0, str(ROOT.parent / 'redesign-p8'))
from axis_rays import AxisRays


def main():
    previous = solid(read(P17 / 'exports/body_PLA_REVIEW.stl'))
    mesh = read(ROOT / 'exports/body_PLA_REVIEW.stl')
    body = solid(mesh)
    removed = abs((previous - body).volume())
    assert removed < .001, removed
    r = C['ramp_dividers']
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    end = C['guide_end_y_mm']
    half = r['base_width_mm'] / 2
    allowed = None
    roots = []
    for x in DIVIDERS:
        region = cube([x - half - .01, start - .01, 7 - .01],
                      [x + half + .01, end + .01, 31])
        allowed = region if allowed is None else allowed + region
        root = cube([x - half, start + .01, 7], [x + half, end - .01, 7.1])
        missing = abs((root - previous).volume())
        assert missing < .0001, missing
        roots.append(missing)
    addition = body - previous
    outside = abs((addition - allowed).volume())
    assert outside < .001, outside
    assert len(DIVIDERS) == len(CENTERS) - 1 == 6
    lane = C['pitch_mm'] - r['base_width_mm']
    assert lane >= 27.5 and lane >= 25 + 2
    new_rays = AxisRays(mesh, 2, (-1, 50))
    old_rays = AxisRays(read(P17 / 'exports/body_PLA_REVIEW.stl'), 2, (-1, 50))
    heights = []
    for x in DIVIDERS:
        values = []
        for y in [94, 98, 102, 106]:
            rise = float(new_rays.levels(x, y)[-1] - old_rays.levels(x, y)[-1])
            assert 4.94 < rise < 5.01, (x, y, rise)
            values.append(rise)
        heights.append(values)
    # The raised sections start behind the removable tips. No material
    # was added to a moving part or in its seated/sliding envelope.
    front = cube([-1, -1, -1], [245, start - .001, 50])
    front_change = abs((addition ^ front).volume())
    assert front_change < .001
    report = {'status': 'pass', 'divider_count': len(DIVIDERS),
              'removed_material_mm3': removed, 'addition_outside_ramp_dividers_mm3': outside,
              'root_volume_outside_existing_solid_mm3': roots,
              'measured_rises_above_P17_ramp_mm': heights,
              'base_width_mm': r['base_width_mm'], 'flat_top_width_mm': r['top_width_mm'],
              'clear_width_between_bases_mm': lane,
              'added_material_in_front_of_handoff_mm3': front_change,
              'notes': ['Only six integrated dividers were added.',
                        'Rounded shoulders and longitudinal blends grow from the solid ramp.',
                        'The existing full-body support strategy is unchanged; the new ribs have buried roots.',
                        'Physical sweeping remains untested. No print job was created.'],
              'source_sha256': {'check_ramps.py': sha(ROOT / 'check_ramps.py')}}
    (ROOT / 'validation/ramp-dividers.json').write_text(json.dumps(report, indent=2) + '\n')
    print('six raised dividers, supported roots, lane width and unchanged surrounding body: pass', flush=True)


if __name__ == '__main__':
    main()
