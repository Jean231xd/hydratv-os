#!/usr/bin/env python3
"""(OPCIONAL, ya no se usa) Genera un logo simple de HYDRA TV (PNG). Sobrescribe tu logo real; no lo ejecutes salvo que quieras el generico para el lanzador y la animacion de arranque.
Para usar tu propio logo, reemplaza config/includes.chroot/etc/hydratv/theme/logo.png
y config/includes.chroot/usr/share/plymouth/themes/hydratv/logo.png (o edita este script)."""
import os
from PIL import Image, ImageDraw, ImageFont
root = os.path.join(os.path.dirname(__file__), "..", "config", "includes.chroot")
def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
W, H = 640, 200
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((8, 30, 168, 170), 28, fill=(124, 92, 255, 255))
d.polygon([(66, 66), (66, 134), (124, 100)], fill=(255, 255, 255, 255))   # simbolo "play"
d.text((190, 46), "HYDRA", font=font(84), fill=(245, 247, 255, 255))
d.text((196, 148), "TV OS", font=font(30), fill=(154, 163, 199, 255))
for rel in ("etc/hydratv/theme/logo.png", "usr/share/plymouth/themes/hydratv/logo.png"):
    p = os.path.join(root, rel); os.makedirs(os.path.dirname(p), exist_ok=True); im.save(p); print("ok", rel)
