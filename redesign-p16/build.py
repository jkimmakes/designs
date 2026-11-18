"""Fit fixed surfaces to the existing removable scoops; preserve retention.

The daily P14 and overflow P15 moving meshes are unchanged. Work happens
on the fixed body above the tested daily catch region. Full-height review
sections replace the misleading height-truncated retention samples.
"""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import shutil
import sys

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
C = json.loads((ROOT / 'config.json').read_text())
PROJECT = ROOT.parent
sys.path.insert(0, str(PROJECT / 'redesign-p8'))
import surfaces

spec = importlib.util.spec_from_file_location('p16_prior', PROJECT / 'redesign-p15/build.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
solid, cube, read = prior.solid, prior.cube, prior.read
SC = json.loads((PROJECT / 'redesign-p8/config.json').read_text())
CENTERS = [C['first_center_mm'] + i * C['pitch_mm'] for i in range(C['days'])]
# Follow the *exported* scoop's section stations, including its faceted
# plan-corner arc. Re-evaluating an ideal circle would put the fixed edge
# up to 0.04 mm away from the existing printed scoop near the nose.
PROFILE_PATH = PROJECT / 'redesign-p8/raw/scoop.stl'
PROFILE_MESH = read(PROFILE_PATH)
PROFILE_U = np.unique(PROFILE_MESH.vertices[:, 1])
PROFILE_WIDTH, PROFILE_OUTER_Z, PROFILE_CROWN_Z = [], [], []
for u in PROFILE_U:
    row = PROFILE_MESH.vertices[PROFILE_MESH.vertices[:, 1] == u]
    width = float(row[:, 0].max())
    PROFILE_WIDTH.append(width)
    PROFILE_OUTER_Z.append(float(row[row[:, 0] > width - .00001, 2].max()) + SC['scoop']['z'])
    PROFILE_CROWN_Z.append(float(row[:, 2].max()) + SC['scoop']['z'])


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def mesh(a):
    q = a.to_mesh()
    return trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3],
                           np.asarray(q.tri_verts), process=True)


def terrain(xs, ys, zs, bottom):
    """A closed terrain volume, with row-dependent plan coordinates."""
    xs = np.asarray(xs)
    ys = np.broadcast_to(np.asarray(ys)[:, None], xs.shape)
    zs = np.broadcast_to(np.asarray(zs), xs.shape)
    ny, nx = xs.shape
    top = np.stack([xs, ys, zs], axis=2).reshape(-1, 3)
    foot = top.copy()
    foot[:, 2] = bottom
    vertices = np.vstack([top, foot])
    count = len(top)
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            b, d, e = a + 1, a + nx, a + nx + 1
            faces += [[a, b, e], [a, e, d],
                      [a + count, e + count, b + count],
                      [a + count, d + count, e + count]]
    boundary = (list(range(nx))
                + [j * nx + nx - 1 for j in range(1, ny)]
                + list(range(ny * nx - 2, (ny - 1) * nx - 1, -1))
                + [j * nx for j in range(ny - 2, 0, -1)])
    for a, b in zip(boundary, boundary[1:] + boundary[:1]):
        faces += [[a, b + count, b], [a, a + count, b + count]]
    m = trimesh.Trimesh(vertices, faces, process=True)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0
    return solid(m)


def scoop_width(y):
    # The front rounded grip cannot be surrounded tightly: a wider part of
    # the scoop must pass through that station during withdrawal. Use its
    # swept width there; the rear taper can be followed without binding.
    y = min(float(y), C['scoop_length_mm'])
    return max(float(np.interp(y, PROFILE_U, PROFILE_WIDTH)),
               max(w for u, w in zip(PROFILE_U, PROFILE_WIDTH) if u >= y))


def rim_profile(y):
    y = min(float(y), C['scoop_length_mm'])
    crown = float(np.interp(y, PROFILE_U, PROFILE_CROWN_Z))
    outer = float(np.interp(y, PROFILE_U, PROFILE_OUTER_Z))
    return crown, outer, crown - outer


def rim_crown(y):
    return rim_profile(y)[0]


def web_limits(y, index):
    h = scoop_width(y) + C['scoop_side_clearance_mm']
    left = C['side_wall_mm'] if index == 0 else CENTERS[index - 1] + h
    right = C['body_width_mm'] - C['side_wall_mm'] if index == C['days'] else CENTERS[index] - h
    return left, right


def web_top(y, x, index):
    left, right = web_limits(y, index)
    # Both the edge height and the crown follow the original scoop rim.
    # A quarter-ellipse rounds the fixed web up from its seam; its width
    # is limited by the available web, without reducing the web's crown.
    crown, outer, rise = rim_profile(y)
    x = np.asarray(x)
    if index == 0:
        distance = right - x
        run = min(rise, right - left)
    elif index == C['days']:
        distance = x - left
        run = min(rise, right - left)
    else:
        distance = np.minimum(x - left, right - x)
        run = min(rise, (right - left) / 2)
    q = np.clip(distance / run, 0, 1)
    return outer + rise * np.sqrt(np.maximum(0., 1 - (1 - q) ** 2))


def y_samples(a, b):
    step = C['maximum_surface_grid_mm']
    # Include the circular nose's roundover stations, rather than relying
    # on a coarse regular grid near its vertical end tangent.
    special = np.r_[PROFILE_U, 0, 5, 12, 27, 66, 87, 87.2,
                    88 - .8 + .8 * np.sin(np.linspace(0, math.pi / 2, 65)),
                    C['scoop_length_mm'], C['scoop_length_mm'] + C['handoff_seam_mm']]
    return np.unique(np.r_[np.linspace(a, b, math.ceil((b - a) / step) + 1),
                           special[(special > a) & (special < b)]])


def fixed_web(index, a, b, bottom):
    ys = y_samples(a, b)
    # More closely sample the circular edge roundovers than the broad top.
    ts = np.unique(np.r_[np.linspace(0, 1, 25),
                         np.linspace(0, .13, 25), np.linspace(.87, 1, 25)])
    xs, zs = [], []
    for y in ys:
        left, right = web_limits(y, index)
        row = left + (right - left) * ts
        xs.append(row)
        zs.append(web_top(y, row, index))
    return terrain(xs, ys, zs, bottom)


def nose_z(x):
    """Exact P8 scoop upper nose section, in assembly Z coordinates."""
    s = SC['scoop']
    y = C['scoop_length_mm']
    ho = surfaces.width_at(y, SC)
    hi = ho - s['wall_t']
    floor = surfaces.floor_at(y, SC)
    ax = np.abs(np.asarray(x))
    # At the nose, depth is zero. The transverse quartic becomes a flat
    # floor, tangent to a circular side roundover of radius wall_t.
    return s['z'] + np.where(ax <= hi, floor,
        floor - s['wall_t'] + np.sqrt(np.maximum(0., s['wall_t'] ** 2 - (ax - hi) ** 2)))


def front_z(x):
    """Continue the actual nose section out to the matched divider tops."""
    x = np.asarray(x)
    distance = np.min(np.abs(x[:, None] - np.asarray(CENTERS)[None, :]), axis=1)
    ho = scoop_width(C['scoop_length_mm'])
    z = nose_z(np.minimum(distance, ho))
    outside = distance > ho
    # Continue the lip's low outer edge across its narrow running seam;
    # the fixed rim then rounds up to the scoop's crown height.
    low = float(nose_z(np.array([ho]))[0])
    z[outside] = low
    for index in range(C['days'] + 1):
        left, right = web_limits(C['scoop_length_mm'], index)
        use = (x >= left) & (x <= right)
        z[use] = web_top(C['scoop_length_mm'], x[use], index)
    return z


def guide():
    a = C['scoop_length_mm'] + C['handoff_seam_mm']
    b = C['guide_end_y_mm']
    step = C['maximum_surface_grid_mm']
    xs = np.linspace(C['side_wall_mm'], C['body_width_mm'] - C['side_wall_mm'],
                     math.ceil((C['body_width_mm'] - 2 * C['side_wall_mm']) / step) + 1)
    h = scoop_width(C['scoop_length_mm'])
    hi = h - SC['scoop']['wall_t']
    landmarks = np.concatenate([center + np.r_[np.linspace(-h, -hi, 33),
         -hi, 0, hi, np.linspace(hi, h, 33), -h - .3, h + .3,
         -h - .65, h + .65] for center in CENTERS])
    xs = np.unique(np.r_[xs, landmarks])
    ys = np.linspace(a, b, math.ceil((b - a) / step) + 1)
    z0 = front_z(xs)
    zs = np.asarray([z0 + (C['guide_end_z_mm'] - z0) * smooth((y - a) / (b - a)) for y in ys])
    return terrain(np.tile(xs, (len(ys), 1)), ys, zs, C['base_top_mm'])


def body():
    previous = solid(read(PROJECT / 'redesign-p15/exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl'))
    end = C['scoop_length_mm'] + C['handoff_seam_mm']
    lo, hi = C['side_wall_mm'], C['body_width_mm'] - C['side_wall_mm']
    split = C['retention_preserve_until_y_mm']
    # Keep the entire proven catch/stop region below Z=18. All new upper
    # surfaces grow from the retained solid webs, not thin cantilever tabs.
    previous = previous - cube([lo, 0, C['retention_preserve_below_z_mm']], [hi, split, 60])
    previous = previous - cube([lo, split, C['base_top_mm']], [hi, C['guide_end_y_mm'], 60])
    for i in range(C['days'] + 1):
        previous = previous + fixed_web(i, 0, split, C['retention_preserve_below_z_mm'])
        previous = previous + fixed_web(i, split, end, C['base_top_mm'])
    return previous + guide()


def save(a, name):
    m = mesh(a)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0, name
    assert len(m.split()) == 1, name
    m.export(ROOT / 'exports' / (name + '.stl'))
    print(name, flush=True)
    return m


def main():
    (ROOT / 'exports').mkdir(exist_ok=True)
    (ROOT / 'validation').mkdir(exist_ok=True)
    new_body = body()
    save(new_body, 'body_PLA_REVIEW')
    new_body = solid(read(ROOT / 'exports/body_PLA_REVIEW.stl'))
    # Preserve the exact finished scoop shapes, not their cropped trial
    # versions. Seated spring inspection poses are also copied unchanged.
    copies = {
        'daily_scoop_PETG_REVIEW.stl': 'redesign-p14/exports/daily_full_PETG_INSPECTION.stl',
        'daily_seated_REVIEW.stl': 'redesign-p14/exports/daily_closed_FULL_INSPECTION.stl',
        'overflow_drawer_PETG_REVIEW.stl': 'redesign-p15/exports/overflow_full_PETG_INSPECTION.stl',
        'overflow_seated_REVIEW.stl': 'redesign-p15/exports/overflow_closed_FULL_INSPECTION.stl',
    }
    for dest, source in copies.items():
        shutil.copyfile(PROJECT / source, ROOT / 'exports' / dest)
    # The end of each preview is a section plane; the actual mating wall
    # and closed scoop are full height. They are not sliced print jobs.
    save(new_body ^ cube([0, 128, 0], [38, 180, 35]), 'overflow_surround_FULL_HEIGHT_REVIEW')
    save(new_body ^ cube([102.7, 58, 0], [141.3, 122, 35]), 'daily_entry_surround_REVIEW')
    moving = solid(read(ROOT / 'exports/daily_seated_REVIEW.stl'))
    moving = prior.base.pose(moving, 'daily')
    save(moving ^ cube([100, 58, 0], [144, 88.01, 35]), 'daily_entry_scoop_REVIEW')
    sources = [ROOT / 'build.py', ROOT / 'config.json', PROFILE_PATH, PROJECT / 'redesign-p8/surfaces.py',
               PROJECT / 'redesign-p8/config.json',
               PROJECT / 'redesign-p15/exports/body_REFERENCE_NOT_FOR_CURRENT_PRINT.stl',
               *[PROJECT / p for p in copies.values()]]
    manifest = {'prototype': C['prototype'], 'status': C['status'],
                'printed': False, 'gcode_created': False,
                'daily_and_overflow_moving_geometry_unchanged': True,
                'inputs_sha256': {str(p.resolve()): sha(p) for p in sources},
                'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    main()
