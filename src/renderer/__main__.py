import argparse
from pathlib import Path

from PIL import Image

from renderer import Renderer, Scene, demo
from renderer.scene import DEMOS
from renderer.server import server


def main():
    parser = argparse.ArgumentParser(description="Vértice • Software Renderer")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--output", type=Path, help="Renderizar PNG sem abrir o editor")
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--height", type=int, default=720)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--demo", choices=DEMOS, default="atelier")
    source.add_argument("--scene", type=Path)
    parser.add_argument(
        "--mode",
        choices=["wire", "xray", "flat", "gouraud", "phong", "normals", "depth"],
    )
    args = parser.parse_args()
    try:
        if args.output:
            scene = (
                Scene.model_validate_json(args.scene.read_bytes())
                if args.scene
                else demo(args.demo)
            )
            if args.mode:
                scene = scene.model_copy(update={"mode": args.mode})
            frame = Renderer(args.width, args.height, args.threads).render(scene)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            Image.fromarray(frame.rgb).save(args.output, "PNG")
            print(args.output)
            return
        if args.scene or args.mode or args.demo != "atelier":
            parser.error(
                "Para renderizar uma cena específica, use --output arquivo.png."
            )
        with server(args.port, args.threads) as app:
            print(f"Editor em http://127.0.0.1:{app.server_port}", flush=True)
            app.serve_forever()
    except KeyboardInterrupt:
        pass
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
