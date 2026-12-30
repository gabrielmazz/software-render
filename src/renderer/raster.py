"""Scanlines com intervalos semiabertos e interpolação baricêntrica."""

from math import ceil, floor, sqrt

from numba import njit

from renderer.layout import (
    AMBIENT,
    COLOR,
    DIFFUSE,
    HALF,
    LIGHT,
    OBJECT_ID,
    SHINE,
    SPECULAR,
)

__all__ = ["MODES", "draw_band"]
MODES = ("flat", "gouraud", "phong", "normals", "depth", "wire", "xray")
FLAT, GOURAUD, PHONG, NORMALS, DEPTH, WIRE, XRAY = range(7)


@njit(cache=True)
def _line(a, b, lo, hi, image, ids, params):
    dx, dy = b[0] - a[0], b[1] - a[1]
    steps = max(1, ceil(max(abs(dx), abs(dy))))
    for k in range(steps + 1):
        y = round(a[1] + dy * k / steps)
        if lo <= y < hi:
            x = round(a[0] + dx * k / steps)
            ids[y, x] = params[OBJECT_ID]
            for ch in range(3):
                image[y, x, ch] = params[COLOR + ch]


@njit(cache=True, inline="always")
def _blend(a, b, c, i, u, v):
    return a[i] + u * (b[i] - a[i]) + v * (c[i] - a[i])


@njit(cache=True, inline="always")
def _pixel(pixel, a, b, c, u, v, q, mode, params, tex):
    x = _blend(a, b, c, 4, u, v) * q
    y = _blend(a, b, c, 5, u, v) * q
    z = _blend(a, b, c, 6, u, v) * q
    diffuse = specular = 0.0
    if mode == PHONG or mode == NORMALS:
        inv = 1 / max(1e-15, sqrt(x * x + y * y + z * z))
        x, y, z = x * inv, y * inv, z * inv
        if mode == PHONG:
            diffuse = max(
                0.0,
                x * params[LIGHT + 0] + y * params[LIGHT + 1] + z * params[LIGHT + 2],
            )
            if diffuse > 0:
                specular = (
                    min(
                        1.0,
                        max(
                            0.0,
                            x * params[HALF + 0]
                            + y * params[HALF + 1]
                            + z * params[HALF + 2],
                        ),
                    )
                    ** params[SHINE]
                )
        else:
            x, y, z = 127.5 * (1 + x), 127.5 * (1 + y), 127.5 * (1 + z)
    textured = len(tex) > 0 and mode <= PHONG
    tx = ty = 0
    if textured:
        tx = floor(_blend(a, b, c, 7, u, v) * q * tex.shape[1]) % tex.shape[1]
        ty = (
            tex.shape[0]
            - 1
            - floor(_blend(a, b, c, 8, u, v) * q * tex.shape[0]) % tex.shape[0]
        )
    for ch in range(3):
        value = (x, y, z)[ch]
        if mode == PHONG:
            value = (
                params[AMBIENT + ch]
                + params[DIFFUSE + ch] * diffuse
                + params[SPECULAR + ch] * specular
            )
        if textured:
            value *= tex[ty, tx, ch] / 255.0
        pixel[ch] = round(max(0.0, min(255.0, value)))


@njit(cache=True, inline="always")
def _edge(a, b, y):
    # Always evaluate shared edges from the upper endpoint.
    if a[1] > b[1]:
        a, b = b, a
    return a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])


@njit(cache=True)
def _triangle(a, b, c, lo, hi, image, depth, ids, mode, params, tex, background):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ex, ey = c[0] - a[0], c[1] - a[1]
    det = dx * ey - dy * ex
    if abs(det) < 1e-12:
        return
    top, mid, bot = a, b, c
    if top[1] > mid[1]:
        top, mid = mid, top
    if mid[1] > bot[1]:
        mid, bot = bot, mid
    if top[1] > mid[1]:
        top, mid = mid, top
    for y in range(max(lo, ceil(top[1])), min(hi, ceil(bot[1]))):
        left = _edge(top, bot, y)
        right = _edge(top, mid, y) if y < mid[1] else _edge(mid, bot, y)
        start = max(0, ceil(min(left, right)))
        end = min(image.shape[1], ceil(max(left, right)))
        for x in range(start, end):
            if mode == WIRE:
                ids[y, x] = params[OBJECT_ID]
                for ch in range(3):
                    image[y, x, ch] = background[ch]
                continue
            u = ((x - a[0]) * ey - (y - a[1]) * ex) / det
            v = (dx * (y - a[1]) - dy * (x - a[0])) / det
            weight = _blend(a, b, c, 3, u, v)
            if weight <= 0:
                continue
            q = 1 / weight
            z = _blend(a, b, c, 2, u, v) * q
            if z <= depth[y, x]:
                continue
            depth[y, x] = z
            ids[y, x] = params[OBJECT_ID]
            if mode != DEPTH:
                _pixel(image[y, x], a, b, c, u, v, q, mode, params, tex)


@njit(cache=True, nogil=True)
def draw_band(
    lo, hi, image, depth, ids, polygons, sizes, order, mode, params, tex, background
):
    for i in order:
        p = polygons[i]
        count = sizes[i]
        if count < 3:
            continue
        if lo > 0 or hi < len(image):
            low = high = p[0, 1]
            for k in range(1, count):
                low = min(low, p[k, 1])
                high = max(high, p[k, 1])
            if high < lo - 0.5 or low > hi - 0.5:
                continue
        if mode != XRAY:
            for j in range(1, count - 1):
                _triangle(
                    p[0],
                    p[j],
                    p[j + 1],
                    lo,
                    hi,
                    image,
                    depth,
                    ids,
                    mode,
                    params[i],
                    tex,
                    background,
                )
        if mode == WIRE or mode == XRAY:
            for j in range(count):
                _line(p[j], p[(j + 1) % count], lo, hi, image, ids, params[i])
