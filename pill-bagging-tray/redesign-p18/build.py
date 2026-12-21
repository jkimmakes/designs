"""Six larger, rounded dividers confined to the down-ramp section."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import shutil
import sys

import numpy as np

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
P17 = PROJECT / 'redesign-p17'
sys.path.append(str(P17))
spec = importlib.util.spec_from_file_location('p18_previous', P17 / 'build.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
C = json.loads((ROOT / 'config.json').read_text())
for name in ['CENTERS', 'prior', 'solid', 'cube', 'read', 'PROFILE_U', 'PROFILE_WIDTH']:
    globals()[name] = getattr(source, name)
DIVIDERS = [(a + b) / 2 for a, b in zip(CENTERS[:-1], CENTERS[1:])]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rib():
    r = C['ramp_dividers']
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    end = C['guide_end_y_mm']
    xs = np.linspace(-r['base_width_mm'] / 2, r['base_width_mm'] / 2, 81)
    ys = np.linspace(start, end, math.ceil((end - start) / .2) + 1)
    shoulder = (r['base_width_mm'] - r['top_width_mm']) / 2
    q = np.clip((np.abs(xs) - r['top_width_mm'] / 2) / shoulder, 0, 1)
    cross = (1 + np.cos(math.pi * q)) / 2
    nose = source.base.rim_crown(C['scoop_length_mm'])
    zs = []
    for y in ys:
        floor = nose + (C['guide_end_z_mm'] - nose) * source.base.smooth((y - start) / (end - start))
        height = (r['height_mm'] * source.base.smooth((y - start) / r['front_blend_mm'])
                  * source.base.smooth((end - y) / r['rear_blend_mm']))
        # Bury the zero-height edges slightly below the existing ramp.
        # The whole root is inside the solid body, with no bridge or tab.
        zs.append(floor - r['root_overlap_mm'] + height * cross)
    return source.base.terrain(np.tile(xs, (len(ys), 1)), ys, zs, r['root_bottom_z_mm'])


def save(a, name):
    m = source.base.mesh(a)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0, name
    assert len(m.split()) == 1, name
    path = ROOT / 'exports' / (name + '.stl')
    m.export(path)
    check = read(path)
    assert check.is_watertight and check.is_winding_consistent and len(check.split()) == 1
    print(name, flush=True)
    return m


def main():
    old = solid(read(P17 / 'exports/body_PLA_REVIEW.stl'))
    one = rib()
    body = old
    for x in DIVIDERS:
        body = body + one.translate([x, 0, 0])
    save(body, 'body_PLA_REVIEW')
    copies = ['daily_scoop_PETG_REVIEW.stl', 'daily_seated_REVIEW.stl',
              'overflow_drawer_PETG_REVIEW.stl', 'overflow_seated_REVIEW.stl',
              'overflow_surround_FULL_HEIGHT_REVIEW.stl']
    for name in copies:
        shutil.copyfile(P17 / 'exports' / name, ROOT / 'exports' / name)
    write_manifest()


def write_manifest():
    copies = [p.name for p in (ROOT / 'exports').glob('*.stl') if p.name != 'body_PLA_REVIEW.stl']
    inputs = [ROOT / 'build.py', ROOT / 'config.json', P17 / 'build.py',
              P17 / 'config.json', P17 / 'stl_conformity.py',
              PROJECT / 'redesign-p16/build.py',
              PROJECT / 'redesign-p8/raw/scoop.stl', PROJECT / 'redesign-p8/config.json',
              P17 / 'manifest.json', P17 / 'validation/geometry.json',
              P17 / 'exports/body_PLA_REVIEW.stl', *[P17 / 'exports' / n for n in copies]]
    manifest = {'prototype': C['prototype'], 'status': 'CAD review; no print job',
                'divider_count': len(DIVIDERS), 'moving_parts_changed': False,
                'inputs_sha256': {str(p.resolve()): sha(p) for p in inputs},
                'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
