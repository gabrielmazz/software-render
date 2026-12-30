import subprocess
import sys

import numpy as np
from PIL import Image

from renderer import Renderer, demo


def test_offscreen(tmp_path):
    scene = demo("textura")
    source = tmp_path / "scene.json"
    source.write_text(scene.model_dump_json(), encoding="utf-8")
    path = tmp_path / "images" / "result.png"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "renderer",
            "--scene",
            str(source),
            "--output",
            str(path),
            "--width",
            "160",
            "--height",
            "120",
            "--threads",
            "2",
        ],
        check=True,
    )
    expected = Renderer(160, 120).render(scene)
    assert np.array_equal(np.asarray(Image.open(path)), expected.rgb)
