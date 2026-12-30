"""Run from the repository root. Each configuration has a fresh process."""

import argparse
import json
import platform
import runpy
import subprocess
import sys
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np


def peak_mib():
    if sys.platform == "win32":
        return None
    import resource

    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(rss / (1024**2 if sys.platform == "darwin" else 1024), 1)


def sample(fn, n):
    for _ in range(3):
        fn()
    times = []
    for _ in range(n):
        start = perf_counter()
        fn()
        times.append(1000 * (perf_counter() - start))
    return dict(
        median_ms=round(median(times), 4),
        p95_ms=round(float(np.percentile(times, 95)), 4),
        fps=round(1000 / np.mean(times), 2),
        peak_mib=peak_mib(),
    )


def frame(mode, threads, n):
    from renderer import Renderer, demo

    renderer = Renderer(960, 720, threads)
    scene = demo().model_copy(update={"mode": mode})

    def render():
        return renderer.render(scene)

    start = perf_counter()
    stats = render().stats
    cold = perf_counter() - start
    return dict(
        mode=mode,
        threads=threads,
        first_ms=round(cold * 1000, 2),
        faces=stats["faces"],
        triangles=stats["triangles"],
        **sample(render, n),
    )


def transform_case(version, n):
    from renderer.math3d import model, transform
    from renderer.mesh import revolve
    from renderer.scene import Object

    obj = Object(rotation=(10, 45, 30), position=(1, 2, 3), scale=1.5, slices=120)
    mesh = revolve(obj.profile, obj.slices, obj.axis)
    tris = np.vstack([mesh.faces[:, :3], mesh.faces[120:240][:, [0, 2, 3]]])
    vertices = mesh.vertices[tris]

    def batch():
        return transform(model(obj), mesh.vertices)[tris]

    if version == "original":
        # Read only the historical math module pinned to the audited commit.
        source = subprocess.check_output(
            [
                "git",
                "show",
                "4c43a3dd58b7658193e7e30b099a996e1dd10983:SoftwareRender/transformações_geometricas/transformacoes.py",
            ]
        )
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "original.py"
            path.write_bytes(source)
            old = runpy.run_path(str(path))["aplica_transformacao"]

        def legacy():
            return [old(t, obj.rotation, obj.position, obj.scale) for t in vertices]

        np.testing.assert_allclose(batch(), legacy(), atol=1e-12, rtol=0)
        fn = legacy
    else:
        fn = batch
    return dict(transform=version, triangles=len(tris), **sample(fn, n))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frames", type=int, default=40)
    parser.add_argument("--legacy", action="store_true", help="Requer o histórico Git")
    parser.add_argument("--case")
    parser.add_argument("--threads", type=int, default=1)
    args = parser.parse_args()
    if args.frames < 1:
        parser.error("Use ao menos um quadro.")
    if args.case:
        result = (
            transform_case(args.case, args.frames)
            if args.case in ("original", "batch")
            else frame(args.case, args.threads, args.frames)
        )
        print(json.dumps(result))
    else:
        cases = [
            (mode, n) for mode in ("wire", "flat", "gouraud", "phong") for n in (1, 4)
        ]
        if args.legacy:
            cases.extend([("original", 1), ("batch", 1)])
        print(
            json.dumps(
                dict(
                    system=platform.platform(),
                    python=platform.python_version(),
                    numpy=np.__version__,
                    frames=args.frames,
                )
            )
        )
        for case, threads in cases:
            subprocess.run(
                [
                    sys.executable,
                    "-u",
                    __file__,
                    "--case",
                    case,
                    "--threads",
                    str(threads),
                    "--frames",
                    str(args.frames),
                ],
                check=True,
            )
