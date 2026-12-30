import { icons } from "./icons.js";
const panel = document.querySelector("#inspector");

export function inspect(scene, index, tab, viewport, update, refresh, remove) {
  if (!scene.objects.length && tab === "object") {
    panel.innerHTML =
      "<section><h2>Propriedades</h2><p>Crie uma peça ou abra um modelo OBJ para ajustar posição, rotação e material.</p></section>";
    return;
  }
  const obj = scene.objects[index],
    mat = obj?.material,
    c = scene.camera,
    light = scene.light;
  panel.replaceChildren();
  let section;
  function group(title, icon) {
    section = document.createElement("section");
    section.innerHTML = `<h2 data-icon="${icon}">${title}</h2>`;
    panel.append(section);
  }
  function field(title, html) {
    const row = document.createElement("div");
    row.className = "group";
    row.innerHTML = `<div class="label">${title}</div>` + html;
    section.append(row);
    return row;
  }
  function vector(label, target, key, axes = "XYZ", step = 0.1) {
    const names = typeof axes === "string" ? [...axes] : axes;
    const row = field(
      label,
      `<div class="values ${axes === "XYZ" ? "xyz" : ""}">` +
        names
          .map(
            (a, i) =>
              `<label>${a}<input aria-label="${label} ${a}" type="number" step="${step}" value="${+target[key][i].toFixed(4)}"></label>`,
          )
          .join("") +
        "</div>",
    );
    row.dataset.field = key;
    row.querySelectorAll("input").forEach(
      (input, i) =>
        (input.oninput = () => {
          if (Number.isFinite(input.valueAsNumber)) {
            target[key][i] = input.valueAsNumber;
            if (key === "viewport") c.viewport = target.viewport;
            update();
          }
        }),
    );
  }
  function single(label, target, key, type = "number", change = update) {
    const row = document.createElement("label");
    row.className = "row";
    row.textContent = label;
    const input = document.createElement("input");
    input.type = type;
    input.setAttribute("aria-label", label);
    if (type === "checkbox") input.checked = target[key];
    else input.value = target[key];
    input.step = "any";
    input.oninput = () => {
      if (type === "number" && !Number.isFinite(input.valueAsNumber)) return;
      target[key] =
        type === "checkbox"
          ? input.checked
          : type === "number"
            ? input.valueAsNumber
            : input.value;
      change();
    };
    row.append(input);
    section.append(row);
    return input;
  }
  function slider(label, target, key, min, max, step) {
    const input = single(label, target, key);
    const range = document.createElement("input");
    Object.assign(range, { type: "range", min, max, step, value: target[key] });
    range.setAttribute("aria-label", "Ajustar " + label);
    input.onchange = () => (range.value = target[key]);
    range.oninput = () => {
      target[key] = range.valueAsNumber;
      input.value = range.value;
      update();
    };
    section.append(range);
  }
  if (tab === "object") {
    group("Transformação", "move");
    vector("Posição", obj, "position");
    vector("Rotação (°)", obj, "rotation", "XYZ", 5);
    slider("Escala uniforme", obj, "scale", 0.05, 4, 0.05);
    group("Material", "smooth");
    const color = single("Cor base", mat, "color", "color");
    const hex = document.createElement("code");
    color.before(hex);
    hex.textContent = mat.color.toUpperCase();
    color.addEventListener(
      "input",
      () => (hex.textContent = mat.color.toUpperCase()),
    );
    color.onchange = refresh;
    slider("Expoente especular", mat, "shine", 1, 160, 1);
    const tex = field(
      "Textura",
      '<select aria-label="Textura"><option value="">Nenhuma</option><option value="checker">Xadrez</option><option value="file">Imagem PNG ou JPEG</option></select><input type="file" hidden accept="image/png,image/jpeg" aria-label="Escolher textura">',
    );
    const select = tex.querySelector("select"),
      file = tex.querySelector("input");
    select.value =
      mat.texture && mat.texture !== "checker" ? "file" : mat.texture;
    file.hidden = select.value !== "file";
    select.onchange = () => {
      file.hidden = select.value !== "file";
      if (file.hidden) {
        mat.texture = select.value;
        update();
      }
    };
    file.onchange = () => {
      if (!file.files.length) return;
      const reader = new FileReader();
      reader.onload = () => {
        mat.texture = reader.result.split(",")[1];
        update();
      };
      reader.readAsDataURL(file.files[0]);
    };
    const details = document.createElement("details");
    details.innerHTML = "<summary>Coeficientes RGB</summary>";
    section.append(details);
    section = details;
    for (const [key, label] of [
      ["ka", "Ambiente · Ka"],
      ["kd", "Difusa · Kd"],
      ["ks", "Especular · Ks"],
    ])
      vector(label, mat, key, "RGB", 0.05);
    group("Objeto", "box");
    const name = single("Nome", obj, "name", "text");
    name.maxLength = 64;
    name.onchange = refresh;
    const del = document.createElement("button");
    del.textContent = "Remover objeto";
    del.className = "wide";
    del.onclick = remove;
    section.append(del);
  } else if (tab === "camera") {
    group("Câmera", "camera");
    vector("Observador (VRP)", c, "eye");
    vector("Ponto focal", c, "target");
    vector("Vertical (View-up)", c, "up");
    single("Distância ao plano", c, "dp");
    single("Near", c, "near");
    single("Far", c, "far");
    group("Projeção e recorte", "split");
    vector("Janela", c, "window", ["x−", "x+", "y−", "y+"]);
    const view = { viewport: c.viewport || [...viewport] };
    vector("Viewport (px)", view, "viewport", ["u−", "u+", "v−", "v+"], 1);
    single("Correção de perspectiva", scene, "correct", "checkbox");
    const cull = single("Descartar faces traseiras", scene, "cull", "checkbox");
    if (["wire", "xray"].includes(scene.mode)) {
      cull.disabled = true;
      cull.checked = scene.mode === "wire";
    }
  } else {
    group("Luz pontual", "sun");
    vector("Posição da fonte", light, "position");
    vector("Intensidade · Il", light, "intensity", "RGB", 5);
    group("Ambiente", "layers");
    vector("Intensidade · Ila", light, "ambient", "RGB", 5);
    single("Cor do fundo", scene, "background", "color");
    single("Grade e sombras de apoio", scene, "studio", "checkbox");
  }
  icons(panel);
}
