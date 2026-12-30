import json
from threading import Thread

import pytest
from PIL import Image
from playwright.sync_api import expect, sync_playwright

from renderer.server import server


@pytest.fixture(scope="module")
def editor():
    with server(0) as http, sync_playwright() as automation:
        worker = Thread(target=http.serve_forever, daemon=True)
        worker.start()
        try:
            browser = automation.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page.set_default_timeout(15000)
            page.goto(f"http://127.0.0.1:{http.server_port}/")
            expect(page.locator("#frames img")).to_have_count(1, timeout=60000)
            yield page
            browser.close()
        finally:
            http.shutdown()
            worker.join()


def ready(page):
    expect(page.locator("#export")).to_be_enabled()
    expect(page.locator("#message")).to_be_hidden()


def test_editor(editor):
    editor.locator("#scenes").select_option("atelier")
    page = editor
    ready(page)
    original = page.locator("#frames img").get_attribute("src")
    page.locator("#objects button").nth(1).click()
    page.locator("#slices").fill("12")
    page.get_by_label("Posição Z").fill("0.5")
    page.get_by_label("Rotação (°) X").fill("15")
    page.locator("#projection").select_option("parallel")
    page.locator("[data-mode=wire]").click()
    ready(page)
    assert page.locator("#frames img").get_attribute("src") != original
    page.locator("#add").click()
    for x, y in [(164, 235), (220, 235), (235, 75), (164, 75)]:
        page.locator("#pad").click(position=dict(x=x, y=y))
    page.locator("#apply").click()
    expect(page.locator("#objects button")).to_have_count(4)
    page.locator("#axis").select_option("z")
    page.locator("[data-tab=camera]").click()
    page.get_by_label("Near", exact=True).fill("0")
    expect(page.locator("#message")).to_contain_text("near")
    expect(page.locator("#save")).to_be_disabled()
    page.get_by_label("Near", exact=True).fill("0.2")
    page.get_by_label("Viewport (px) u+").fill("835")
    page.locator("[data-tab=light]").click()
    page.get_by_label("Intensidade · Il R").fill("90")
    page.locator("#compare").click()
    expect(page.locator("#frames img")).to_have_count(3)
    ready(page)
    page.locator("#pipeline").click()
    expect(page.locator("#timings meter")).to_have_count(5)
    page.locator("#metricMode").select_option(label="Gouraud")
    expect(page.locator("#trace")).to_contain_text("Gouraud")
    expect(page.locator("#matrices")).to_contain_text("Local → mundo")
    page.keyboard.press("Escape")
    with page.expect_download() as png:
        page.locator("#export").click()
    assert Image.open(png.value.path()).size == (2880, 720)
    with page.expect_download() as saved:
        page.locator("#save").click()
    scene = json.loads(saved.value.path().read_text())
    assert scene["objects"][1]["slices"] == 12
    assert scene["objects"][1]["position"][2] == 0.5
    assert scene["objects"][-1]["axis"] == "z"
    assert scene["light"]["intensity"][0] == 90
    assert scene["camera"]["viewport"][1] == 835
    page.locator("#scenes").select_option("prisma")
    ready(page)
    page.locator("#file").set_input_files(
        {
            "name": "cena.json",
            "mimeType": "application/json",
            "buffer": saved.value.path().read_bytes(),
        }
    )
    expect(page.locator("#objects button")).to_have_count(4)
    page.locator("#file").set_input_files(
        {"name": "bad.obj", "mimeType": "text/plain", "buffer": b"f 1 2 3"}
    )
    expect(page.locator("#message")).to_contain_text("OBJ")
    expect(page.locator("#objects button")).to_have_count(4)


@pytest.mark.parametrize("width,height", [(360, 800), (820, 1080), (1280, 720)])
def test_layout(editor, width, height):
    editor.set_viewport_size(dict(width=width, height=height))
    editor.locator("#scenes").select_option("atelier")
    ready(editor)
    assert editor.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert editor.locator("#stage").bounding_box()["y"] < height / 2


def test_empty_obj_keeps_demo(editor):
    editor.locator("#scenes").select_option("prisma")
    ready(editor)
    editor.locator("#file").set_input_files(
        {"name": "empty.obj", "mimeType": "text/plain", "buffer": b""}
    )
    expect(editor.locator("#message")).to_contain_text("OBJ vazio")
    expect(editor.locator("#objects button")).to_have_count(1)


def test_material_and_camera_controls(editor):
    editor.set_viewport_size({"width": 1280, "height": 800})
    editor.locator("#scenes").select_option("brilho")
    ready(editor)
    editor.locator("#inspector summary").click()
    editor.get_by_label("Ambiente · Ka R").fill("0.25")
    editor.get_by_label("Difusa · Kd G").fill("0.3")
    editor.get_by_label("Especular · Ks B").fill("0.75")
    editor.get_by_label("Expoente especular", exact=True).fill("2.15")
    editor.get_by_label("Textura", exact=True).select_option("checker")
    editor.locator("#frames").press("ArrowLeft")
    editor.locator("#frames").press("+")
    editor.locator("[data-tab=camera]").click()
    editor.get_by_label("Ponto focal Y").fill("0.4")
    editor.get_by_label("Vertical (View-up) Z").fill("0.1")
    editor.get_by_label("Distância ao plano").fill("4")
    editor.get_by_label("Far", exact=True).fill("90")
    editor.get_by_label("Janela x+").fill("2.5")
    ready(editor)
    with editor.expect_download() as saved:
        editor.locator("#save").click()
    scene = json.loads(saved.value.path().read_text())
    mat = scene["objects"][0]["material"]
    assert (mat["ka"][0], mat["kd"][1], mat["ks"][2], mat["shine"], mat["texture"]) == (
        0.25,
        0.3,
        0.75,
        2.15,
        "checker",
    )
    c = scene["camera"]
    assert c["eye"][0] > 0 and c["target"][1] == 0.4 and c["up"][2] == 0.1
    assert (c["window"][1], c["dp"], c["far"]) == (2.5, 4, 90)


def test_empty_start_create_drag_and_remove(editor):
    editor.reload()
    ready(editor)
    expect(editor.locator("#empty")).to_be_visible()
    expect(editor.locator("#objects button")).to_have_count(0)
    editor.locator("#create").click()
    for r, h in [(0, -1), (1, -1), (1, 1), (0, 1)]:
        editor.locator("#radius").fill(str(r))
        editor.locator("#level").fill(str(h))
        editor.locator("#point").click()
    editor.locator("#apply").click()
    ready(editor)
    expect(editor.locator("#empty")).to_be_hidden()
    editor.locator("#frames").scroll_into_view_if_needed()
    box = editor.locator("#frames").bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    editor.mouse.move(x, y)
    editor.mouse.down()
    editor.mouse.move(x + 60, y - 40, steps=5)
    editor.mouse.up()
    ready(editor)
    assert float(editor.get_by_label("Posição X").input_value()) > 0
    assert float(editor.get_by_label("Posição Y").input_value()) > 0
    editor.get_by_text("Remover objeto").click()
    ready(editor)
    expect(editor.locator("#empty")).to_be_visible()


@pytest.mark.parametrize("projection", ["parallel", "perspective"])
def test_select_and_drag_second_piece(editor, projection):
    import numpy as np

    from renderer import Renderer, demo

    editor.set_viewport_size({"width": 1440, "height": 900})
    editor.reload()
    editor.locator("#scenes").select_option("atelier")
    editor.locator("#projection").select_option(projection)
    ready(editor)
    scene = demo()
    scene = scene.model_copy(
        update={"camera": scene.camera.model_copy(update={"projection": projection})}
    )
    r = Renderer(960, 720)
    frame = r.render(scene)
    with editor.expect_download() as png:
        editor.locator("#export").click()
    assert np.array_equal(np.array(Image.open(png.value.path())), frame.rgb)
    y, x = np.argwhere(r.ids == 2).mean(axis=0).astype(int)
    assert r.ids[y, x] == 2
    box = editor.locator("#frames").bounding_box()
    scale = min(box["width"] / 960, box["height"] / 720)
    left = box["x"] + box["width"] / 2 + (x - 480) * scale
    top = box["y"] + box["height"] / 2 + (y - 360) * scale
    editor.mouse.move(left, top)
    editor.mouse.down()
    expect(editor.locator('#objects [aria-pressed="true"]')).to_have_text("Vaso baixo")
    assert (
        editor.locator("#frames canvas").evaluate(
            "(el,p)=>el.getContext('2d').getImageData(p[0],p[1],1,1).data[3]",
            [int(x), int(y)],
        )
        > 0
    )
    editor.mouse.move(left + 50, top, steps=4)
    editor.mouse.up()
    ready(editor)
    with editor.expect_download() as saved:
        editor.locator("#save").click()
    data = json.loads(saved.value.path().read_text())
    assert data["camera"]["eye"] == list(scene.camera.eye)
    assert data["objects"][0]["position"] == list(scene.objects[0].position)
    assert data["objects"][1]["position"][0] > scene.objects[1].position[0]
