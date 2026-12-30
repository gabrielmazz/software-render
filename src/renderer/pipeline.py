from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from time import perf_counter

import numpy as np

from renderer.clipping import clip_faces
from renderer.layout import AMBIENT, COLOR, HALF, LIGHT, OBJECT_ID, SHINE, STRIDE
from renderer.math3d import mapping, model, projection, transform, view
from renderer.mesh import centers, load_obj, normals, revolve
from renderer.raster import MODES, draw_band
from renderer.scene import Scene
from renderer.shading import coefficients, directions, illuminate, rgb, texture
from renderer.studio import studio

__all__ = ["Frame", "Renderer"]


@dataclass
class Frame:
    rgb: np.ndarray
    stats: dict
    trace: list


@dataclass
class Batch:
    polygons: np.ndarray
    sizes: np.ndarray
    params: np.ndarray
    distance: np.ndarray
    texture: np.ndarray


def _face_params(material, light, light_dir, half):
    params = np.empty((len(light_dir), STRIDE))
    params[:, LIGHT:HALF] = light_dir
    params[:, HALF:AMBIENT] = half
    params[:, AMBIENT:SHINE] = coefficients(material, light).ravel()
    params[:, SHINE] = material.shine
    params[:, COLOR:OBJECT_ID] = rgb(material.color)
    return params


def _prepare(obj, scene, v, screen, box, stats, trace):
    t0 = perf_counter()
    mesh = load_obj(obj.obj) if obj.obj else revolve(obj.profile, obj.slices, obj.axis)
    m = model(obj)
    world = transform(m, mesh.vertices)
    camera = scene.camera
    mat = obj.material
    faces = mesh.faces
    n, avg = normals(world, faces)
    points = centers(world[faces])
    light_dir, s, h = directions(points, camera.eye, scene.light)
    visible = np.ones(len(faces), bool)
    if scene.mode != "xray" and (scene.mode == "wire" or scene.cull):
        toward = s if camera.projection == "perspective" else v[2, :3]
        visible = np.sum(n * toward, axis=1) > 1e-12
    stats["faces"] += len(faces)
    stats["culled"] += int((~visible).sum())
    ids = faces[visible]
    t1 = perf_counter()
    attributes = avg
    if scene.mode == "gouraud":
        lv, sv, _ = directions(world, camera.eye, scene.light)
        attributes = illuminate(avg, lv, sv, mat, scene.light)
    data = np.empty((len(ids), 4, 9))
    data[:, :, :3] = transform(v, world)[ids]
    data[:, :, 3] = 1.0
    if scene.mode == "flat":
        data[:, :, 4:7] = illuminate(
            n[visible], light_dir[visible], s[visible], mat, scene.light
        )[:, None, :]
    else:
        data[:, :, 4:7] = attributes[ids]
    data[:, :, 7:] = mesh.uv[visible]
    params = _face_params(mat, scene.light, light_dir[visible], h[visible])
    tex = texture(mat.texture)
    t2 = perf_counter()
    polygons, sizes = clip_faces(
        data, screen, box, camera.near, camera.far, scene.correct
    )
    stats["triangles"] += int(np.maximum(0, sizes - 2).sum())
    stats["outside"] += int((sizes < 3).sum())
    stats["geometry"] += t1 - t0
    stats["lighting"] += t2 - t1
    stats["clip"] += perf_counter() - t2
    distance = np.linalg.norm(camera.eye - points[visible], axis=1)
    batch = Batch(polygons, sizes, params, distance, tex)
    sample = _sample(batch, ids, data, mesh.vertices, world, n[visible], screen)
    sample.update(
        center_z=float(v[2, :3] @ world.mean(axis=0) + v[2, 3]),
        name=obj.name,
        model=m.tolist(),
        view=v.tolist(),
        screen=screen.tolist(),
        faces=len(faces),
    )
    trace.append(sample)
    return batch


def _sample(batch, ids, data, vertices, world, face_normals, screen):
    valid = np.flatnonzero(batch.sizes >= 3)
    sample = {"visible": len(valid)}
    if valid.size:
        i = valid[0]
        vertex = ids[i, 0]
        src = data[i, 0, :3]
        sample.update(
            local=vertices[vertex].tolist(),
            world=world[vertex].tolist(),
            camera=src.tolist(),
            normal=face_normals[i].tolist(),
            light=batch.params[i, LIGHT:HALF].tolist(),
            half=batch.params[i, HALF:AMBIENT].tolist(),
            homogeneous=(screen @ np.r_[src, 1]).tolist(),
            polygon=batch.polygons[i, : batch.sizes[i], :2].tolist(),
        )
    return sample


def _painter(batches):
    return Batch(
        *(
            np.concatenate([getattr(b, k) for b in batches])
            for k in ("polygons", "sizes", "params", "distance")
        ),
        texture(""),
    )


class Renderer:
    """Buffers belong to this renderer until the next render call."""

    def __init__(self, width=800, height=600, threads=1):
        if not 1 <= threads <= 32:
            raise ValueError("Use de 1 a 32 threads.")
        self.threads = threads
        self.pool = ThreadPoolExecutor(threads) if threads > 1 else None
        self._studio_key = None
        if not (2 <= width <= 4096 and 2 <= height <= 4096):
            raise ValueError("Dimensões entre 2 e 4096 pixels.")
        self.rgb = np.empty((height, width, 3), np.uint8)
        self.ids = np.zeros((height, width), np.uint8)
        self.depth = np.empty((height, width))

    def _draw(self, *args):
        height = len(self.rgb)
        if not self.pool:
            draw_band(0, height, *args)
            return
        step = (height + self.threads - 1) // self.threads
        jobs = [
            self.pool.submit(draw_band, y, min(y + step, height), *args)
            for y in range(0, height, step)
        ]
        for job in jobs:
            job.result()

    def _background(self, scene, box, background):
        if not scene.studio or scene.mode not in ("flat", "gouraud", "phong"):
            self.rgb[:] = background
            return
        key = (
            scene.camera,
            scene.background,
            tuple((o.position, o.scale) for o in scene.objects),
        )
        if key != self._studio_key:
            self.rgb[:] = background
            studio(self.rgb, scene, box)
            self._studio_image = self.rgb.copy()
            self._studio_key = key
        else:
            self.rgb[:] = self._studio_image

    def _rasterize(self, batches, mode, background):
        if not batches:
            return
        for number, batch in enumerate(batches, 1):
            batch.params[:, OBJECT_ID] = number
        if mode == "wire":
            batches = [_painter(batches)]
        for batch in batches:
            order = (
                np.argsort(-batch.distance, kind="stable")
                if mode == "wire"
                else np.arange(len(batch.sizes))
            )
            self._draw(
                self.rgb,
                self.depth,
                self.ids,
                batch.polygons,
                batch.sizes,
                order,
                MODES.index(mode),
                batch.params,
                batch.texture,
                background,
            )
        if mode == "depth":
            mask = np.isfinite(self.depth)
            if mask.any():
                z = self.depth[mask]
                self.rgb[mask] = np.rint(
                    255 - 220 * (z.max() - z) / max(float(np.ptp(z)), 1e-12)
                ).astype(np.uint8)[:, None]

    def render(self, scene: Scene):
        start = perf_counter()
        height, width = self.depth.shape
        c = scene.camera
        box = np.array(c.viewport or (0, width - 1, 0, height - 1), dtype=float)
        if box[0] < 0 or box[2] < 0 or box[1] > width - 1 or box[3] > height - 1:
            raise ValueError(f"Viewport fora do quadro de {width} × {height}.")
        v = view(c)
        screen = mapping(c.window, box) @ projection(c)
        background = np.array(rgb(scene.background), np.uint8)
        self._background(scene, box, background)
        self.ids.fill(0)
        self.depth.fill(-np.inf)
        stats = {
            "setup": perf_counter() - start,
            "faces": 0,
            "culled": 0,
            "outside": 0,
            "triangles": 0,
            "geometry": 0.0,
            "lighting": 0.0,
            "clip": 0.0,
        }
        trace = []
        batches = [
            _prepare(o, scene, v, screen, box, stats, trace) for o in scene.objects
        ]
        t = perf_counter()
        self._rasterize(batches, scene.mode, background)
        stats["raster"] = perf_counter() - t
        stats["total"] = perf_counter() - start
        return Frame(self.rgb, stats, trace)
