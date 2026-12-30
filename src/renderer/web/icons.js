const paths = {
  folder: "M2 6h8l2 3h10v11H2z M2 10h20",
  save: "M4 3h13l4 4v14H3V3z M8 3v6h8V3M7 21v-8h10v8",
  download: "M12 3v12m-5-5 5 5 5-5 M4 15v5h16v-5",
  layers: "m12 3 10 5-10 5L2 8z M2 12l10 5 10-5M2 16l10 5 10-5",
  plus: "M5 12h14 M12 5v14",
  curve: "M4 19Q5 6 19 5 M2 17h4v4H2z M17 3h4v4h-4z",
  edit: "M4 16 16 4l4 4L8 20H4z M14 6l4 4",
  pulse: "M2 12h5l3-8 4 16 3-8h5",
  wire: "M12 2 3 7v10l9 5 9-5V7z M3 7l9 5 9-5M12 12v10M12 2v10",
  flat: "M12 2 3 7v10l9 5 9-5V7z M3 7l9 5 9-5M12 12v10",
  smooth: "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0 M17 12a5 5 0 0 1-5 5",
  shine: "M14 3a9 9 0 1 0 7 9 M18 1v8m-4-4h8 M7 10v5m-2.5-2.5h5",
  split: "M3 4h18v16H3z M12 2v20",
  reset: "M4 11a8 8 0 1 1 1 6M4 4v7h7",
  orbit: "M20 9c7 4-4 11-14 7S5 6 11 7M16 4l4 5-6 1 M12 12v.1",
  mouse: "M5 9a7 7 0 0 1 14 0v6a7 7 0 0 1-14 0z M12 6v4",
  camera: "M3 7h4l2-3h6l2 3h4v13H3z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0",
  sun: "M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2",
  move: "M12 2v20M2 12h20M9 5l3-3 3 3M9 19l3 3 3-3M5 9l-3 3 3 3M19 9l3 3-3 3",
};
paths.box = paths.flat;
export function icons(root = document) {
  for (const node of root.querySelectorAll("[data-icon]")) {
    node.insertAdjacentHTML(
      "afterbegin",
      `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true"><path d="${paths[node.dataset.icon]}"/></svg>`,
    );
  }
}
