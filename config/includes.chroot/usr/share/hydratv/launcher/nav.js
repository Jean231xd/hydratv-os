"use strict";
// Utilidades compartidas: tema, iconos, tiles, navegacion con flechas.
const $ = (s) => document.querySelector(s);
const HDR = { "Content-Type": "application/json", "X-HydraTV": "1" };

function toast(msg) {
  const t = $("#toast"); t.textContent = msg; t.classList.add("show");
  clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove("show"), 3500);
}

async function applyTheme() {
  const t = await (await fetch("/api/theme")).json();
  const r = document.documentElement.style;
  r.setProperty("--accent", t.accent); r.setProperty("--bg-from", t.bg_from); r.setProperty("--bg-to", t.bg_to);
  if (t.background_image) document.body.style.background =
    `linear-gradient(#0008,#000a),url("${t.background_image}") center/cover fixed`;
  document.title = t.name;
  const nm = $("#name"); if (nm) nm.textContent = t.name;
  const img = $("#logo");
  if (img) { img.onload = () => { img.hidden = false; if (nm) nm.hidden = true; }; img.src = t.logo || ""; }
}

// Icono real de la app (imagen). Si falta, muestra la inicial del nombre.
function makeIcon(a) {
  const wrap = document.createElement("span"); wrap.className = "ic";
  const letter = () => { wrap.textContent = (a.name || "?")[0].toUpperCase(); wrap.classList.add("letter"); };
  if (a.icon && a.icon.startsWith("/")) {
    const img = document.createElement("img"); img.alt = ""; img.draggable = false;
    img.onerror = () => { img.remove(); letter(); };
    img.src = a.icon; wrap.appendChild(img);
  } else letter();
  return wrap;
}

function makeTile(a, label) {
  const b = document.createElement("button"); b.className = "tile"; b.dataset.id = a.id;
  b.appendChild(makeIcon(a));
  const nm = document.createElement("span"); nm.className = "nm"; nm.textContent = a.name; b.appendChild(nm);
  if (label) { const s = document.createElement("span"); s.className = "sub"; s.textContent = label; b.appendChild(s); }
  b.addEventListener("mouseenter", () => b.focus());
  return b;
}

function move(dir) {
  const tiles = [...document.querySelectorAll(".tile")];
  const cur = document.activeElement.classList.contains("tile") ? document.activeElement : tiles[0];
  if (!cur) return;
  const c = cur.getBoundingClientRect(), cx = c.left + c.width / 2, cy = c.top + c.height / 2;
  let best = null, bestScore = Infinity;
  for (const t of tiles) {
    if (t === cur) continue;
    const r = t.getBoundingClientRect(), dx = r.left + r.width / 2 - cx, dy = r.top + r.height / 2 - cy;
    const ok = dir === "ArrowRight" ? dx > 5 : dir === "ArrowLeft" ? dx < -5 : dir === "ArrowDown" ? dy > 5 : dy < -5;
    if (!ok) continue;
    const horiz = dir === "ArrowLeft" || dir === "ArrowRight";
    const score = (horiz ? Math.abs(dx) : Math.abs(dy)) + (horiz ? Math.abs(dy) : Math.abs(dx)) * 3;
    if (score < bestScore) { bestScore = score; best = t; }
  }
  (best || cur).focus();
}
addEventListener("keydown", (e) => {
  if (e.key.startsWith("Arrow")) { e.preventDefault(); move(e.key); }
});

function tick() { const c = $("#clock"); if (c) c.textContent = new Date().toLocaleTimeString("es-PE", { hour: "2-digit", minute: "2-digit" }); }
tick(); setInterval(tick, 10000);
