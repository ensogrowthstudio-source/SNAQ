#!/usr/bin/env python3
"""Pagina /club/ (demo de experiență, 17.12.2026): o singură pagină, construită separat de v2.
Citește produsele și straturile, inlinează fonturile, GSAP, CSS și JS și scrie build/dist/club/index.html.
Imaginile vin din ../img/ (aceleași fișiere ca v2). v2, închis și alb nu se ating.
Rulează DUPĂ build_v5.py (care recreează build/dist)."""
import base64, json, re, unicodedata, html
from pathlib import Path

C = Path(__file__).resolve().parent          # source/club
S = C.parent                                 # source
B = S / "build"
OUT = B / "dist" / "club"
read = lambda p: Path(p).read_text(encoding="utf-8")
b64 = lambda p: base64.b64encode(Path(p).read_bytes()).decode()
E = lambda s: html.escape(str(s), quote=True)

P = json.loads(read(B / "products.v5.json"))
products = P["products"]

def slug_of(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")

promo = {p["name"]: p["slug"] for p in products}
items = []
for c in P["menu"]:
    for name, price in c["items"]:
        it = {"id": slug_of(name), "cat": c["cat"], "name": name, "price": float(str(price).replace(",", "."))}
        if name in promo: it["thumb"] = f"../img/{promo[name]}/thumb-128.webp"; it["hero"] = f"../img/{promo[name]}/hero-600.webp"
        items.append(it)
assert len({i["id"] for i in items}) == len(items), "id-uri duplicate"
assert all(promo[n] == slug_of(n) for n in promo), "slug != id"

K = 0.84   # straturile asamblate, puțin strânse (ca în v2): burgerul pare asamblat, nu plutind
burgers = []
asm = {}
for p in products:
    sl = p["slug"]; lj = json.loads(read(S / "motion/layers" / sl / "layers.json")); L = lj["layers"]
    assert len(L) == len(p["layers"]), f"{sl}: etichete != straturi"
    cyc = sum(a["assembled"]["cy"] for a in L) / len(L)
    lay = []
    for a, lab in zip(L, p["layers"]):
        ac = a["assembled"]; ex = a["exploded"]
        lay.append({"f": f"layer_{a['index']:02d}", "label": lab["label"],
                    "h": ac["h"], "a": {"cx": ac["cx"], "cy": round(cyc + (ac["cy"] - cyc) * K, 4), "w": ac["w"]},
                    "e": {"cx": ex["cx"], "cy": ex["cy"], "w": ex["w"]}})
    burgers.append({"slug": sl, "name": p["name"], "price": p["price"], "desc": p["desc"], "badge": p.get("badge", ""),
                    "aspect": lj["aspect"], "layers": lay, "glow": {"double-bacon": "248,176,24", "double-el-chapo": "236,112,36", "italian-beef-roll": "150,170,70"}[sl]})
    # pentru club.js (Burgerul tău, starea comenzii): aceleași coordonate ca SNAQ_ASM din v2
    x0 = min(l["a"]["cx"] - l["a"]["w"] / 2 for l in lay); x1 = max(l["a"]["cx"] + l["a"]["w"] / 2 for l in lay)
    hs = [a["assembled"]["h"] for a in L]
    y0 = min(l["a"]["cy"] - h / 2 for l, h in zip(lay, hs)); y1 = max(l["a"]["cy"] + h / 2 for l, h in zip(lay, hs))
    bw, bh = x1 - x0, y1 - y0
    asm[sl] = {"ar": round(bw * lj["aspect"] / bh, 4), "layers": [
        {"f": f"{l['f']}-s.webp", "l": round((l["a"]["cx"] - l["a"]["w"] / 2 - x0) / bw * 100, 2),
         "t": round((l["a"]["cy"] - h / 2 - y0) / bh * 100, 2), "w": round(l["a"]["w"] / bw * 100, 2)} for l, h in zip(lay, hs)]}

O = P["meta"]["order"]
DATA = {"burgers": burgers, "items": items,
        "cfg": {"whatsapp_number": O["whatsapp_number"], "free_delivery_min": O["free_delivery_min"], "pickup_address": O["pickup_address"],
                "upsell_ids": O["upsell_ids"], "links": P["meta"]["links"], "prime_line": P["meta"]["prime_line"]}}
assert DATA["cfg"]["whatsapp_number"] == "", "numărul nu intră în pagină până nu-l dă Eduard"

F = S / "src/site/src/fonts"
fonts = (f'@font-face{{font-family:"Anton";src:url(data:font/woff2;base64,{b64(F/"anton-400.woff2")}) format("woff2");font-weight:400;font-display:swap}}\n'
         f'@font-face{{font-family:"Archivo";src:url(data:font/woff2;base64,{b64(F/"archivo-400.woff2")}) format("woff2");font-weight:400;font-display:swap}}\n'
         f'@font-face{{font-family:"Archivo";src:url(data:font/woff2;base64,{b64(F/"archivo-700.woff2")}) format("woff2");font-weight:700;font-display:swap}}\n')
G = S / "motion/node_modules/gsap/dist"
gsap_js = read(G / "gsap.min.js") + "\n" + read(G / "ScrollTrigger.min.js") + "\n" + read(G / "CustomEase.min.js")
gsap_js = re.sub(r"//# sourceMappingURL=\S+", "", gsap_js)
logo = b64(S / "src/site/src/img/logo.png")

tpl = read(C / "page.html")
def put(t, key, val):
    assert t.count(key) == 1, f"{key}: {t.count(key)} apariții"
    return t.replace(key, val)
t = tpl
t = put(t, "/*FONTS*/", fonts)
t = put(t, "/*CSS*/", read(C / "page.css") + "\n" + read(B / "snippets/club.css") + "\n" + read(C / "light.css") + "\n" + read(C / "ai.css"))
t = put(t, "/*GSAP*/", gsap_js)
t = put(t, "/*DATA*/", "window.SNAQ_D=" + json.dumps(DATA, ensure_ascii=False, separators=(",", ":")) + ";\nwindow.SNAQ_ASM=" + json.dumps(asm, separators=(",", ":")) + ";")
t = put(t, "/*PAGE*/", read(C / "page.js"))
t = put(t, "/*CLUB*/", read(C / "club.js") + "\n" + read(C / "ai.js"))
t = t.replace("__LOGO__", "data:image/png;base64," + logo)
t = put(t, "__CONCEPT__", E(P["meta"]["concept_line"]))
assert t.count("__GLOVO__") == 2; t = t.replace("__GLOVO__", E(P["meta"]["links"]["glovo"]))
OUT.mkdir(parents=True, exist_ok=True)
import shutil
if (C / "img").is_dir():
    (OUT / "img").mkdir(exist_ok=True)
    for f in sorted((C / "img").glob("*.webp")): shutil.copy2(f, OUT / "img" / f.name)
(OUT / "index.html").write_text(t, encoding="utf-8")
print(f"club/index.html {len(t)/1024:.0f} KB")
