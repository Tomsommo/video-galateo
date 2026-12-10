#!/usr/bin/env python3
"""Caroselli con copertina fotografica (dal 14 dic 2026).
Uso: python3 caroselli/crea_foto.py [AAAA-MM-GG ...]   (senza argomenti: tutti)
Foto in caroselli/foto/AAAA-MM-GG.jpg (1080x1350). Scrive caroselli/<data>/01..06.jpg
e aggiorna didascalie.json.
"""
import json, os, sys
from PIL import Image, ImageDraw
import crea
from crea import W, H, GOLD, BASE, SERIF, font, block, footer
from contenuti_foto import FOTO


def photo_cover(c):
    im = Image.open(os.path.join(BASE, "foto", f'{c["d"]}.jpg')).convert("RGB").resize((W, H))
    import numpy as np
    ys = np.linspace(0, 1, H)
    t = np.clip((ys - 0.28) / 0.60, 0, 1)
    alpha = (0.10 + 0.86 * t ** 1.15)[:, None, None]
    base = np.asarray(im, dtype=np.float32)
    tint = np.array([20, 34, 26], dtype=np.float32)
    im = Image.fromarray((base * (1 - alpha) + tint * alpha).astype("uint8"))
    d = ImageDraw.Draw(im)
    n = str(len(c["items"]))
    num = font(SERIF, 280)
    y0 = 810
    d.text((80, y0 - 40), n, font=num, fill=GOLD)
    nx = 80 + d.textlength(n, font=num) + 36
    y = block(d, c["t"], font(SERIF, 88), nx, y0 + 10, W - nx - 70, "#ffffff", 1.06)
    y = max(y, y0 + 270) + 30
    d.line((90, y, 230, y), fill=GOLD, width=3)
    block(d, c["sub"], font(SERIF, 50), 90, y + 30, W - 180, GOLD)
    footer(d, 1, dark=True)
    return im


def build(c):
    cc = dict(c, n=str(len(c["items"])), q=c["q2"])
    slides = [photo_cover(c), crea.intro(cc)] + [crea.item(cc, i, 3 + i) for i in range(len(cc["items"]))] + [crea.final(cc, 3 + len(cc["items"]))]
    out = os.path.join(BASE, c["d"])
    os.makedirs(out, exist_ok=True)
    for j, s in enumerate(slides, 1):
        s.save(os.path.join(out, f"{j:02d}.jpg"), quality=92)
    return {"titolo": f'{cc["n"]} {c["t"]}', "slide": len(slides), "didascalia": c["cap"]}


def main():
    only = set(sys.argv[1:])
    p = os.path.join(BASE, "didascalie.json")
    caps = json.load(open(p))
    for c in FOTO:
        if only and c["d"] not in only:
            continue
        caps[c["d"]] = build(c)
    json.dump(dict(sorted(caps.items())), open(p, "w"), ensure_ascii=False, indent=1)
    print(len(caps), "voci")


if __name__ == "__main__":
    main()
