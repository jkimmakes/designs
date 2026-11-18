"""Restore flat divider tops instead of P16's duplicate rounded rims."""
from pathlib import Path
import importlib.util
import json
import numpy as np
from stl_conformity import conform

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('p17_surface_base', ROOT.parent / 'redesign-p16/build.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
base.ROOT = ROOT
base.C = json.loads((ROOT / 'config.json').read_text())


def web_top(y, x, index):
    left, right = base.web_limits(y, index)
    crown, outer, rise = base.rim_profile(y)
    x = np.asarray(x)
    # Keep a broad flat top; blend only the narrow edge into the seam.
    available = right - left if index in [0, base.C['days']] else (right - left) / 2
    run = min(base.C['fixed_edge_blend_width_mm'], available)
    if index == 0:
        distance = right - x
    elif index == base.C['days']:
        distance = x - left
    else:
        distance = np.minimum(x - left, right - x)
    q = np.clip(distance / run, 0, 1)
    return outer + rise * np.sqrt(np.maximum(0., 1 - (1 - q) ** 2))


base.web_top = web_top
original_mesh = base.mesh
# Binary STL conversion can collapse microscopic slivers into collinear
# edge subdivisions. Conform those edges without moving any vertices.
base.mesh = lambda a: conform(original_mesh(a))
for name in ['PROJECT', 'C', 'CENTERS', 'prior', 'solid', 'cube', 'read', 'sha',
             'PROFILE_U', 'PROFILE_WIDTH']:
    globals()[name] = getattr(base, name)


def main():
    base.main()
    path = ROOT / 'manifest.json'
    manifest = json.loads(path.read_text())
    for source in [ROOT.parent / 'redesign-p16/build.py', ROOT / 'stl_conformity.py']:
        manifest['inputs_sha256'][str(source)] = sha(source)
    manifest['visual_correction'] = 'Broad flat divider tops; narrow edge blend instead of a duplicate rounded rim'
    path.write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
