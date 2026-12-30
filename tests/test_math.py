import numpy as np
import pytest
from numpy.testing import assert_allclose

from renderer.math3d import mapping, model, projection, transform, view
from renderer.mesh import normals, revolve
from renderer.scene import Camera, Object


@pytest.mark.parametrize(
    "kind,window,expected",
    [
        ("perspective", (-8, 8, -6, 6), [151.91423, 340.49668]),
        ("parallel", (-20, 20, -15, 15), [156.53971, 205.74232]),
    ],
)
def test_spreadsheet_projection(kind, window, expected):
    c = Camera(
        eye=(25, 15, 80), target=(20, 10, 25), dp=40, projection=kind, window=window
    )
    v = view(c)
    assert_allclose(v[:3, 3], [-17.65447, -7.55108, -82.95361], atol=1e-5)
    assert_allclose(v[:3, :3] @ v[:3, :3].T, np.eye(3), atol=1e-12)
    p = mapping(window, (0, 319, 0, 239)) @ projection(c) @ v @ [21.2, 0.7, 42.3, 1]
    assert_allclose(p[:2] / p[3], expected, atol=1e-5)
    assert p[2] == pytest.approx(-39.02426, abs=1e-5)


def test_asymmetric_window():
    m = mapping((1, 4, 3, 9), (10, 20, 11, 32))
    assert_allclose(m @ [1, 3, -2, 1], [10, 32, -2, 1])
    assert_allclose(m @ [4, 9, -2, 1], [20, 11, -2, 1])


@pytest.mark.parametrize(
    "angles,expected",
    [((90, 0, 0), (4, 1, 6)), ((0, 90, 0), (4, 5, 2)), ((0, 0, 90), (0, 5, 6))],
)
def test_transform(angles, expected):
    m = model(Object(rotation=angles, position=(2, 3, 4), scale=2))
    assert_allclose(transform(m, np.ones((1, 3)))[0], expected, atol=1e-12)


@pytest.mark.parametrize("count", [4, 10, 20, 30, 40, 120])
@pytest.mark.parametrize("axis", list("xyz"))
def test_revolution(count, axis):
    mesh = revolve(((0, -1), (1, -1), (1, 1), (0, 1)), count, axis)
    assert len(mesh.vertices) == 2 * count + 2
    assert len(mesh.faces) == 3 * count
    n, avg = normals(mesh.vertices, mesh.faces)
    assert_allclose(np.linalg.norm(avg, axis=1), 1)
    assert (np.sum(n * mesh.vertices[mesh.faces[:, 0]], axis=1) > 0).all()


def test_closed_profile_weld_and_orientation():
    profile = ((1, -1), (2, -1), (2, 1), (1, 1), (1, -1))
    for curve in (profile, profile[::-1]):
        mesh = revolve(curve, 12, "y")
        assert len(mesh.vertices) == 48
        face, avg = normals(mesh.vertices, mesh.faces)
        assert_allclose(
            avg[0, 1], -1 / np.sqrt(1 + np.cos(np.pi / 12) ** 2), atol=1e-10
        )
        assert face[0, 1] < 0
        assert mesh.faces[-1, 2] == mesh.faces[0, 0]
        assert mesh.uv[-1, 2, 1] == 1 and mesh.uv[0, 0, 1] == 0
