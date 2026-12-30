"""Sutherland-Hodgman. Layout: x, y, z, 1/w, atributo[3], UV[2]."""

import numpy as np
from numba import njit

__all__ = ["clip_faces"]


@njit(cache=True)
def _plane(src, dst, count, axis, bound, sign):
    size = 0
    for j in range(count):
        a, b = src[(j - 1) % count], src[j]
        da, db = (a[axis] - bound) * sign, (b[axis] - bound) * sign
        if (da < 0 < db) or (db < 0 < da):
            if size >= len(dst):
                raise ValueError("Polígono inválido no recorte.")
            t = da / (da - db)
            for k in range(9):
                dst[size, k] = a[k] + t * (b[k] - a[k])
            dst[size, axis] = bound
            size += 1
        if db >= 0:
            if size >= len(dst):
                raise ValueError("Polígono inválido no recorte.")
            for k in range(9):
                dst[size, k] = b[k]
            size += 1
    return size


@njit(cache=True)
def clip_faces(faces, matrix, box, near, far, correct):
    # Six planes add at most six corners to a convex quadrilateral.
    result = np.empty((len(faces), 10, 9))
    sizes = np.zeros(len(faces), np.int64)
    a, b = np.empty((10, 9)), np.empty((10, 9))
    for i in range(len(faces)):
        count = 3 if np.array_equal(faces[i, 2, :3], faces[i, 3, :3]) else 4
        a[:count] = faces[i, :count]
        inside_depth = True
        for j in range(count):
            if not -far <= a[j, 2] <= -near:
                inside_depth = False
        if not inside_depth:
            count = _plane(a, b, count, 2, -near, -1)
            count = _plane(b, a, count, 2, -far, 1)
        inside_screen = True
        for j in range(count):
            x, y, z = a[j, 0], a[j, 1], a[j, 2]
            inv = 1 / (matrix[3, 2] * z + matrix[3, 3])
            a[j, 0] = (matrix[0, 0] * x + matrix[0, 2] * z + matrix[0, 3]) * inv
            a[j, 1] = (matrix[1, 1] * y + matrix[1, 2] * z + matrix[1, 3]) * inv
            if not (box[0] <= a[j, 0] <= box[1] and box[2] <= a[j, 1] <= box[3]):
                inside_screen = False
            q = inv if correct else 1.0
            a[j, 3] = q
            for k in range(2, 9):
                if k != 3:
                    a[j, k] *= q
        if not inside_screen:
            for k in range(4):
                count = _plane(a, b, count, k // 2, box[k], 1 - 2 * (k % 2))
                a, b = b, a
        sizes[i] = count
        result[i, :count] = a[:count]
    return result, sizes
