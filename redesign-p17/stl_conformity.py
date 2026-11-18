"""Conform collinear STL edge subdivisions without moving any vertices."""
import numpy as np
import trimesh


def conform(mesh):
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-10))
    mesh.update_faces(mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    before = mesh.volume
    area = mesh.area
    for _ in range(12):
        counts = np.bincount(mesh.edges_unique_inverse)
        if np.all(counts == 2):
            assert abs(mesh.volume - before) < .0001
            assert abs(mesh.area - area) < .0001
            return mesh
        assert not np.any(counts > 2), 'Non-manifold faces; not a collinear edge subdivision'
        boundary_ids = np.flatnonzero(counts == 1)
        boundary = mesh.edges_unique[boundary_ids]
        candidates = np.unique(boundary)
        points = mesh.vertices[candidates]
        by_face = mesh.edges_unique_inverse.reshape(-1, 3)
        edits = {}
        for edge_id, (a, b) in zip(boundary_ids, boundary):
            face_id = np.where(np.any(by_face == edge_id, axis=1))[0][0]
            if face_id in edits: continue
            start, end = mesh.vertices[[a, b]]
            d = end - start
            norm = float(d @ d)
            if norm < 1e-20: continue
            t = (points - start) @ d / norm
            distance = np.linalg.norm(points - start - t[:, None] * d, axis=1)
            inside = (t > 1e-7) & (t < 1 - 1e-7) & (distance < 1e-7)
            if not inside.any(): continue
            chain = [a, *candidates[inside][np.argsort(t[inside])].tolist(), b]
            face = mesh.faces[face_id]
            directed = any(face[j] == a and face[(j + 1) % 3] == b for j in range(3))
            if not directed: chain.reverse()
            third = next(v for v in face if v not in [a, b])
            edits[face_id] = [[u, v, third] for u, v in zip(chain[:-1], chain[1:])]
        assert edits, 'Open edges are not repairable collinear subdivisions'
        keep = np.ones(len(mesh.faces), dtype=bool)
        keep[list(edits)] = False
        faces = np.vstack([mesh.faces[keep], *[np.asarray(v) for v in edits.values()]])
        mesh = trimesh.Trimesh(mesh.vertices, faces, process=False)
    raise AssertionError('Collinear subdivisions did not converge')
