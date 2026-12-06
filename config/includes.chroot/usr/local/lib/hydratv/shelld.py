#!/usr/bin/env python3
"""hydratv-shelld: servidor local del lanzador de HYDRA TV.

- Sirve la interfaz HTML (solo en 127.0.0.1).
- Lanza SOLO apps definidas en apps.json / store.json (la web envia un "id", nunca un comando).
- Tienda: instala apps de una lista curada (store.json) desde Flathub con flatpak.
- Cambia de espacio de trabajo en sway: lanzador = 1, apps = 2.
"""
import json, os, re, shutil, subprocess, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HOST, PORT = "127.0.0.1", int(os.environ.get("HYDRATV_PORT", "8765"))
APPS_FILE = os.environ.get("HYDRATV_APPS", "/etc/hydratv/apps.json")
STORE_FILE = os.environ.get("HYDRATV_STORE", "/etc/hydratv/store.json")
THEME_FILE = os.environ.get("HYDRATV_THEME", "/etc/hydratv/theme.json")
THEME_DIR = os.environ.get("HYDRATV_THEME_DIR", "/etc/hydratv/theme")
WEB_DIR = os.environ.get("HYDRATV_WEB", "/usr/share/hydratv/launcher")
ALLOWED_HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"
ICON_DIRS = [os.path.expanduser("~/.local/share/flatpak/exports/share/icons/hicolor"),
             "/var/lib/flatpak/exports/share/icons/hicolor"]
ICON_SIZES = ["256x256", "128x128", "512x512", "scalable", "64x64", "48x48"]

running = {}       # id -> Popen
installing = {}    # id -> "running" | "error: ..."
lock = threading.Lock()
_inst_cache = (0.0, set())


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sway(*args):
    if shutil.which("swaymsg"):
        subprocess.run(["swaymsg", *args], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=False)


def expand(arg):
    return os.path.expandvars(os.path.expanduser(arg))


# ---------------- tienda (flatpak) ----------------
def store_apps():
    try:
        return load_json(STORE_FILE)["apps"]
    except (OSError, ValueError, KeyError):
        return []


def installed_flatpaks(force=False):
    """Conjunto de IDs flatpak instalados, o None si flatpak no existe."""
    global _inst_cache
    if not shutil.which("flatpak"):
        return None
    t, val = _inst_cache
    if not force and time.time() - t < 3:
        return val
    out = subprocess.run(["flatpak", "list", "--app", "--columns=application"],
                         capture_output=True, text=True).stdout
    val = {l.strip() for l in out.splitlines() if l.strip()}
    _inst_cache = (time.time(), val)
    return val


def all_apps():
    apps = list(load_json(APPS_FILE)["apps"])
    inst = installed_flatpaks() or set()
    extra = [{"id": "fp-" + s["id"], "group": "Aplicaciones", "name": s["name"],
              "icon": "/icon/" + s["flatpak"],
              "cmd": ["flatpak", "run", s["flatpak"]]}
             for s in store_apps() if s["flatpak"] in inst]
    idx = next((i for i, a in enumerate(apps) if a.get("action") == "store"), len(apps))
    return apps[:idx] + extra + apps[idx:]


def install_worker(sid, flatpak_id):
    try:
        subprocess.run(["flatpak", "remote-add", "--user", "--if-not-exists", "flathub", FLATHUB],
                       capture_output=True, text=True, timeout=120)
        r = subprocess.run(["flatpak", "install", "--user", "-y", "--noninteractive", "flathub", flatpak_id],
                           capture_output=True, text=True, timeout=3600)
        if r.returncode == 0:
            installed_flatpaks(force=True)
            with lock:
                installing.pop(sid, None)
        else:
            msg = (r.stderr or r.stdout or "fallo").strip().splitlines()[-1][:120]
            with lock:
                installing[sid] = "error: " + msg
    except Exception as e:               # noqa: BLE001
        with lock:
            installing[sid] = "error: " + str(e)[:120]


def start_install(sid):
    app = next((s for s in store_apps() if s["id"] == sid), None)
    if not app:
        return 404, {"error": "app desconocida"}
    if installed_flatpaks() is None:
        return 501, {"error": "flatpak no esta instalado en este sistema"}
    with lock:
        if installing.get(sid) == "running":
            return 200, {"status": "already-installing"}
        installing[sid] = "running"
    threading.Thread(target=install_worker, args=(sid, app["flatpak"]), daemon=True).start()
    return 200, {"status": "installing"}


def store_state():
    inst = installed_flatpaks()
    out = []
    for s in store_apps():
        with lock:
            st = installing.get(s["id"])
        if st == "running":
            state = "installing"
        elif st:
            state = st
        elif inst and s["flatpak"] in inst:
            state = "installed"
        else:
            state = "available"
        out.append({"id": s["id"], "name": s["name"], "desc": s.get("desc", ""),
                    "icon": "/icon/" + s["flatpak"], "state": state})
    return {"flatpak": inst is not None, "apps": out}


def find_icon(flatpak_id):
    if flatpak_id not in {s["flatpak"] for s in store_apps()}:
        return None
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", flatpak_id):
        return None
    for base in ICON_DIRS:
        for size in ICON_SIZES:
            for ext in ("png", "svg"):
                p = os.path.join(base, size, "apps", f"{flatpak_id}.{ext}")
                if os.path.isfile(p):
                    return p
    return None


# ---------------- lanzar apps ----------------
def watch(app_id, proc):
    proc.wait()
    with lock:
        if running.get(app_id) is proc:
            del running[app_id]
        none_left = not running
    if none_left:
        sway("workspace", "number", "1")


def go_home():
    with lock:
        procs = list(running.values())
    for p in procs:
        try:
            p.terminate()
        except OSError:
            pass
    sway("workspace", "number", "1")


def launch(app_id):
    app = next((a for a in all_apps() if a["id"] == app_id), None)
    if not app:
        return 404, {"error": "app desconocida"}
    if app.get("action") == "home":
        go_home()
        return 200, {"status": "home"}
    if "cmd" not in app:
        return 400, {"error": "esta opcion no lanza ningun programa"}
    with lock:
        proc = running.get(app_id)
        if proc and proc.poll() is None:
            sway("workspace", "number", "2")
            return 200, {"status": "already-running"}
    cmd = [expand(a) for a in app["cmd"]]
    if not shutil.which(cmd[0]):
        return 501, {"error": f"'{cmd[0]}' no esta instalado en este sistema"}
    sway("workspace", "number", "2")
    try:
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError as e:
        sway("workspace", "number", "1")
        return 500, {"error": str(e)}
    with lock:
        running[app_id] = proc
    threading.Thread(target=watch, args=(app_id, proc), daemon=True).start()
    return 200, {"status": "started"}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=WEB_DIR, **kw)

    def host_ok(self):
        return self.headers.get("Host", "") in ALLOWED_HOSTS

    def translate_path(self, path):
        p = urlparse(path).path
        if p.startswith("/theme/"):
            rel = os.path.normpath(p[len("/theme/"):]).lstrip("/\\")
            if rel.startswith(".."):
                return "/nonexistent-hydratv"
            return os.path.join(THEME_DIR, rel)
        return super().translate_path(path)

    def send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.host_ok():
            return self.send_error(403)
        p = urlparse(self.path).path
        if p == "/api/apps":
            apps = [{k: v for k, v in a.items() if k != "cmd"} for a in all_apps()]
            return self.send_json(200, {"apps": apps})
        if p == "/api/theme":
            return self.send_json(200, load_json(THEME_FILE))
        if p == "/api/running":
            with lock:
                return self.send_json(200, {"running": sorted(running)})
        if p == "/api/store":
            return self.send_json(200, store_state())
        if p == "/api/wifi":
            ssid = ""
            if shutil.which("nmcli"):
                out = subprocess.run(["nmcli", "-t", "-f", "ACTIVE,SSID", "dev", "wifi"],
                                     capture_output=True, text=True).stdout
                for line in out.splitlines():
                    if line.startswith("yes:"):
                        ssid = line[4:]
            return self.send_json(200, {"ssid": ssid})
        if p.startswith("/icon/"):
            f = find_icon(p[len("/icon/"):])
            if not f:
                return self.send_error(404)
            with open(f, "rb") as fh:
                body = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "image/svg+xml" if f.endswith(".svg") else "image/png")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        return super().do_GET()

    def do_POST(self):
        # Cabecera propia => CORS preflight: una web externa no puede disparar acciones.
        if not self.host_ok() or self.headers.get("X-HydraTV") != "1":
            return self.send_error(403)
        path = urlparse(self.path).path
        if path not in ("/api/launch", "/api/install"):
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            app_id = str(json.loads(self.rfile.read(n) or b"{}")["id"])
        except (ValueError, KeyError):
            return self.send_json(400, {"error": "peticion invalida"})
        code, obj = launch(app_id) if path == "/api/launch" else start_install(app_id)
        self.send_json(code, obj)

    def log_message(self, *a):
        pass


def main():
    srv = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"hydratv-shelld escuchando en http://{HOST}:{PORT}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
