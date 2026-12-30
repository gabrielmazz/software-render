from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from renderer.math3d import unit

__all__ = ["Mesh", "centers", "load_obj", "normals", "revolve"]


@dataclass(frozen=True)
class Mesh:
    vertices: np.ndarray
    faces: np.ndarray  # Fourth index repeats the third on triangles.
    uv: np.ndarray  # Per corner to keep a single normal across the seam.


def normals(vertices, faces):
    a, b, c = vertices[faces[:, :3]].transpose(1, 0, 2)
    face = unit(np.cross(b - a, c - a))
    total = np.zeros_like(vertices, dtype=float)
    for i in range(4):
        valid = faces[:, i] != faces[:, i - 1]
        np.add.at(total, faces[valid, i], face[valid])
    return face, unit(total)


def centers(corners):
    # "Pintor", B15:B16. The sheet uses a=b=0.5, not the barycenter.
    a, _b, c, d = corners.transpose(1, 0, 2)
    return np.where(
        np.all(c == d, axis=1, keepdims=True), (a + c) / 2, (2 * a + c + d) / 4
    )


@lru_cache(maxsize=8)
def revolve(profile, slices, axis):
    points = np.array(profile, dtype=float)
    closed = np.array_equal(points[0], points[-1])
    orientation = points[-1, 1] - points[0, 1]
    if closed:
        radius, height = points.T
        orientation = radius[:-1] @ height[1:] - radius[1:] @ height[:-1]
        if abs(orientation) < 1e-12:
            raise ValueError("Perfil fechado sem área. Refaça o contorno.")
    if orientation < 0:
        points = points[::-1]
    theta = np.arange(slices) * 2 * np.pi / slices
    r, h = points.T
    xyz = np.stack(
        [
            np.outer(r, np.cos(theta)),
            np.broadcast_to(h[:, None], (len(h), slices)),
            -np.outer(r, np.sin(theta)),
        ],
        axis=2,
    )
    xyz = np.roll(xyz, "xyz".index(axis) - 1, axis=2)
    keep = np.broadcast_to((r != 0)[:, None], xyz.shape[:2]).copy()
    keep[:, 0] = True
    index = np.cumsum(keep).reshape(keep.shape) - 1
    if closed:
        keep[-1] = False
        index[-1] = index[0]
    nxt = np.roll(index, -1, axis=1)
    faces = np.stack([index[:-1], nxt[:-1], nxt[1:], index[1:]], axis=2).reshape(-1, 4)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    grid = np.stack(
        np.meshgrid(np.arange(slices + 1) / slices, length / length[-1]), axis=2
    )
    uv = np.stack(
        [grid[:-1, :-1], grid[:-1, 1:], grid[1:, 1:], grid[1:, :-1]], axis=2
    ).reshape(-1, 4, 2)
    # Collapse lower poles too, keeping the first three corners distinct.
    lower = faces[:, 0] == faces[:, 1]
    faces[lower] = faces[lower][:, [0, 2, 3, 3]]
    uv[lower] = uv[lower][:, [0, 2, 3, 3]]
    valid = faces[:, 0] != faces[:, 1]
    valid &= faces[:, 1] != faces[:, 2]
    return Mesh(xyz[keep], faces[valid], uv[valid])


def _index(value, size):
    i = int(value)
    if not i or not -size <= i <= size:
        raise ValueError("Índice OBJ fora dos limites.")
    return i - 1 if i > 0 else size + i


@lru_cache(maxsize=4)
def load_obj(text):
    vertices, coords, faces, uv = [], [], [], []
    for line in text.splitlines():
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        tag, *args = fields
        if tag in ("v", "vt"):
            size = 3 if tag == "v" else 2
            values = list(map(float, args[:size]))
            if len(values) != size or not all(abs(x) <= 1e5 for x in values):
                raise ValueError("Coordenada OBJ inválida.")
            (vertices if tag == "v" else coords).append(values)
        elif tag == "f":
            if len(args) not in (3, 4):
                raise ValueError("Use triângulos ou quadriláteros convexos no OBJ.")
            ids, tex = [], []
            for token in args:
                v, t, *_ = (token + "//").split("/")
                ids.append(_index(v, len(vertices)))
                tex.append(coords[_index(t, len(coords))] if t else (0.0, 0.0))
            if len(set(ids)) != len(ids):
                raise ValueError("Face OBJ com vértice repetido.")
            faces.append((ids + ids[-1:])[:4])
            uv.append((tex + tex[-1:])[:4])
    if not faces:
        raise ValueError("Nenhuma face OBJ encontrada.")
    mesh = Mesh(np.array(vertices), np.array(faces), np.array(uv))
    a, b, c, d = mesh.vertices[mesh.faces].transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    if np.any(np.linalg.norm(normal, axis=1) < 1e-12):
        raise ValueError("Face OBJ degenerada.")
    quads = mesh.faces[:, 2] != mesh.faces[:, 3]
    for start, mid, end in ((b, c, d), (c, d, a), (d, a, b)):
        turn = np.cross(mid - start, end - start)
        if np.any(np.sum(turn[quads] * normal[quads], axis=1) <= 0):
            raise ValueError("Use quadriláteros convexos ou triangule a face OBJ.")
    return mesh
