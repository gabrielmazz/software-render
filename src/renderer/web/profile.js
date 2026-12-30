const $ = (id) => document.getElementById(id);
let points = [],
  history = [],
  extent = 2,
  drag = null,
  done;
const pad = $("pad");
function draw(svg, profile, width, height, scale, center) {
  const path = profile.map(([r, h]) => [
    width / 2 + r * scale,
    height / 2 - (h - center) * scale,
  ]);
  const reflected = path.map(([x, y]) => [width - x, y]);
  const shape = [...path, ...reflected.reverse()].join(" ");
  svg.innerHTML =
    `<line x1="${width / 2}" x2="${width / 2}" y2="${height}" stroke="#8797a8" stroke-dasharray="4 4"/>
 <polygon points="${shape}" fill="#bf94ff12" stroke="#bf94ff66" stroke-width="1"/>
 <polyline points="${path.join(" ")}" fill="none" stroke="#bf94ff" stroke-width="1.8"/>` +
    path
      .map(
        ([x, y]) =>
          `<circle cx="${x}" cy="${y}" r="${width === 320 ? 3.6 : 2.4}" stroke="#21152d" fill="#e5cff7"/>`,
      )
      .join("");
}
export function silhouette(obj) {
  if (obj.obj)
    return '<svg width="30" height="34" viewBox="0 0 24 24"><path d="m12 2 10 6-2 10-8 5-9-5L2 8z" fill="#9da9bb"/></svg>';
  const profile = obj.profile,
    heights = profile.map((p) => p[1]);
  const top = Math.max(...heights),
    bottom = Math.min(...heights);
  const scale = Math.min(
    14 / Math.max(...profile.map((p) => p[0])),
    30 / (top - bottom),
  );
  const path = profile.map(([r, h]) => [
    15 + r * scale,
    17 - (h - (top + bottom) / 2) * scale,
  ]);
  const shape = [...path, ...path.map(([x, y]) => [30 - x, y]).reverse()];
  return `<svg width="30" height="34"><polygon points="${shape.join(" ")}" fill="${obj.material.color}" stroke="${obj.material.color}"/></svg>`;
}
export function preview(profile) {
  const heights = profile.map((p) => p[1]),
    top = Math.max(...heights),
    bottom = Math.min(...heights);
  draw(
    $("profile"),
    profile,
    220,
    196,
    Math.min(95 / Math.max(...profile.map((p) => p[0])), 168 / (top - bottom)),
    (top + bottom) / 2,
  );
}
function redraw() {
  draw(pad, points, 320, 320, 145 / extent, 0);
  $("undo").disabled = !history.length;
  $("notice").textContent =
    points.length + " pontos · eixo central · raio até " + extent;
}
function coords(event) {
  const p = new DOMPoint(event.clientX, event.clientY).matrixTransform(
    pad.getScreenCTM().inverse(),
  );
  return [
    Math.max(0, Math.min(145, p.x - 160)),
    Math.max(-145, Math.min(145, 160 - p.y)),
  ].map((n) => +((n * extent) / 145).toFixed(2));
}
pad.onpointerdown = (e) => {
  const [r, h] = coords(e);
  history.push(structuredClone(points));
  drag = points.findIndex(
    ([x, y]) => Math.hypot(x - r, y - h) < 0.055 * extent,
  );
  if (drag === -1) drag = points.push([r, h]) - 1;
  pad.setPointerCapture(e.pointerId);
  redraw();
};
pad.onpointermove = (e) => {
  if (drag === null) return;
  points[drag] = coords(e);
  redraw();
};
pad.onlostpointercapture = () => {
  drag = null;
};
$("undo").onclick = () => {
  points = history.pop();
  redraw();
};
$("clear").onclick = () => {
  history.push(points);
  points = [];
  redraw();
};
$("point").onclick = () => {
  const r = $("radius").valueAsNumber,
    h = $("level").valueAsNumber;
  if (!(r >= 0 && r <= 1e5 && Math.abs(h) <= 1e5))
    return ($("notice").textContent = "Verifique o raio e a altura.");
  history.push(structuredClone(points));
  extent = Math.max(extent, r, Math.abs(h));
  points.push([r, h]);
  redraw();
};
$("apply").onclick = () => {
  if (
    points.length < 2 ||
    points.length > 256 ||
    !points.some((p) => p[0] > 0) ||
    points.some((p, i) => i && p.join() == points[i - 1].join())
  ) {
    $("notice").textContent =
      "Use de 2 a 256 pontos, sem repetir os vizinhos e com algum raio positivo.";
    return;
  }
  done(points);
  $("sketch").close();
};
export function sketch(initial, callback) {
  done = callback;
  points = structuredClone(initial);
  extent = Math.max(2, ...points.flat().map(Math.abs));
  history = [];
  redraw();
  $("sketch").showModal();
}
