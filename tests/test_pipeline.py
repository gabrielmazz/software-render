import numpy as np
import pytest
from numpy.testing import assert_allclose

from renderer import Renderer, Scene
from renderer.clipping import clip_faces
from renderer.mesh import centers, normals
from renderer.scene import Camera, Light, Material, Object
from renderer.shading import directions, illuminate


def test_spreadsheet_lighting():
    vertices = np.array(
        [
            [21.2, 0.7, 42.3],
            [34.1, 3.4, 27.2],
            [18.8, 5.6, 14.6],
            [5.9, 2.9, 29.7],
            [20, 20.9, 31.6],
        ]
    )
    faces = np.array(
        [[0, 1, 4, 4], [1, 2, 4, 4], [2, 3, 4, 4], [3, 0, 4, 4], [0, 3, 2, 1]]
    )
    p = centers(vertices[faces])
    n, avg = normals(vertices, faces)
    eye = (25, 15, 80)
    assert_allclose(p[0], [20.6, 10.8, 36.95])
    assert_allclose(n[0], [0.66926, 0.37846, 0.63942], atol=1e-5)
    assert_allclose(avg[0], [0.08871, -0.1978, 0.97622], atol=1e-5)
    assert np.argsort(-np.linalg.norm(eye - p, axis=1)).tolist() == [2, 3, 1, 4, 0]
    light = Light(position=(70, 20, 35), ambient=(120,) * 3, intensity=(150,) * 3)
    mat = Material(ka=(0.4,) * 3, kd=(0.7,) * 3, ks=(0.5,) * 3, shine=2.15)
    light_dir, s, h = directions(p, eye, light)
    assert_allclose(h[0], [0.73771, 0.19033, 0.64773], atol=1e-5)
    assert_allclose(np.sum(s * n, axis=1) > 0, [True, False, False, True, False])
    assert_allclose(
        illuminate(n, light_dir, s, mat, light)[[0, 3], 0], [189.8586, 48], atol=1e-4
    )
    light_dir, s, _ = directions(vertices, eye, light)
    assert_allclose(
        illuminate(avg, light_dir, s, mat, light)[[0, 1, 3, 4], 0],
        [48, 138.94226, 48, 48],
        atol=0.001,
    )


def test_spreadsheet_clip():
    face = np.zeros((1, 4, 9))
    face[0, :, :3] = [
        [151.91423, 340.49668, -39.02426],
        [369.40309, 223.80133, -52.59439],
        [149.55639, -51.10739, -47.92374],
        [149.55639, -51.10739, -47.92374],
    ]
    out, count = clip_faces(
        face, np.eye(4), np.array([0.0, 319.0, 0.0, 239.0]), 1.0, 100.0, False
    )
    assert count[0] == 5
    assert_allclose(
        sorted(out[0, :5, 0]), [149.86411, 151.30312, 190.42738, 319, 319], atol=0.0001
    )


def triangle(z, color):
    return Object(
        obj="v -1 -1 0\nv 1 -1 0\nv 0 1 0\nf 1 2 3",
        position=(0, 0, z),
        material=Material(color=color),
    )


@pytest.mark.parametrize("mode", ["flat", "gouraud", "phong", "wire"])
def test_occlusion(mode):
    cam = Camera(eye=(0, 0, 5), dp=5, window=(-2, 2, -2, 2))
    red, blue = triangle(1, "#ff0000"), triangle(0, "#0000ff")
    renderer = Renderer(101, 101)

    def frame(*objects):
        return renderer.render(Scene(camera=cam, objects=objects, mode=mode)).rgb.copy()

    expected = frame(red)
    assert np.any(expected != expected[0, 0])
    assert np.array_equal(frame(red, blue), expected)
    assert np.array_equal(frame(blue, red), expected)
    if mode != "wire":
        assert renderer.depth[50, 50] == pytest.approx(-4)
        assert expected[50, 50, 0] > expected[50, 50, 2]


def test_material_exponent_and_per_channel_coefficients():
    light = Light(ambient=(120, 100, 80), intensity=(160, 200, 240))
    normal = np.array([[0.0, 0.0, 1.0]])
    toward = np.array([[np.sqrt(0.75), 0.0, 0.5]])
    for exponent in [1, 2.15, 10]:
        mat = Material(ka=(0.5, 0, 0), kd=(0, 0.25, 0), ks=(0, 0, 0.75), shine=exponent)
        actual = illuminate(normal, normal, toward, mat, light)
        assert_allclose(actual, [[60, 50, 180 * 0.5**exponent]])


def test_wire_culls_backface_even_when_other_modes_are_two_sided():
    obj = Object(obj="v -1 -1 0\nv 0 1 0\nv 1 -1 0\nf 1 2 3")
    r = Renderer(160, 120)
    scene = Scene(objects=(obj,), mode="wire", cull=False)
    assert r.render(scene).stats["culled"] == 1
    assert r.render(scene.model_copy(update={"mode": "xray"})).stats["culled"] == 0
