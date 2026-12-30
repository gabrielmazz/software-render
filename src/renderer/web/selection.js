// Keep editor feedback separate from the image used for PNG exports.
export function outline(frame, index) {
  const { canvas, ids } = frame;
  const { width, height } = canvas;
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, width, height);
  if (!frame.trace[index]) return;
  const layer = ctx.createImageData(width, height);
  const id = index + 1;
  for (let i = 0; i < ids.length; i++) {
    if (ids[i] !== id) continue;
    const x = i % width;
    const edge =
      x < 3 ||
      x >= width - 3 ||
      ids[i - 3] !== id ||
      ids[i + 3] !== id ||
      ids[i - width * 3] !== id ||
      ids[i + width * 3] !== id;
    const p = i * 4;
    layer.data[p] = 201;
    layer.data[p + 1] = 145;
    layer.data[p + 2] = 255;
    layer.data[p + 3] = edge ? 255 : 25;
  }
  ctx.putImageData(layer, 0, 0);
}

export function pick(event, frames) {
  for (const frame of frames) {
    const { canvas, ids } = frame;
    const box = canvas.getBoundingClientRect();
    // Undo object-fit: contain, including the centered margins.
    const scale = Math.min(
      box.width / canvas.width,
      box.height / canvas.height,
    );
    const x = Math.floor(
      (event.clientX - box.left - box.width / 2) / scale + canvas.width / 2,
    );
    const y = Math.floor(
      (event.clientY - box.top - box.height / 2) / scale + canvas.height / 2,
    );
    if (x < 0 || x >= canvas.width || y < 0 || y >= canvas.height) continue;
    const index = ids[y * canvas.width + x] - 1;
    if (index >= 0) return { index, scale, sample: frame.trace[index] };
  }
}

export function translation(hit, object, near) {
  const { screen, view, center_z } = hit.sample;
  const initial = [...object.position];
  // Invert the projection on the plane through the object's center.
  const w = screen[3][2] * Math.min(-near, center_z) + screen[3][3];
  return (dx, dy) => {
    const u = (dx * w) / (hit.scale * screen[0][0]);
    const v = (dy * w) / (hit.scale * screen[1][1]);
    object.position = initial.map(
      (p, i) => p + u * view[0][i] + v * view[1][i],
    );
  };
}
