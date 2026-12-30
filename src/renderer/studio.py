"""Optional ground reference for the editor. Does not write depth."""

from math import exp

import numpy as np
from numba import njit

from renderer.math3d import mapping, view

__all__ = ["studio"]


@njit(cache=True)
def _ground(image, eye, basis, window, dp, objects):
    height, width = image.shape[:2]
    for y in range(height):
        for x in range(width):
            u = (x - window[0, 3]) / window[0, 0]
            v = (y - window[1, 3]) / window[1, 1]
            ox, oy, oz = eye
            dx, dy, dz = -basis[2, 0], -basis[2, 1], -basis[2, 2]
            if dp:
                dx += (u * basis[0, 0] + v * basis[1, 0]) / dp
                dy += (u * basis[0, 1] + v * basis[1, 1]) / dp
                dz += (u * basis[0, 2] + v * basis[1, 2]) / dp
            else:
                ox += u * basis[0, 0] + v * basis[1, 0]
                oy += u * basis[0, 1] + v * basis[1, 1]
                oz += u * basis[0, 2] + v * basis[1, 2]
            brightness = 16 * (
                1 - ((x / width - 0.5) ** 2 + (y / height - 0.55) ** 2) * 2
            )
            shade = 1.0
            if dy < -1e-6 and oy > -1.45:
                t = (-1.45 - oy) / dy
                a, b = ox + t * dx, oz + t * dz
                fade = max(0.0, 1 - (a * a + b * b) / 65)
                gx = abs(a - round(a))
                gz = abs(b - round(b)) * abs(dy)
                pixel = (t / dp if dp else 1) / window[0, 0]
                brightness += fade * (7 + 13 * max(0.0, 1 - min(gx, gz) / pixel))
                for i in range(len(objects)):
                    px, py, pz, r = objects[i]
                    dist = ((a - px) ** 2 + (b - pz) ** 2) / r**2
                    if dist < 10:
                        shade *= 1 - 0.8 * exp(-dist - abs(py))
            for ch in range(3):
                image[y, x, ch] = max(
                    0, min(255, round((image[y, x, ch] + brightness) * shade))
                )


def studio(image, scene, box):
    camera = scene.camera
    objects = np.array(
        [(*obj.position, obj.scale) for obj in scene.objects], dtype=float
    ).reshape(-1, 4)
    _ground(
        image,
        np.array(camera.eye, dtype=float),
        view(camera),
        mapping(camera.window, box),
        camera.dp if camera.projection == "perspective" else 0.0,
        objects,
    )
