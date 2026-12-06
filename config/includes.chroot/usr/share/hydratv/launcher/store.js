"use strict";
const LABEL = { available: "Instalar", installing: "Instalando…", installed: "Instalada" };
let data = null;

function render() {
  const list = $("#list"), focusId = document.activeElement && document.activeElement.dataset.id;
  list.textContent = "";
  const back = makeTile({ id: "__back", name: "Volver", icon: "/icons/tv.svg" });
  back.addEventListener("click", () => (location.href = "/")); list.appendChild(back);
  data.apps.forEach((a) => {
    const t = makeTile(a, LABEL[a.state] || a.state.replace(/^error: /, "Error: "));
    t.classList.toggle("on", a.state === "installed");
    t.addEventListener("click", () => act(a)); list.appendChild(t);
  });
  $("#note").textContent = data.flatpak ? "" : "Instalador (flatpak) no disponible en este sistema.";
  (list.querySelector(`[data-id="${focusId}"]`) || list.firstChild).focus();
}

async function act(a) {
  if (a.state === "installed") {
    const r = await fetch("/api/launch", { method: "POST", headers: HDR, body: JSON.stringify({ id: "fp-" + a.id }) });
    if (!r.ok) toast((await r.json().catch(() => ({}))).error || "No se pudo abrir");
    return;
  }
  if (a.state === "installing") return;
  const r = await fetch("/api/install", { method: "POST", headers: HDR, body: JSON.stringify({ id: a.id }) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) toast(`${a.name}: ${j.error || "error " + r.status}`);
  else toast(`Instalando ${a.name}… (puede tardar varios minutos)`);
  load();
}

async function load() {
  try { data = await (await fetch("/api/store")).json(); render(); }
  catch (_) { $("#note").textContent = "Sin conexión con el servicio de HYDRA TV."; }
}
addEventListener("keydown", (e) => { if (e.key === "Escape" || e.key === "Backspace") location.href = "/"; });
applyTheme().then(load);
setInterval(() => { if (data && data.apps.some((a) => a.state === "installing")) load(); }, 3000);
