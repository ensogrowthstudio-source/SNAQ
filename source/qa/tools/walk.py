#!/usr/bin/env python3
"""Parcurge pagina ca un om (scroll real, cadru cu cadru) si raporteaza erori + probleme de layout.

  python3 source/qa/tools/walk.py                    # serveste source/build/dist local, verifica /v2/
  python3 source/qa/tools/walk.py --page /alb/       # alta pagina
  python3 source/qa/tools/walk.py --url https://ensogrowthstudio-source.github.io/SNAQ/v2/   # live

Iesiri in source/qa/walk/<viewport>/f###.png + _sheet.jpg (foaie de contact). Uita-te la foile de contact, cadru cu cadru.
Verifica: pageerror, console error, raspunsuri >= 400, overflow orizontal, imagini rupte (eager), tinte tactile < 44 px,
text cu font < 12 px, widgetul „Cum se face un smash" trece prin cei 4 pasi.
Necesita: pip install playwright pillow && python3 -m playwright install chromium
"""
import argparse, http.server, json, threading, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = Path(__file__).resolve()
SRC = HERE.parents[2]                       # source/
DIST = SRC / "build/dist"
OUT = SRC / "qa/walk"
VIEWPORTS = [(360, 640), (390, 844), (440, 956), (1440, 900)]

ap = argparse.ArgumentParser()
ap.add_argument("--page", default="/v2/")
ap.add_argument("--url")
ap.add_argument("--port", type=int, default=8765)
a = ap.parse_args()

if a.url:
    url = a.url
else:
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *x, **k): super().__init__(*x, directory=str(DIST), **k)
        def log_message(self, *x): pass
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{a.port}{a.page}"

CHECKS = """(()=>{
 const r={};
 r.overflowX=document.documentElement.scrollWidth>innerWidth;
 r.brokenImgs=[...document.images].filter(i=>i.getAttribute('src')&&i.loading!=='lazy'&&i.complete&&i.naturalWidth===0&&i.offsetParent).map(i=>i.src.split('/').slice(-2).join('/'));
 r.smallTargets=[...document.querySelectorAll('a,button,[role=tab],input,select')].filter(e=>{const b=e.getBoundingClientRect();const s=getComputedStyle(e);
   return b.width>0&&b.height>0&&s.visibility!=='hidden'&&!e.closest('p,li>p,.fine')&&(b.width<44||b.height<44)&&!e.closest('[hidden],[aria-hidden=true]')}).slice(0,12)
   .map(e=>(e.className||e.tagName)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height));
 r.tinyText=[...document.querySelectorAll('body *')].filter(e=>e.childNodes.length&&[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())&&parseFloat(getComputedStyle(e).fontSize)<12&&e.offsetParent).slice(0,8)
   .map(e=>(e.className||e.tagName)+' '+getComputedStyle(e).fontSize);
 return r})()"""

report, bad = {}, False
with sync_playwright() as p:
    b = p.chromium.launch()
    for (w, h) in VIEWPORTS:
        mob = w < 900
        pg = b.new_context(viewport={"width": w, "height": h}, has_touch=mob, is_mobile=mob).new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append("console: " + m.text))
        pg.on("response", lambda r: r.status >= 400 and errs.append(f"{r.status} {r.url}"))
        pg.goto(url, wait_until="networkidle"); pg.wait_for_timeout(2200)
        d = OUT / f"{w}x{h}"; d.mkdir(parents=True, exist_ok=True)
        for f in d.glob("f*.png"): f.unlink()
        H = pg.evaluate("document.documentElement.scrollHeight"); i = 0
        while pg.evaluate("scrollY") < H - h - 2 and i < 80:
            pg.mouse.wheel(0, int(h * .55)); pg.wait_for_timeout(420)
            pg.screenshot(path=str(d / f"f{i:03d}.png")); i += 1
        steps = []
        if pg.query_selector("#cum.cumx"):
            pg.evaluate('document.querySelector("#cum").scrollIntoView()'); pg.wait_for_timeout(400)
            for _ in range(28):
                steps.append(pg.get_attribute("#cum", "data-step")); pg.wait_for_timeout(450)
        r = pg.evaluate(CHECKS); r["errors"] = errs; r["frames"] = i
        r["cumSteps"] = sorted(set(s for s in steps if s))
        report[f"{w}x{h}"] = r
        bad |= bool(errs or r["overflowX"] or r["brokenImgs"]) or (bool(steps) and len(r["cumSteps"]) < 4)
        fs = sorted(d.glob("f*.png"))
        if fs:
            tw = 200; th = int(tw * h / w); cols = 10 if mob else 5
            if not mob: tw, th = 360, int(360 * h / w)
            rows = (len(fs) + cols - 1) // cols
            sheet = Image.new("RGB", (cols * (tw + 4), rows * (th + 4)), "#f0f")
            for k, f in enumerate(fs):
                sheet.paste(Image.open(f).convert("RGB").resize((tw, th)), ((k % cols) * (tw + 4), (k // cols) * (th + 4)))
            sheet.save(d / "_sheet.jpg", quality=82)
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
print("\nFoi de contact:", *[str(OUT / v / "_sheet.jpg") for v in report], sep="\n  ")
sys.exit(1 if bad else 0)
