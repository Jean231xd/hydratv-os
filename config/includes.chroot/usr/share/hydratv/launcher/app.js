"use strict";
async function build() {
  const { apps } = await (await fetch("/api/apps")).json();
  const groups = {};
  apps.forEach((a) => (groups[a.group] ||= []).push(a));
  const rows = $("#rows"); rows.textContent = "";
  for (const [g, list] of Object.entries(groups)) {
    const h = document.createElement("div"); h.className = "row-title"; h.textContent = g;
    const row = document.createElement("div"); row.className = "row";
    list.forEach((a) => { const b = makeTile(a); b.addEventListener("click", () => openApp(a)); row.appendChild(b); });
    rows.append(h, row);
  }
  const first = document.querySelector(".tile"); if (first) first.focus();
}

async function openApp(a) {
  if (a.action === "store") { location.href = "/store.html"; return; }
  let r, j = {};
  try {
    r = await fetch("/api/launch", { method: "POST", headers: HDR, body: JSON.stringify({ id: a.id }) });
    j = await r.json().catch(() => ({}));
  } catch (_) { toast("No hay conexión con el servicio de HYDRA TV"); return; }
  if (!r.ok) toast(`${a.name}: ${j.error || "error " + r.status}`);
  else if (j.status === "started") toast(`Abriendo ${a.name}…`);
}

async function refresh() {
  try {
    const run = (await (await fetch("/api/running")).json()).running;
    document.querySelectorAll(".tile").forEach((t) => t.classList.toggle("on", run.includes(t.dataset.id)));
    const w = (await (await fetch("/api/wifi")).json()).ssid;
    $("#wifi").textContent = w ? "WiFi: " + w : "";
  } catch (_) {}
}
applyTheme().then(build).catch(() => {
  $("#rows").innerHTML = '<p class="err">No se pudo conectar con el servicio de HYDRA TV (hydratv-shelld).</p>';
});
setInterval(refresh, 5000);

// Bienvenida: solo la primera vez que se abre el lanzador en esta sesion
try { if (sessionStorage.getItem("hydratv-splash")) $("#splash").remove(); else sessionStorage.setItem("hydratv-splash", "1"); } catch (_) {}
