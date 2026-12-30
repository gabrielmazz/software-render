import numpy as np

from renderer.scene import Camera, Object

__all__ = ["mapping", "model", "projection", "transform", "unit", "view"]


def unit(v):
    length = np.linalg.norm(v, axis=-1, keepdims=True)
    return np.divide(v, length, out=np.zeros_like(v, dtype=float), where=length > 0)


def model(obj: Object):
    angles = np.radians(obj.rotation)
    x, y, z = np.cos(angles)
    a, b, c = np.sin(angles)
    rx = np.array([[1, 0, 0], [0, x, -a], [0, a, x]])
    ry = np.array([[y, 0, b], [0, 1, 0], [-b, 0, y]])
    rz = np.array([[z, -c, 0], [c, z, 0], [0, 0, 1]])
    m = np.eye(4)
    m[:3, :3] = (rz @ ry @ rx) * obj.scale
    m[:3, 3] = obj.position
    return m


def view(camera: Camera):
    n = unit(np.subtract(camera.eye, camera.target))
    u = unit(np.cross(camera.up, n))
    m = np.eye(4)
    m[:3, :3] = [u, np.cross(n, u), n]
    m[:3, 3] = -m[:3, :3] @ camera.eye
    return m


def projection(camera: Camera):
    m = np.eye(4)
    if camera.projection == "perspective":
        m[3] = [0, 0, -1 / camera.dp, 0]
    return m


def mapping(window, viewport):
    left, right, bottom, top = window
    u0, u1, v0, v1 = viewport
    sx, sy = (u1 - u0) / (right - left), (v0 - v1) / (top - bottom)
    return np.array(
        [
            [sx, 0, 0, u0 - left * sx],
            [0, sy, 0, v1 - bottom * sy],
            [0, 0, 1, 0],
            [0, 0, 0, 1],
        ]
    )


def transform(matrix, vertices):
    return vertices @ matrix[:3, :3].T + matrix[:3, 3]
