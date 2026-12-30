import base64
from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from renderer import Renderer, Scene, demo
from renderer.mesh import load_obj
from renderer.scene import DEMOS, Camera, Material, Object
from renderer.shading import texture


@pytest.mark.parametrize(
    "cfg",
    [
        {"near": 0},
        {"near": 2, "far": 1},
        {"eye": (0, 0, 0)},
        {"eye": (0, 2, 0)},
        {"window": (1, 1, 0, 1)},
        {"dp": float("nan")},
        {"projection": "invalid"},
    ],
)
def test_camera_errors(cfg):
    with pytest.raises(ValueError):
        Camera(**cfg)


@pytest.mark.parametrize(
    "cfg",
    [
        {"slices": 2},
        {"slices": 3.7},
        {"profile": [(0, 0), (0, 1)]},
        {"profile": [(-1, 1), (1, 0)]},
        {"profile": [(1, 1), (1, 1)]},
        {"scale": 0},
        {"rotation": [0, 0, float("inf")]},
    ],
)
def test_object_errors(cfg):
    with pytest.raises(ValueError):
        Object(**cfg)


@pytest.mark.parametrize(
    "obj",
    [
        "",
        "v nan 1 0",
        "v 1 0 0\nf 1 1 1",
        "f 0 1 2",
        "v 0 0 0\nv 1 1 1\nv 2 2 2\nf 1 2 3",
        "v 0 0 0\nv 1 1 0\nv 1 0 0\nv 0 1 0\nf 1 2 3 4",
    ],
)
def test_invalid_obj(obj):
    with pytest.raises(ValueError):
        load_obj(obj)


def test_negative_obj_uv_and_texture():
    m = load_obj("v 0 0 0\nv 1 0 0\nv 1 1 0\nvt 0.5 0.75\nf -3/-1 -2/-1 -1/-1")
    assert m.faces.tolist() == [[0, 1, 2, 2]]
    assert m.uv[0, 0].tolist() == [0.5, 0.75]
    data = BytesIO()
    Image.new("RGB", (1, 1), "#00ff00").save(data, "PNG")
    tex = base64.b64encode(data.getvalue()).decode()
    assert texture(tex)[0, 0].tolist() == [0, 255, 0]
    scene = demo("textura")
    obj = scene.objects[0].model_copy(update={"material": Material(texture=tex)})
    frame = Renderer(100, 100).render(Scene(objects=(obj,)))
    assert frame.rgb[50, 50, 1] > 0
    assert frame.rgb[50, 50, 0] == frame.rgb[50, 50, 2] == 0
    with pytest.raises(ValueError):
        texture("../file")


@pytest.mark.parametrize("name", DEMOS)
def test_demo_roundtrip(name):
    scene = demo(name)
    assert Scene.model_validate_json(scene.model_dump_json()) == scene
    f = Renderer(160, 120).render(scene)
    assert f.stats["triangles"] > 0
    assert np.ptp(f.rgb[:, :, 0]) > 10


def test_limits():
    with pytest.raises(ValueError):
        Renderer(10000, 100)
    assert Scene().objects == ()
    with pytest.raises(ValueError):
        Material(shine=0)
    with pytest.raises(ValueError):
        Renderer(40, 40).render(
            Scene(objects=[Object()], camera=Camera(viewport=(0, 50, 0, 50)))
        )
