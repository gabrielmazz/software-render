from pathlib import Path

import numpy as np
import pytest
from numpy.testing import assert_allclose
from PIL import Image

from renderer import Renderer, Scene, demo
from renderer.raster import MODES, draw_band
from renderer.scene import Camera, Object


def raster(points):
    polys = np.zeros((1, 4, 9))
    polys[0, :3, :4] = points
    polys[0, :3, 4:7] = np.diag(polys[0, :3, 3] * 200)
    depth = np.full((300, 400), -np.inf)
    rgb = np.zeros((300, 400, 3), np.uint8)
    draw_band(
        0,
        300,
        rgb,
        depth,
        np.zeros_like(depth, dtype=np.uint8),
        polys,
        np.array([3]),
        np.array([0]),
        MODES.index("gouraud"),
        np.zeros((1, 20)),
        np.empty((0, 0, 3), np.uint8),
        np.zeros(3, np.uint8),
    )
    return depth, rgb


def test_z_scanline_spreadsheet():
    depth, _ = raster(
        [[93, 251, -22.807, 1], [198, 241, -20.129, 1], [125, 107, -21.815, 1]]
    )
    assert depth[109, 125] == pytest.approx(-21.8175, abs=0.00001)
    assert depth[109, 126] == pytest.approx(-21.79211, abs=0.00001)
    assert np.isneginf(depth[109, 127])


def test_barycentric_and_perspective():
    depth, rgb = raster([[0, 0, -2, 1], [4, 0, -2, 0.5], [0, 4, -2, 0.5]])
    # At (1,1), lambda=(1/2,1/4,1/4) and the interpolated 1/w is 3/4.
    assert_allclose(rgb[1, 1], [133, 33, 33])
    assert depth[1, 1] == pytest.approx(-8 / 3)
    _, rgb = raster([[0, 0, -2, 1], [4, 0, -4, 1], [0, 4, -4, 1]])
    assert_allclose(rgb[1, 1], [100, 50, 50])


def test_seam_and_clipped_depth():
    cam = Camera(
        eye=(0, 0, 0),
        target=(0, 0, -1),
        window=(-1, 1, -1, 1),
        projection="parallel",
        near=1,
        far=3,
    )
    obj = Object(obj="v -1 -1 -2\nv 1 -1 -2\nv 1 1 -2\nv -1 1 -2\nf 1 2 3\nf 1 3 4")
    r = Renderer(81, 81)
    r.render(Scene(objects=(obj,), camera=cam))
    assert (r.depth[:80, :80] == -2).all()
    crossing = Object(obj="v -1 -1 -4\nv 1 -1 -4\nv 0 1 1\nf 1 2 3")
    r.render(Scene(objects=(crossing,), camera=cam))
    mask = np.isfinite(r.depth)
    assert mask.any() and not mask.all()
    assert r.depth[mask].min() >= -3 and r.depth[mask].max() <= -1
    r.render(
        Scene(objects=(obj.model_copy(update={"position": (0, 0, 4)}),), camera=cam)
    )
    assert np.isneginf(r.depth).all()


def test_specular_inside_face():
    r = Renderer(320, 240)
    scene = demo("brilho")

    def red(mode):
        return int(r.render(scene.model_copy(update={"mode": mode})).rgb[120, 160, 0])

    assert red("phong") > red("gouraud") + 100


def test_phong_spreadsheet_g1471():
    frame = Renderer(320, 240).render(
        demo("planilha").model_copy(update={"mode": "phong"})
    )
    assert frame.stats["culled"] == 3
    assert_allclose(frame.rgb[0, 150], round(76.44528))
    assert_allclose(frame.rgb[0, 151], round(77.07234))


def test_gouraud_independent_of_viewport():
    scene = demo("planilha").model_copy(update={"mode": "gouraud"})
    small = Renderer(320, 240).render(scene)
    large = Renderer(639, 479).render(scene)
    assert_allclose(small.rgb, large.rgb[::2, ::2], atol=1)


@pytest.mark.parametrize("mode", MODES)
def test_parallel_and_visual(mode):
    scene = demo().model_copy(update={"mode": mode})
    single = Renderer(240, 180)
    multi = Renderer(240, 180, 4)
    ref = single.render(scene).rgb
    actual = multi.render(scene).rgb
    assert np.array_equal(ref, actual)
    assert np.array_equal(single.depth, multi.depth)
    assert np.array_equal(single.ids, multi.ids)
    assert set(np.unique(single.ids)) == {0, 1, 2, 3}
    path = Path(__file__).parent / "golden" / f"{mode}.png"
    delta = np.abs(np.asarray(Image.open(path)).astype(int) - actual)
    assert np.mean(delta) < 0.1
    assert np.mean(delta > 2) < 0.001


def test_intersecting_faces_change_depth_order():
    # In parallel projection the two depths exchange places halfway across.
    cam = Camera(
        eye=(0, 0, 0), target=(0, 0, -1), projection="parallel", window=(-1, 1, -1, 1)
    )
    a = Object(obj="v -1 -1 -1\nv 1 -1 -3\nv 0 1 -2\nf 1 2 3")
    b = Object(obj="v -1 -1 -3\nv 1 -1 -1\nv 0 1 -2\nf 1 2 3")
    r = Renderer(101, 101)
    for objects in ((a, b), (b, a)):
        r.render(Scene(objects=objects, camera=cam))
        assert_allclose(r.depth[70, [25, 50, 75]], [-1.5, -2, -1.5])


def test_texture_changes_with_perspective():
    scene = demo("textura")
    r = Renderer(320, 240)
    corrected = r.render(scene).rgb.copy()
    affine = r.render(scene.model_copy(update={"correct": False})).rgb
    assert np.count_nonzero(corrected != affine) > 500
