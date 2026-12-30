from base64 import b64decode
from functools import lru_cache
from io import BytesIO

import numpy as np
from PIL import Image

from renderer.math3d import unit

__all__ = ["coefficients", "directions", "illuminate", "rgb", "texture"]


def rgb(hex_color):
    return tuple(bytes.fromhex(hex_color[1:]))


def directions(points, eye, light):
    light_dir = unit(light.position - points)
    s = unit(eye - points)
    return light_dir, s, unit(light_dir + s)


def coefficients(mat, light):
    tint = np.array(rgb(mat.color)) / 255
    return np.array(
        [
            np.multiply(light.ambient, mat.ka) * tint,
            np.multiply(light.intensity, mat.kd) * tint,
            np.multiply(light.intensity, mat.ks),
        ]
    )


def illuminate(n, light_dir, s, mat, light):
    ambient, diffuse, specular = coefficients(mat, light)
    cosine = np.maximum(0, (n * light_dir).sum(axis=1, keepdims=True))
    reflection = 2 * cosine * n - light_dir
    highlight = np.clip((reflection * s).sum(axis=1, keepdims=True), 0, 1)
    return (
        ambient
        + diffuse * cosine
        + specular * np.where(cosine > 0, highlight**mat.shine, 0.0)
    )


@lru_cache(maxsize=4)
def texture(source):
    if not source:
        return np.empty((0, 0, 3), np.uint8)
    if source == "checker":
        y, x = np.indices((8, 16))
        return np.repeat(np.where((x + y) % 2, 255, 94)[:, :, None], 3, axis=2).astype(
            np.uint8
        )
    try:
        with Image.open(
            BytesIO(b64decode(source, validate=True)), formats=["PNG", "JPEG"]
        ) as img:
            if max(img.size) > 2048:
                raise ValueError("Use textura até 2048 × 2048.")
            return np.asarray(img.convert("RGB")).copy()
    except (OSError, Image.DecompressionBombError, ValueError) as exc:
        raise ValueError("Use uma textura PNG ou JPEG válida até 2048 × 2048.") from exc
