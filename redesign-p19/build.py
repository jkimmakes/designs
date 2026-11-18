"""Flat deck-height separators with smooth ramp banks and no side gutters."""
from pathlib import Path
import hashlib
import importlib.util
import json
import math
import shutil

import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
P17 = PROJECT / 'redesign-p17'
P18 = PROJECT / 'redesign-p18'
spec = importlib.util.spec_from_file_location('p19_previous', P18 / 'build.py')
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)
from stl_conformity import conform
C = json.loads((ROOT / 'config.json').read_text())
for name in ['CENTERS', 'DIVIDERS', 'solid', 'cube', 'read']:
    globals()[name] = getattr(source, name)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def guide():
    d = C['flat_dividers']
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    end = C['guide_end_y_mm']
    # Overlap the side walls slightly; these margins are inside their
    # existing solid volume and keep the guide from merely touching them.
    left, right = C['side_wall_mm'] - .1, C['body_width_mm'] - C['side_wall_mm'] + .1
    # Keep the existing flat center of each scoop nose as the handoff.
    inner = source.source.base.scoop_width(C['scoop_length_mm']) - source.source.base.SC['scoop']['wall_t']
    edge = (C['pitch_mm'] - d['width_mm']) / 2
    xs = np.linspace(left, right, math.ceil((right - left) / .3) + 1)
    landmarks = np.concatenate([x + np.array([-edge, -inner, 0, inner, edge]) for x in CENTERS])
    xs = np.unique(np.asarray(np.r_[xs, DIVIDERS, landmarks], dtype=np.float32)).astype(float)
    ys = np.unique(np.asarray(np.linspace(start, end, math.ceil((end - start) / .2) + 1), dtype=np.float32)).astype(float)
    distances = np.min(np.abs(xs[:, None] - np.asarray(CENTERS)[None, :]), axis=1)
    across = source.source.base.smooth((distances - inner) / (edge - inner))
    nose_z = source.source.base.rim_crown(C['scoop_length_mm'])
    zs = []
    for y in ys:
        along = source.source.base.smooth((y - start) / (end - start))
        floor = nose_z + (d['top_z_mm'] - nose_z) * along
        top = floor + (d['top_z_mm'] - floor) * across
        # A small front-edge bevel leaves the middle of the handoff level.
        bevel = d['edge_bevel_mm'] * (1 - source.source.base.smooth((y - start) / d['edge_bevel_mm']))
        zs.append(top - bevel * across)
    return source.source.base.terrain(np.tile(xs, (len(ys), 1)), ys, zs, d['root_bottom_z_mm'])


def save_body(a):
    q = a.to_mesh()
    m = trimesh.Trimesh(np.asarray(q.vert_properties)[:, :3], np.asarray(q.tri_verts), process=True)
    m.update_faces(m.nondegenerate_faces(height=1e-10))
    m.update_faces(m.unique_faces())
    m.remove_unreferenced_vertices()
    # Float32 STL conversion may collapse a sub-nanometer internal sliver
    # against the original wall. Separate sheets at non-manifold edges;
    # discard only negligible sheets, never an actual printable component.
    adjacent = m.face_adjacency
    rows = np.r_[adjacent[:, 0], adjacent[:, 1]]
    cols = np.r_[adjacent[:, 1], adjacent[:, 0]]
    graph = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(m.faces), len(m.faces))).tocsr()
    count, labels = connected_components(graph, directed=False)
    sizes = np.bincount(labels)
    main = sizes.argmax()
    discarded = []
    for label in range(count):
        if label == main: continue
        piece = trimesh.Trimesh(m.vertices, m.faces[labels == label], process=True)
        piece.remove_unreferenced_vertices()
        thickness = float(piece.extents.min())
        volume = abs(float(piece.volume))
        assert thickness < .0001 and volume < .0001, 'A substantial disconnected part must not be discarded'
        discarded.append({'faces': int(sizes[label]), 'minimum_extent_mm': thickness, 'absolute_volume_mm3': volume})
    m = trimesh.Trimesh(m.vertices, m.faces[labels == main], process=True)
    m = conform(m)
    assert m.is_watertight and m.is_winding_consistent and m.volume > 0 and len(m.split()) == 1
    path = ROOT / 'exports/body_PLA_REVIEW.stl'
    m.export(path)
    loaded = read(path)
    assert loaded.is_watertight and loaded.is_winding_consistent and len(loaded.split()) == 1
    (ROOT / 'validation/export-cleanup.json').write_text(json.dumps({
        'status': 'pass', 'discarded_numerical_sheets': discarded,
        'maximum_allowed_sheet_extent_mm': .0001, 'maximum_allowed_sheet_volume_mm3': .0001,
        'body_components': 1, 'watertight_binary_STL': True}, indent=2) + '\n')
    print('body_PLA_REVIEW', flush=True)


def main():
    old = solid(read(P17 / 'exports/body_PLA_REVIEW.stl'))
    # Replace the old guide instead of unioning nearly coincident curved
    # surfaces. A 0.05 mm overlap into the retained root joins it solidly.
    start = C['scoop_length_mm'] + C['handoff_seam_mm']
    cut = cube([float(np.float32(C['side_wall_mm'])), float(np.float32(start)),
                C['flat_dividers']['root_bottom_z_mm'] + .05],
               [float(np.float32(C['body_width_mm'] - C['side_wall_mm'])),
                C['guide_end_y_mm'], 60])
    save_body((old - cut) + guide())
    copies = ['daily_scoop_PETG_REVIEW.stl', 'daily_seated_REVIEW.stl',
              'overflow_drawer_PETG_REVIEW.stl', 'overflow_seated_REVIEW.stl',
              'overflow_surround_FULL_HEIGHT_REVIEW.stl']
    for name in copies: shutil.copyfile(P17 / 'exports' / name, ROOT / 'exports' / name)
    inputs = [ROOT / 'build.py', ROOT / 'config.json', P17 / 'build.py', P17 / 'config.json',
              P17 / 'stl_conformity.py', P18 / 'build.py', PROJECT / 'redesign-p16/build.py',
              PROJECT / 'redesign-p8/raw/scoop.stl', PROJECT / 'redesign-p8/config.json',
              P17 / 'manifest.json', P17 / 'validation/geometry.json',
              P18 / 'exports/body_PLA_REVIEW.stl', P17 / 'exports/body_PLA_REVIEW.stl',
              *[P17 / 'exports' / n for n in copies]]
    manifest = {'prototype': C['prototype'], 'status': 'CAD review; no print job',
                'divider_count': 6, 'moving_parts_changed': False,
                'inputs_sha256': {str(p.resolve()): sha(p) for p in inputs},
                'exports_sha256': {p.name: sha(p) for p in (ROOT / 'exports').glob('*.stl')}}
    (ROOT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__': main()
