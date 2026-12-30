import { outline, pick, translation } from "./selection.js";
let selected = 0;
const $ = (id) => document.getElementById(id);
const modes = { flat: "Constante", gouraud: "Gouraud", phong: "Phong" };
const frames = $("frames");
let queued,
  rendering = false,
  displayed = [],
  last,
  urls = [];

export function error(message) {
  $("message").hidden = false;
  $("message").className = "error";
  $("message").textContent = message;
}
async function post(path, body) {
  const response = await fetch(path, {
    method: "POST",
    body,
    headers: { "Content-Type": "application/json" },
  });
  if (!response.ok) throw new Error((await response.json()).error);
  return response;
}
export async function validate(body) {
  return (await post("/validate", body)).json();
}

async function render(body, mode) {
  const data = await (await post("/render", body)).arrayBuffer();
  const offset = 4 + new DataView(data).getUint32(0);
  const meta = JSON.parse(new TextDecoder().decode(data.slice(4, offset)));
  const end = offset + 4 + new DataView(data).getUint32(offset);
  const compressed = new Blob([data.slice(offset + 4, end)]).stream();
  const ids = new Uint8Array(
    await new Response(
      compressed.pipeThrough(new DecompressionStream("deflate")),
    ).arrayBuffer(),
  );
  const url = URL.createObjectURL(
    new Blob([data.slice(end)], { type: "image/png" }),
  );
  const image = new Image();
  image.src = url;
  image.alt = "Renderização · " + (modes[mode] || mode);
  await image.decode();
  const canvas = document.createElement("canvas");
  canvas.width = image.naturalWidth;
  canvas.height = image.naturalHeight;
  return { url, image, mode, canvas, ids, ...meta };
}
function present(results) {
  urls.forEach((url) => URL.revokeObjectURL(url));
  urls = results.map((r) => r.url);
  frames.replaceChildren();
  for (const r of results) {
    const figure = document.createElement("figure");
    figure.append(r.image, r.canvas);
    outline(r, selected);
    if (results.length > 1) {
      const caption = document.createElement("figcaption");
      caption.textContent = modes[r.mode];
      figure.append(caption);
    }
    frames.append(figure);
  }
  displayed = results;
  last = results.at(-1);
  const { stats } = last;
  $("size").textContent =
    last.image.naturalWidth + " × " + last.image.naturalHeight;
  const total = results.reduce((sum, r) => sum + r.stats.total, 0);
  $("time").title =
    "Estimativa a partir do tempo do motor. Na comparação, soma dos três modos.";
  $("time").textContent =
    (total * 1000).toFixed(1) + " ms · " + (1 / total).toFixed(1) + " FPS";
  $("geometry").textContent =
    stats.triangles.toLocaleString("pt-BR") + " triângulos";
  $("message").hidden = true;
  $("save").disabled = $("export").disabled = !!queued;
  const empty = last.trace.length === 0;
  $("empty").hidden = !empty;
  $("pipeline").disabled = !!queued || empty;
}
export async function update(scene, compare, index) {
  selected = index;
  queued = (compare ? Object.keys(modes) : [scene.mode]).map((mode) => [
    JSON.stringify({ ...scene, mode }),
    mode,
  ]);
  $("save").disabled = $("export").disabled = $("pipeline").disabled = true;
  if (rendering) return;
  rendering = true;
  try {
    while (queued) {
      const jobs = queued;
      queued = null;
      const results = [];
      try {
        for (const args of jobs) results.push(await render(...args));
        present(results);
      } catch (e) {
        results.forEach((r) => URL.revokeObjectURL(r.url));
        error(e.message);
      }
    }
  } finally {
    rendering = false;
  }
}
export function download(url, name) {
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
}
$("export").onclick = async () => {
  if (urls.length === 1) return download(urls[0], "vertice.png");
  const canvas = document.createElement("canvas");
  const width = last.image.naturalWidth;
  canvas.width = width * urls.length;
  canvas.height = last.image.naturalHeight;
  const ctx = canvas.getContext("2d");
  frames
    .querySelectorAll("img")
    .forEach((img, i) => ctx.drawImage(img, i * width, 0));
  download(canvas.toDataURL(), "comparacao.png");
};
export function monitor(index) {
  if (!last) return;
  const select = $("metricMode");
  select.replaceChildren(
    ...displayed.map((r, i) => new Option(modes[r.mode] || r.mode, i)),
  );
  select.hidden = displayed.length === 1;
  select.onchange = () => showTrace(displayed[select.selectedIndex], index);
  select.onchange();
  $("monitor").showModal();
}
function showTrace({ stats, trace, mode }, index) {
  const sample = trace[index];
  if (!sample) return;
  $("timings").innerHTML = [
    ["setup", "Preparação"],
    ["geometry", "Geometria"],
    ["lighting", "Luz e atributos"],
    ["clip", "Recorte"],
    ["raster", "Rasterização"],
  ]
    .map(
      ([k, label]) =>
        `<div class="row">${label}<meter max="${stats.total}" value="${stats[k]}"></meter>${(stats[k] * 1000).toFixed(2)} ms</div>`,
    )
    .join("");
  const rows = [
    (modes[mode] || mode) +
      " · " +
      (stats.total * 1000).toFixed(2) +
      " ms" +
      " · " +
      stats.faces +
      " faces · " +
      stats.culled +
      " descartadas · " +
      stats.outside +
      " fora",
    sample.name + " · " + sample.visible + " faces após o recorte",
  ];
  const fmt = (p) => p.map((n) => n.toFixed(3)).join("  ");
  if (sample.local) {
    rows.push("Primeiro vértice de uma face visível");
    for (const [k, label] of [
      ["local", "Local"],
      ["world", "Mundo"],
      ["camera", "Câmera"],
      ["homogeneous", "SRT homogêneo"],
      ["normal", "Normal da face"],
      ["light", "Direção da luz"],
      ["half", "Bissetriz"],
    ])
      rows.push(label + "  " + fmt(sample[k]));
    rows.push("Polígono em tela (px)", ...sample.polygon.map(fmt));
  }
  const pre = document.createElement("pre");
  pre.textContent = rows.join("\n");
  $("trace").replaceChildren(pre);
  $("matrices").textContent = [
    ["model", "Local → mundo"],
    ["view", "Mundo → câmera"],
    ["screen", "Projeção e viewport"],
  ]
    .map(([key, title]) => [title, ...sample[key].map(fmt)].join("\n"))
    .join("\n\n");
}
export function controls(camera, change, select, translated) {
  let drag;
  let pointer;
  const move = (a, b) => {
    const c = camera(),
      [x, y, z] = c.eye.map((v, i) => v - c.target[i]);
    const distance = Math.hypot(x, y, z);
    const yaw = Math.atan2(x, z) + a;
    const pitch = Math.max(
      -1.54,
      Math.min(1.54, Math.atan2(y, Math.hypot(x, z)) + b),
    );
    c.eye = [
      Math.cos(pitch) * Math.sin(yaw),
      Math.sin(pitch),
      Math.cos(pitch) * Math.cos(yaw),
    ].map((v, i) => c.target[i] + v * distance);
    change();
  };
  const zoom = (f) => {
    const c = camera(),
      w = c.window;
    c.window = w.map((v, i) => v + ((v - w[i ^ 1]) * (f - 1)) / 2);
    change();
  };
  frames.onpointerdown = (e) => {
    if (!e.isPrimary || e.button !== 0) return;
    drag = null;
    const hit = pick(e, displayed);
    if (hit) {
      const obj = select(hit.index);
      if (!obj) return;
      selected = hit.index;
      displayed.forEach((frame) => outline(frame, selected));
      drag = translation(hit, obj, camera().near);
    }
    frames.setPointerCapture(e.pointerId);
    pointer = e;
  };
  frames.onpointermove = (e) => {
    if (!pointer) {
      frames.style.cursor = pick(e, displayed) ? "move" : "grab";
      return;
    }
    if (pointer.pointerId !== e.pointerId) return;
    if (drag) {
      drag(e.clientX - pointer.clientX, e.clientY - pointer.clientY);
      translated();
      return;
    }
    move(
      (pointer.clientX - e.clientX) * 0.01,
      (e.clientY - pointer.clientY) * 0.01,
    );
    pointer = e;
  };
  frames.onlostpointercapture = () => (pointer = null);
  frames.onwheel = (e) => {
    e.preventDefault();
    zoom(e.deltaY > 0 ? 1.1 : 1 / 1.1);
  };
  frames.onkeydown = (e) => {
    const keys = {
      ArrowLeft: [0.1, 0],
      ArrowRight: [-0.1, 0],
      ArrowUp: [0, 0.1],
      ArrowDown: [0, -0.1],
    };
    if (keys[e.key]) move(...keys[e.key]);
    else if (["+", "-", "="].includes(e.key))
      zoom(e.key === "-" ? 1.1 : 1 / 1.1);
    else return;
    e.preventDefault();
  };
}
