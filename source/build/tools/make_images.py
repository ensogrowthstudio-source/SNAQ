#!/usr/bin/env python3
"""A4: imagini optimizate pentru mobil. Sursa: motion/layers/<slug>/ (A3) + src/site/src/img.
Scrie in build/img/ : hero (600/1000, avif+webp), straturi (mic/mare, avif+webp), poze mici, logo.
Metadate (dimensiuni reale, bbox burger) in build/img/meta.json. Se reface doar daca sursa e mai noua."""
import json, io, sys
from pathlib import Path
from PIL import Image
import numpy as np

B = Path(__file__).resolve().parent.parent
ROOT = B.parent
OUT = B / "img"
SLUGS = ["double-bacon", "double-el-chapo", "italian-beef-roll"]
AVIF_Q, WEBP_Q = 60, 80

def save(im, p, fmt):
    p.parent.mkdir(parents=True, exist_ok=True)
    if fmt == "avif": im.save(p, "AVIF", quality=AVIF_Q, speed=4)
    else: im.save(p, "WEBP", quality=WEBP_Q, method=6)
    return p.stat().st_size

def resized(im, w):
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)

meta = {"hero": {}, "layers": {}, "misc": {}}
for s in SLUGS:
    src = ROOT / "motion/layers" / s
    im = Image.open(src / "hero_cut.webp").convert("RGBA")
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 40)
    meta["hero"][s] = {"w": im.width, "h": im.height,
        "bbox": [xs.min() / im.width, ys.min() / im.height, (xs.max() + 1) / im.width, (ys.max() + 1) / im.height]}
    sizes = {}
    for w in (600, 1000):
        v = im if w == im.width else resized(im, w)
        for f in ("avif", "webp"):
            sizes[f"{w}.{f}"] = save(v, OUT / s / f"hero-{w}.{f}", f)
    meta["hero"][s]["bytes"] = sizes
    L = json.loads((src / "layers.json").read_text())
    ls = []
    for l in L["layers"]:
        k = l["index"]; li = Image.open(src / l["file"]).convert("RGBA")
        small = max(300, round(li.width * 0.6))
        e = {"k": k, "w": li.width, "h": li.height, "ws": small}
        for tag, v in (("", li), ("-s", resized(li, small))):
            for f in ("avif", "webp"):
                e[f"b{tag}.{f}"] = save(v, OUT / s / f"layer_{k:02d}{tag}.{f}", f)
        ls.append(e)
    meta["layers"][s] = ls
    print(s, "ok", sum(e["b.avif"] + e["b-s.avif"] for e in ls) // 1024, "KB avif layers")

# poze mici (sectiuni de jos) + logo
IMG = ROOT / "src/site/src/img"
for name, w in (("press", 274), ("assemble", 274), ("local", 748)):
    im = Image.open(IMG / f"{name}.jpg").convert("RGB")
    meta["misc"][name] = {"w": im.width, "h": im.height, "bytes": save(im, OUT / f"{name}.webp", "webp")}
logo = Image.open(IMG / "logo.png").convert("RGBA")
for w in (108,):
    save(resized(logo, w), OUT / f"logo-{w}.webp", "webp")
(OUT / "meta.json").write_text(json.dumps(meta, indent=1))
print("meta.json scris")
