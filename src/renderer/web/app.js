import { icons } from "./icons.js";
import { silhouette, preview, sketch } from "./profile.js";
import { inspect } from "./inspector.js";
import {
  update,
  controls,
  monitor,
  validate,
  error,
  download,
} from "./viewport.js";

const $ = (id) => document.getElementById(id);
icons();
const { demos, defaults, viewport, limit } = await (
  await fetch("/editor")
).json();
for (const [key, value] of Object.entries(demos))
  $("scenes").add(new Option(value.name, key));

const custom = new Option("Minha cena", "custom");
custom.disabled = true;
$("scenes").add(custom);
function showCustom(name) {
  custom.textContent = name;
  $("scenes").value = "custom";
}
let scene,
  initialCamera,
  index = 0,
  tab = "object",
  compare = false,
  lastMode = "phong";
const current = () => scene.objects[index];
const render = () => update(scene, compare, index);
function inspector() {
  for (const button of document.querySelectorAll("[data-tab]"))
    button.setAttribute("aria-pressed", button.dataset.tab === tab);
  inspect(scene, index, tab, viewport, render, refresh, () => {
    scene.objects.splice(index, 1);
    if (!scene.objects.length) {
      scene.name = "Cena vazia";
      $("scenes").value = "empty";
    }
    index = 0;
    refresh();
  });
}
function refresh(redraw = true) {
  $("objects").replaceChildren();
  scene.objects.forEach((o, i) => {
    const button = document.createElement("button");
    button.innerHTML = silhouette(o) + "<span></span><i></i>";
    button.querySelector("span").textContent = o.name;
    button.querySelector("i").style.background = o.material.color;
    button.setAttribute("aria-pressed", index === i);
    button.onclick = () => {
      index = i;
      tab = "object";
      refresh();
    };
    $("objects").append(button);
  });
  const obj = current();
  $("add").disabled = scene.objects.length >= 24;
  $("lathe").hidden = !obj || !!obj.obj;
  $("hint").hidden = !obj;
  $("compare").disabled = !obj;
  if (!obj) compare = false;
  if (obj && !obj.obj) {
    preview(obj.profile);
    $("axis").value = obj.axis;
    $("steps").value = $("slices").value = obj.slices;
  }
  $("projection").value = scene.camera.projection;
  $("compare").setAttribute("aria-pressed", compare);
  for (const b of document.querySelectorAll("[data-mode]"))
    b.setAttribute("aria-pressed", !compare && b.dataset.mode === scene.mode);
  const diagnostic = ["depth", "normals", "xray"].includes(scene.mode);
  if (!diagnostic) lastMode = scene.mode;
  $("diagnosis").value = diagnostic ? scene.mode : "";
  inspector();
  if (redraw) render();
}
function load(value) {
  scene = structuredClone(value);
  initialCamera = structuredClone(scene.camera);
  index = 0;
  compare = false;
  tab = "object";
  lastMode = "phong";
  refresh();
}
$("scenes").onchange = (e) => load(demos[e.target.value]);
$("projection").onchange = (e) => {
  scene.camera.projection = e.target.value;
  render();
};
$("reset").onclick = () => {
  scene.camera = structuredClone(initialCamera);
  refresh();
};
$("diagnosis").onchange = (e) => {
  scene.mode = e.target.value || lastMode;
  compare = false;
  refresh();
};
$("compare").onclick = () => {
  compare = !compare;
  refresh();
};
$("pipeline").onclick = () => monitor(index);
for (const b of document.querySelectorAll("[data-tab]"))
  b.onclick = () => {
    tab = b.dataset.tab;
    inspector();
  };
for (const b of document.querySelectorAll("[data-mode]"))
  b.onclick = () => {
    scene.mode = b.dataset.mode;
    compare = false;
    refresh();
  };
for (const b of document.querySelectorAll("[data-close]"))
  b.onclick = () => b.closest("dialog").close();
$("axis").onchange = (e) => {
  current().axis = e.target.value;
  render();
};
for (const id of ["slices", "steps"])
  $(id).oninput = (e) => {
    if (!e.target.value) return;
    current().slices = e.target.valueAsNumber;
    $(id === "steps" ? "slices" : "steps").value = current().slices;
    render();
  };
$("edit").onclick = () =>
  sketch(current().profile, (profile) => {
    current().profile = profile;
    refresh();
  });
function newObject(extra) {
  const obj = structuredClone(defaults);
  obj.material.color = "#a66bef";
  return {
    ...obj,
    slices: 24,
    scale: 1,
    name: "Peça " + (scene.objects.length + 1),
    ...extra,
  };
}
function add(obj) {
  if (!scene.objects.length) {
    scene.name = "Minha cena";
    showCustom(scene.name);
  }
  index = scene.objects.push(obj) - 1;
  tab = "object";
  refresh();
}
$("add").onclick = () => sketch([], (profile) => add(newObject({ profile })));
$("create").onclick = () => $("add").click();
$("save").onclick = () => {
  const blob = new Blob([JSON.stringify(scene)], { type: "application/json" });
  if (blob.size > limit)
    return error("Reduza as texturas para salvar até 6 MiB.");
  const url = URL.createObjectURL(blob);
  download(url, "cena.json");
  setTimeout(() => URL.revokeObjectURL(url), 1000);
};
$("open").onclick = () => $("file").click();
$("file").onchange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    if (file.size > limit) throw new Error("O arquivo deve ter até 6 MiB.");
    const text = await file.text();
    if (file.name.toLowerCase().endsWith(".obj")) {
      if (!text.trim()) throw new Error("Arquivo OBJ vazio.");
      const obj = newObject({ obj: text, name: file.name.slice(0, 64) });
      await validate(
        JSON.stringify({ ...scene, objects: [...scene.objects, obj] }),
      );
      add(obj);
    } else {
      const data = await validate(text);
      showCustom(data.name);
      load(data);
    }
  } catch (err) {
    error(err.message);
  }
  e.target.value = "";
};
controls(
  () => scene.camera,
  () => {
    if (tab === "camera") inspector();
    render();
  },
  (id) => {
    if (!scene.objects[id]) return;
    index = id;
    tab = "object";
    refresh(false);
    return current();
  },
  () => {
    const inputs = document.querySelectorAll(
      '#inspector [data-field="position"] input',
    );
    inputs.forEach(
      (input, i) => (input.value = +current().position[i].toFixed(4)),
    );
    render();
  },
);
load(demos.empty);
