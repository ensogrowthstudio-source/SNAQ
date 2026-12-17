#!/usr/bin/env python3
"""A4 · build_v5.py — integreaza A2 (ux/v5.template.html + produse), A3 (type.css, motion.css, motion.js, GSAP)
si A1 (imagini) intr-un singur HTML autonom (CSS, JS, fonturi base64 inline) + imagini/video ca fisiere alaturate.

  python3 build/build_v5.py            # imagini (daca lipsesc/sunt vechi) + html + dist/
  python3 build/build_v5.py --images   # forteaza regenerarea imaginilor

Iesiri:  build/snaq-demo-v5.html   (acelasi fisier ca dist/index.html)
         build/dist/index.html, build/dist/img/**, build/dist/media/*.mp4
Ordinea transformarilor: 1) placeholdere A2 (taburi, produse, platforme, meniu)  2) CSS/JS inline  3) regex pe cai de imagini
                         4) harta JSON a straturilor (la final, ca regex-urile sa n-o atinga).
Fiecare inlocuire e verificata cu assert pe numarul de aparitii."""
import base64, html, json, re, shutil, subprocess, sys
from pathlib import Path

B = Path(__file__).resolve().parent
ROOT = B.parent
UX, MO = ROOT / "ux", ROOT / "motion"
FONTS = ROOT / "src/site/src/fonts"
IMG = B / "img"
DIST = B / "dist"
E = lambda s: html.escape(str(s), quote=True)

# ------------------------------------------------------------------ utilitare
def sub1(text, old, new, count=1, label=""):
    n = text.count(old)
    assert n == count, f"[{label or old[:50]!r}] asteptat {count} aparitii, gasit {n}"
    return text.replace(old, new)

def rx(text, pattern, new, count, flags=re.S, label=""):
    out, n = re.subn(pattern, new, text, flags=flags)
    assert n == count, f"[{label or pattern[:50]!r}] regex: asteptat {count}, gasit {n}"
    return out

def b64(path, mime):
    return f"data:{mime};base64," + base64.b64encode(Path(path).read_bytes()).decode()

# ------------------------------------------------------------------ imagini
if "--images" in sys.argv or not (IMG / "meta.json").exists():
    subprocess.run([sys.executable, str(B / "tools/make_images.py")], check=True)
meta = json.loads((IMG / "meta.json").read_text())
P = json.loads((B / "products.v5.json").read_text(encoding="utf-8"))
loops = json.loads((B / "media/loops.json").read_text())
products, N = P["products"], len(P["products"])

def fm(x): return f"{x:.2f}".replace(".", ",")

# miniaturi pentru selectorul de produse si cardul din panoul de navigare: patrat din hero_cut, 128 px, WebP cu alfa (~3-5 KB)
def make_thumb(slug):
    from PIL import Image as _Im
    im = _Im.open(MO / "layers" / slug / "hero_cut.webp").convert("RGBA")
    bb = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    side = (bb[2] - bb[0]) * 0.86
    box = tuple(round(v) for v in (cx - side / 2, cy - side / 2, cx + side / 2, cy + side / 2))
    th = im.crop(box).resize((112, 112), _Im.LANCZOS)
    out = IMG / slug / "thumb-128.webp"; th.save(out, "WEBP", quality=68, method=6)
    return out.stat().st_size
for _p in products: make_thumb(_p["slug"])

HERO_SIZES = "(min-width:900px) 52vw, 100vw"
LAYER_SIZES = "(min-width:900px) 30vw, 72vw"

SVG_PLUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
SVG_PAUSE = '<svg class="i-pause" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg><svg class="i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4l13 8-13 8z"/></svg>'
SVG_PREV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
SVG_NEXT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'
SVG_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'

def hero_srcset(slug, ext):
    return f"img/{slug}/hero-600.{ext} 600w, img/{slug}/hero-1000.{ext} 1000w"

tabs, prods = [], []
for i, p in enumerate(products):
    slug = p["slug"]; first = i == 0
    a, b = p["name_split"]
    tabs.append(
        f'    <button role="tab" class="hero__tab" id="tab-{i}" data-i="{i}" aria-selected="{"true" if first else "false"}" aria-controls="panel-{i}" tabindex="{0 if first else -1}">'
        f'<span class="tab__thumb"><img src="img/{slug}/thumb-128.webp" width="64" height="64" alt="" loading="lazy" fetchpriority="low" decoding="async"></span>'
        f'<span class="tab__name"><span class="w">{E(a)}</span> <span class="w">{E(b)}</span></span></button>')
    hm = meta["hero"][slug]
    # produsul activ: srcset real (preload scanner); celelalte: data-srcset, hidratate dupa intro (glue.js)
    at = "srcset" if first else "data-srcset"
    sz = "sizes" if first else "data-sizes"
    hero_pic = (f'<picture><source type="image/avif" {at}="{hero_srcset(slug, "avif")}" {sz}="{HERO_SIZES}">'
                f'<img class="prod__hero" alt="{E(p["alt"])}" width="{hm["w"]}" height="{hm["h"]}" decoding="async" '
                f'{at}="{hero_srcset(slug, "webp")}" {sz}="{HERO_SIZES}"'
                + (' fetchpriority="high"' if first else '') + '></picture>')
    layers = []
    for l in meta["layers"][slug]:
        k = l["k"]
        def ss(ext): return f"img/{slug}/layer_{k:02d}-s.{ext} {l['ws']}w, img/{slug}/layer_{k:02d}.{ext} {l['w']}w"
        layers.append(
            f'<picture><source type="image/avif" data-srcset="{ss("avif")}" data-sizes="{LAYER_SIZES}">'
            f'<img class="layer" data-layer="{k}" alt="" width="{l["w"]}" height="{l["h"]}" decoding="async" '
            f'data-srcset="{ss("webp")}" data-sizes="{LAYER_SIZES}"></picture>')
    assert len(layers) == len(p["layers"]), f"{slug}: {len(layers)} straturi reale vs {len(p['layers'])} etichete"
    labels = [f'<li data-layer="{k}"><span>{E(l["label"])}</span></li>' for k, l in enumerate(p["layers"])]
    lc = loops[slug]["css"]
    loop = (f'<div class="prod__loopwrap"><div class="prod__loopin" style="{";".join(f"{k}:{v}" for k, v in lc.items())}"><video class="prod__loop" muted playsinline loop preload="none" aria-hidden="true" tabindex="-1" '
            f'data-src="media/{slug}.mp4" data-poster="img/{slug}/hero-1000.avif"></video></div></div>\n'
            f'        <button class="prod__pause" type="button" aria-label="Pune pe pauză animația" aria-pressed="false" hidden>{SVG_PAUSE}</button>')
    fit = p.get("hero_fit", {"trim": .14, "bottom": .85})
    vis_style = f"--img-trim:{fit['trim']};--burger-bottom:{fit['bottom']}"
    prods.append(f'''    <article class="prod{' is-active' if first else ''}" id="panel-{i}" data-i="{i}" data-slug="{E(slug)}" role="tabpanel" aria-labelledby="tab-{i}"{'' if first else ' inert aria-hidden="true"'}>
      <div class="prod__visual" data-name="{E(p['name'])}" style="{vis_style}">
        {hero_pic}
        {loop}
        <div class="prod__layers" aria-hidden="true">
          {chr(10).join('          ' + x for x in layers).strip()}
        </div>
        <ul class="prod__labels" aria-label="Ce are {E(p['name'])}">
          {chr(10).join('          ' + x for x in labels).strip()}
        </ul>
      </div>
      <div class="prod__info">
        <span class="badge">{E(p['badge'])}</span>
        <div class="prod__pager"><button class="pg" type="button" data-step="-1" aria-label="Burgerul anterior">{SVG_PREV}</button><span class="pg__n" aria-hidden="true"><b>{i+1}</b> / {N}</span><button class="pg" type="button" data-step="1" aria-label="Burgerul următor">{SVG_NEXT}</button></div>
        <h2 class="prod__name">{E(p['name'])}</h2>
        <p class="prod__desc">{E(p['desc'])}</p>
        <p class="prod__price" data-price="{E(fm(p['offer']['price']))}"><span class="now">{E(fm(p['offer']['price']))} <small>lei</small></span> <s class="was" aria-label="preț întreg">{E(fm(p['offer']['was']))} lei</s></p>
        <button class="prod__explode" type="button" aria-pressed="false">{SVG_PLUS}Ce are?</button>
        <span class="prod__prime">{E(P['meta']['prime_line'])}</span>
        <p class="sr">Ingrediente: {E(p['wolt_ingredients'])}.</p>
      </div>
    </article>''')

plats = []
for slug, name in [("glovo", "Glovo"), ("wolt", "Wolt"), ("bolt", "Bolt")]:
    link = P["meta"].get("links", {}).get(slug, "")
    plats.append(f'      <a class="plat" data-platform="{slug}" href="{E(link)}" data-href="{E(link)}" target="_blank" rel="noopener noreferrer" aria-label="Comandă pe {name}"><span>{name}</span>{SVG_ARROW}</a>')

plats_nav = [x.replace('class="plat"', 'class="plat plat--nav"').replace(SVG_ARROW, "") for x in plats]
promo_thumbs = "".join(f'<img src="img/{p["slug"]}/thumb-128.webp" width="64" height="64" alt="" loading="lazy" fetchpriority="low" decoding="async">' for p in products)

promo = {p["name"]: p for p in products}
mtabs, mpanels = [], []
for k, c in enumerate(P["menu"]):
    on = k == 0
    mtabs.append(f'      <button class="mtab" role="tab" id="mtab-{k}" aria-selected="{"true" if on else "false"}" aria-controls="mlist-{k}" tabindex="{0 if on else -1}">{E(c["cat"])}</button>')
    rows = []
    for name, price in c["items"]:
        pr = promo.get(name) if c["cat"] in ("Burgeri", "Double", "Rolls") else None
        tag = '<span class="tag">-20% pe Glovo</span>' if pr else ""
        ing = f'\n          <p class="mrow__i">{E(pr["menu_line"])}</p>' if pr else ""
        rows.append(f'        <li class="mrow"><span class="mrow__n">{E(name)}{tag}</span><span class="mrow__p">{E(price)}<small>lei</small></span>{ing}</li>')
    mpanels.append(f'    <div class="mlist" role="tabpanel" id="mlist-{k}" aria-labelledby="mtab-{k}"{"" if on else " hidden"}>\n      <ul class="mlist__ul">\n' + "\n".join(rows) + "\n      </ul>\n    </div>")

# ------------------------------------------------------------------ 1) placeholdere A2
t = (UX / "v5.template.html").read_text(encoding="utf-8")
t = sub1(t, "%%HERO_TABS%%", "\n".join(tabs), 1, "tabs")
t = sub1(t, "%%HERO_PRODS%%", "\n".join(prods), 1, "prods")
t = sub1(t, "%%PLATS%%", "\n".join(plats), 2, "plats")
t = sub1(t, "%%PLATS_NAV%%", "\n".join(plats_nav), 1, "plats nav")
t = sub1(t, "%%PROMO_THUMBS%%", promo_thumbs, 1, "promo thumbs")
t = sub1(t, "%%MENU_TABS%%", "\n".join(mtabs), 1, "menu tabs")
t = sub1(t, "%%MENU_PANELS%%", "\n".join(mpanels), 1, "menu panels")
t = sub1(t, "%%CONCEPT%%", E(P["meta"]["concept_line"]), 1, "concept")
assert "%%" not in t

# SMASH intra in .hero__stage (primul copil): doar asa mix-blend-mode al video-ului il "vede" (stage e un stacking context: container-type:size)
WORD = '  <div class="hero__word" aria-hidden="true"><span>SMASH</span></div>\n'
t = sub1(t, WORD, "", 1, "word scos din hero")
t = sub1(t, '  <div class="hero__stage">\n', '  <div class="hero__stage">\n' + WORD, 1, "word in stage")

# ------------------------------------------------------------------ CSS A2: ce se scoate / se inlocuieste
# fonturile A2 (cai relative) ies; fonturile vin din type.css, base64
t = rx(t, r'@font-face\{font-family:"(?:Anton|Archivo)";src:url\("\.\./src/site/src/fonts/[^"]+"\)[^}]*\}\n', "", 3, label="@font-face A2")
# straturi + etichete A2 (clip-path pe exploded.png): inlocuite de straturile WebP decupate ale lui A3 (motion.css le aranjeaza)
t = rx(t, r"/\* straturi: starea de baza.*?\.prod__labels li span\{display:block\}\n", "/* straturi + etichete: motion.css (A3) */\n", 1, label="bloc straturi/etichete A2")
# imaginea hero e acum decupata, fara masca de margini; masca ramane doar pe video (dreptunghi)
t = sub1(t, ".prod__hero,.prod__loop{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;\n  -webkit-mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent),linear-gradient(180deg,transparent,#000 14%,#000 86%,transparent);\n  -webkit-mask-composite:source-in;mask-image:linear-gradient(90deg,transparent,#000 12%,#000 88%,transparent),linear-gradient(180deg,transparent,#000 14%,#000 86%,transparent);mask-composite:intersect}\n.prod__loop{opacity:0;pointer-events:none}\n.prod__loop.is-ready{opacity:1}\n",
         ".prod__hero{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}\n", 1, "reguli hero/loop A2")
# desktop: etichetele alternante A2 (A3 pozitioneaza etichetele din JS)
t = rx(t, r"  \.prod__labels li\{left:calc\(var\(--ex-left\).*?\n  \.prod__labels li:nth-child\(even\)::after\{[^\n]*\}\n", "", 1, label="etichete desktop A2")
# variabilele --ex-* nu mai sunt folosite
t = sub1(t, "  --ex-left:14px;          /* straturile „Ce are?\": stanga cutiei; eticheta vine in dreapta lor */\n", "", 1, label="--ex-left")
t = rx(t, r"\n  --ex-top:calc\(6px - var\(--vtop\)\);\n  --ex-hgt:calc\(100cqh - var\(--info-h\) - 12px\);\n  --ex-w:calc\(var\(--ex-hgt\) \* var\(--ex-ar,\.4\)\);", "", 1, label="--ex mobil")
t = rx(t, r"--ex-hgt:calc\(100cqh - 24px\);--ex-top:calc\(12px - var\(--vtop\)\);--ex-w:calc\(var\(--ex-hgt\) \* var\(--ex-ar,\.4\)\);--ex-left:calc\(\(var\(--vh\) \* \.8 - var\(--ex-w\)\) / 2\);\n    ", "", 1, label="--ex desktop")

# ------------------------------------------------------------------ JS A2: ce se corecteaza
js_a2_video_old = t[t.index("/* ---------- video bucla"):t.index("/* ---------- modale")]
js_a2_video_new = """/* ---------- video bucla: redarea o face motion.js (poarta dupa intro, retea, viewport); aici doar butonul de pauza ---------- */
var userPaused=false;
function syncVideo(){}
$$('.prod__loop',hero).forEach(function(v){
  var pb=$('.prod__pause',v.closest('.prod__visual'));
  v.addEventListener('playing',function(){ if(userPaused){v.pause();return} if(pb) pb.hidden=false });
  v.addEventListener('play',function(){ if(userPaused) v.pause() });
  v.addEventListener('error',function(){ if(pb) pb.hidden=true });
});
$$('.prod__pause',hero).forEach(function(b){b.addEventListener('click',function(){
  userPaused=!userPaused; $$('.prod__pause',hero).forEach(function(x){x.setAttribute('aria-pressed',userPaused?'true':'false');x.setAttribute('aria-label',userPaused?'Pornește animația':'Pune pe pauză animația')});
  var v=$('.prod__loop',prods[active]);
  if(v){ if(userPaused) v.pause(); else if(v.getAttribute('src')&&!prods[active].classList.contains('is-exploded')){var pr=v.play(); if(pr&&pr.catch) pr.catch(function(){})} }
})});

"""
t = sub1(t, js_a2_video_old, js_a2_video_new, 1, "video A2")
# A3.change() nu returneaza promise: A2 nu are voie sa scoata imediat is-leaving (A3 il scoate la sfarsitul tranzitiei)
t = sub1(t, "  if(r && typeof r.then==='function'){ try{r.then(finish,finish)}catch(e){finish()} setTimeout(finish,1600) } else finish();",
         "  if(r && typeof r.then==='function'){ try{r.then(finish,finish)}catch(e){finish()} setTimeout(finish,1600) } else if(!motion()) finish(); else setTimeout(finish,1700);", 1, "go() finish")

# swipe tactil: nu urmeaza niciun click, deci `swiped` ramanea true si inghitea primul tap de dupa swipe (ex. "Ce are?")
t = sub1(t, "if(Math.abs(dx)>=40&&Math.abs(dx)>Math.abs(dy)*1.3){swiped=true;if(dx<0) next(); else prev();}",
         "if(Math.abs(dx)>=40&&Math.abs(dx)>Math.abs(dy)*1.3){swiped=true;setTimeout(function(){swiped=false},350);if(dx<0) next(); else prev();}", 1, "swiped reset")

# ------------------------------------------------------------------ 2) CSS/JS inline
def read(p): return Path(p).read_text(encoding="utf-8")

type_css = read(MO / "type.css")
for n in ("anton-400", "archivo-400", "archivo-700"):
    type_css = sub1(type_css, f'url("../src/site/src/fonts/{n}.woff2")', f'url({b64(FONTS / (n + ".woff2"), "font/woff2")})', 1, f"font {n}")
type_css = sub1(type_css, "font-display:swap", "font-display:block", 3, "font-display")   # inline: se incarca instant, fara flash de fallback

motion_css = read(MO / "motion.css")
motion_js = read(MO / "motion.js")
# --- patch-uri minime in motion.js (documentate in HANDOFF): poarta de video, hidratare straturi, warm doar produsul activ
motion_js = sub1(motion_js, "function ready(p) {\n    if (p._ready) return p._ready;\n",
                 "function ready(p) {\n    if (p._ready) return p._ready;\n    if (window.SNAQHydrate) window.SNAQHydrate(p.el, 'layers');\n", 1, "ready()")
motion_js = sub1(motion_js, "  function videoPrepare(p) {\n    var v = p && p.loop; if (!v || !netOk()) return;\n    if (!v.getAttribute('src') && v.dataset.src) { v.preload = 'metadata'; v.src = v.dataset.src; v.load(); }",
                 "  var videoGate = false;   /* A4: videoul nu se cere inainte de sfarsitul intro-ului (prima zona fara video) */\n  function videoPrepare(p) {\n    var v = p && p.loop; if (!v || !videoGate || !netOk()) return;\n    if (!v.getAttribute('src') && v.dataset.src) { if (v.dataset.poster) v.poster = v.dataset.poster; v.preload = 'auto'; v.src = v.dataset.src; v.load(); }", 1, "videoPrepare")
motion_js = sub1(motion_js, "var v = p && p.loop; if (!v || !netOk() || !inView || p.open) return;",
                 "var v = p && p.loop; if (!v || !videoGate || !netOk() || !inView || p.open) return;", 1, "videoPlay")
motion_js = sub1(motion_js, "    tlIntro = null;\n    startIdle(); videoPlay(p); warm();",
                 "    tlIntro = null;\n    videoGate = true; document.dispatchEvent(new CustomEvent('snaq:intro-done'));\n    startIdle(); videoPlay(p); warm();", 1, "introDone")
motion_js = sub1(motion_js, "      doc.documentElement.classList.remove('mx-pre');\n      startIdle(); warm();",
                 "      doc.documentElement.classList.remove('mx-pre');\n      videoGate = true; document.dispatchEvent(new CustomEvent('snaq:intro-done'));\n      startIdle(); warm();", 1, "init fara intro")
motion_js = sub1(motion_js, "      var p = prods[active]; if (p) { ready(p); }\n      setTimeout(function () { prods.forEach(function (q) { if (q !== p) ready(q); }); }, 1500);",
                 "      var p = prods[active]; if (p) { ready(p); }   /* A4: restul produselor isi incarca straturile cand devin active */", 1, "warm()")
motion_js = sub1(motion_js, "    videoPrepare(byIndex(active));\n    setupScroll();", "    setupScroll();", 1, "videoPrepare init")
# schimbarea produsului: straturile noului produs se pregatesc dupa tranzitie
motion_js = sub1(motion_js, "    startIdle(); videoPlay(B);\n  }\n  function crossfade",
                 "    startIdle(); videoPlay(B);\n    if (netOk()) { var idl2 = window.requestIdleCallback || function (f) { return setTimeout(f, 300); }; idl2(function () { ready(B); }); }\n  }\n  function crossfade", 1, "endChange")

# ecrane scurte: stiva explodata se comprima vertical sa incapa intre tab-uri si info (mobil); altfel depasea (360x640)
motion_js = sub1(motion_js, "    var s = Math.min(1, (labelX - 0.06) / maxW);\n",
"""    var s = Math.min(1, (labelX - 0.06) / maxW);
    var fq = 1, cyShift = null;
    if (window.matchMedia && window.matchMedia('(max-width: 899px)').matches && p.info && stage) {
      var vr = p.visual.getBoundingClientRect(), sr = stage.getBoundingClientRect(), ir = p.info.getBoundingClientRect();
      var top0 = sr.top + 6, bot0 = ir.top - 8, av = bot0 - top0, cmin = 9, cmax = -9;
      data.forEach(function (d, k) { var e = els[k], ph = d.w * Wb * ((e.naturalHeight || 1) / (e.naturalWidth || 1)) * s / Hb; cmin = Math.min(cmin, d.cy - ph / 2); cmax = Math.max(cmax, d.cy + ph / 2); });
      var need = (cmax - cmin) * Hb;
      if (need > av && av > 120) { fq = Math.max(0.5, av / need); cyShift = { c0: (cmin + cmax) / 2, target: ((top0 + bot0) / 2 - vr.top) / Hb }; }
    }
    s = s * fq;
""", 1, "compute fit")
motion_js = sub1(motion_js, "      d.ty = (d.cy - ay) * Hb;", "      if (cyShift) d.cy = cyShift.target + (d.cy - cyShift.c0) * fq;\n      d.ty = (d.cy - ay) * Hb;", 1, "compute ty")

# etichete: de-coliziune verticala (etichetele pe 2 randuri se suprapuneau cu vecinele cand stratul e subtire / stiva comprimata)
motion_js = sub1(motion_js, "    return { data: data, A: A, s: s, Wb: Wb, Hb: Hb, labelX: labelX };",
                 "    return { data: data, A: A, s: s, Wb: Wb, Hb: Hb, labelX: labelX, bot: (bot0 !== undefined && vr) ? bot0 - vr.top : Hb * 0.97, top: (top0 !== undefined && vr) ? top0 - vr.top : 0 };", 1, "compute return")
motion_js = sub1(motion_js, "      g.set(li, { yPercent: -50 });\n    });\n",
"""      g.set(li, { yPercent: -50 });
    });
    if (hasLayers && m > 1) {
      var ul = p.labelEls[0].parentNode, gp = 4, need2, its, n2, pass;
      /* QA final: daca stiva de etichete nu incape intre tab-uri (G.top) si info (G.bot), trece pe varianta compacta (o linie, 11px) pe orice tema */
      if (ul && ul.classList) {
        ul.classList.remove('mx-tight');
        need2 = p.labelEls.reduce(function (a, li) { return a + (li.offsetHeight || 16) + gp; }, -gp);
        if (need2 > G.bot - G.top) ul.classList.add('mx-tight');
      }
      its = p.labelEls.map(function (li, k) { var h = li.offsetHeight || 16, c = G.data[k].cy * G.Hb; return { li: li, h: h, top: c - h / 2 }; });
      n2 = its.length;
      for (pass = 0; pass < 2; pass++) {
        for (var a = 1; a < n2; a++) if (its[a].top < its[a - 1].top + its[a - 1].h + gp) its[a].top = its[a - 1].top + its[a - 1].h + gp;
        for (var b = n2 - 1; b >= 0; b--) { var lim = b === n2 - 1 ? G.bot : its[b + 1].top - gp; if (its[b].top + its[b].h > lim) its[b].top = lim - its[b].h; }
      }
      if (its[0].top < G.top) { var dy0 = G.top - its[0].top; its.forEach(function (it) { it.top += dy0; }); }   /* niciodata deasupra tab-urilor */
      its.forEach(function (it) { it.li.style.top = ((it.top + it.h / 2) / G.Hb * 100) + '%'; });
    }
""", 1, "placeLabels decoliziune")

# closeIt(): closeNow() are garda (!open && !tl) si iesea fara sa curete dupa inchidere => transform/will-change ramaneau pe .prod__visual
# (stacking context permanent = mix-blend-mode al video-ului nu mai vedea SMASH) si, in reduced-motion, hero ramanea cu opacity 0
motion_js = sub1(motion_js, "closeNow(p); g.set(p.labelEls, { clearProps: 'x' }); startIdle(); videoPlay(p); return;",
                 "p.open = true; closeNow(p); g.set(p.labelEls, { clearProps: 'x' }); startIdle(); videoPlay(p); return;", 1, "closeIt RM")
motion_js = sub1(motion_js, "onComplete: function () { p.tl = null; closeNow(p); wc(p.layerEls, false); startIdle(); videoPlay(p); }",
                 "onComplete: function () { p.tl = null; p.open = true; closeNow(p); g.set(p.visual, { clearProps: 'willChange' }); wc(p.layerEls, false); startIdle(); videoPlay(p); }", 1, "closeIt complete")

# LCP: imaginea hero cadea de sus (-55% din viewport) => prima pictare avea doar o fractiune din arie (candidat LCP mic), apoi SMASH (text) si video-ul
# devineau candidate mai mari, tarziu (2.7 s / 4.6 s sub 4G+CPU 4x). Caderea porneste acum din interiorul viewport-ului: aria completa de la prima pictare.
motion_js = sub1(motion_js, "y: -Math.round(H * 0.55), opacity: 0", "y: -Math.round(H * 0.13), opacity: 0", 1, "intro drop")

gsap_js = read(MO / "node_modules/gsap/dist/gsap.min.js")
st_js = read(MO / "node_modules/gsap/dist/ScrollTrigger.min.js")
glue_js = read(B / "snippets/glue.js")
overrides_css = read(B / "snippets/overrides.css")
head_pre = "<script>document.documentElement.classList.add('mx-pre')</script>\n"

layers_map = {}
for slug in [p["slug"] for p in products]:
    lj = json.loads((MO / "layers" / slug / "layers.json").read_text())
    layers_map[slug] = {"layers": [{"index": l["index"], "exploded": l["exploded"], "assembled": l["assembled"]} for l in lj["layers"]]}

# preload pentru LCP: imaginea produsului activ (acelasi srcset/sizes ca <source>)
preload = (f'<link rel="preload" as="image" type="image/avif" imagesrcset="{hero_srcset(products[0]["slug"], "avif")}" '
           f'imagesizes="{HERO_SIZES}" fetchpriority="high">\n')

# <head>: mx-pre, preload, apoi type.css, motion.css, CSS A2, overrides (ordinea ceruta de A3 + overrides la final)
t = sub1(t, '<meta name="theme-color" content="#0D0B09">\n',
         '<meta name="theme-color" content="#0D0B09">\n' + head_pre + preload + f"<style>\n{type_css}\n{motion_css}\n</style>\n", 1, "head")
t = sub1(t, "</style>\n</head>", f"{overrides_css}\n</style>\n</head>", 1, "overrides")
# scripturi la sfarsitul body: GSAP, ScrollTrigger, motion.js, glue (hidratare), apoi scriptul de stare A2 (care cheama SNAQMotion.init)
a2_script_start = t.index("<script>\n(function(){\n'use strict';")
t = t[:a2_script_start] + (
    f"<script>{gsap_js}</script>\n<script>{st_js}</script>\n<script>\n{motion_js}\n</script>\n<script>\n{glue_js}\n</script>\n") + t[a2_script_start:]

# ------------------------------------------------------------------ 3) cai de imagini (regex), logo inline
logo_uri = b64(IMG / "logo-108.webp", "image/webp")
t = sub1(t, 'src="../src/site/src/img/logo.png"', f'src="{logo_uri}"', 2, "logo")
t = sub1(t, "../src/site/src/img/press.jpg", "img/press.webp", 2, "press")
t = sub1(t, "../src/site/src/img/assemble.jpg", "img/assemble.webp", 1, "assemble")
t = sub1(t, "../src/site/src/img/local.jpg", "img/local.webp", 1, "local")
assert "../src" not in t and "../assets" not in t, "cai relative ramase"
t = sub1(t, 'width="150" height="150" alt=""', 'width="108" height="108" alt=""', 1, "logo dim") if 'width="150" height="150" alt=""' in t else t

# favicon inline (fara 404 la /favicon.ico)
from PIL import Image as _I
import io as _io
_b = _io.BytesIO(); _I.open(IMG / "logo-108.webp").convert("RGBA").resize((48, 48)).save(_b, "PNG", optimize=True)
t = sub1(t, '<meta name="theme-color" content="#0D0B09">\n', '<meta name="theme-color" content="#0D0B09">\n<link rel="icon" type="image/png" href="data:image/png;base64,' + base64.b64encode(_b.getvalue()).decode() + '">\n', 1, "favicon")

# ------------------------------------------------------------------ 4) harta JSON a straturilor (la final)
t = sub1(t, "<script>" + gsap_js[:40], "<script>window.SNAQ_LAYERS=" + json.dumps(layers_map, separators=(",", ":")) + ";</script>\n<script>" + gsap_js[:40], 1, "SNAQ_LAYERS")

# ------------------------------------------------------------------ link de prezentare intre variante (discret, in footer)
FOOT_END = '</p>\n  </div>\n</footer>'
t = sub1(t, FOOT_END, '</p>\n    <a class="foot__alt" href="alb/index.html" data-variant-link>Vezi varianta pe alb</a>\n  </div>\n</footer>', 1, "footer link dark")

# ------------------------------------------------------------------ VARIANTA PE ALB (theme light), din ACELASI html + snippets/light.css
def build_light(d):
    """d = html-ul variantei pe inchis (dupa toate inlocuirile). Aceeasi pagina, aceleasi texte si JS; difera: tema (light.css),
    fara video, imaginile se iau din ../img/ (nu se duplica), meta theme-color, link-ul de prezentare."""
    l = d
    # fara video: fundalul inchis e copt in ele; burgerul ramane viu cu idle-ul din motion.js
    l = rx(l, r'<div class="prod__loopwrap">.*?</video></div></div>\n\s*<button class="prod__pause".*?</button>', "", len(products), label="video scos (alb)")
    # imagini reutilizate din dist/img prin ../img/
    l, n = re.subn(r'(?<![\w/.-])img/(?=(?:double-bacon|double-el-chapo|italian-beef-roll|press|assemble|local)\b)', "../img/", l)
    assert n > 20, f"cai img: doar {n}"
    assert not re.search(r'(?<![\w/.])(?<!\.\./)img/(?:double|italian|press|assemble|local)', l), "cai img ramase fara ../"
    # meta
    l = sub1(l, '<meta name="theme-color" content="#0D0B09">', '<meta name="theme-color" content="#FBF8F2">\n<meta name="color-scheme" content="light">', 1, "theme-color alb")
    l = sub1(l, "<title>SNAQ · Smashed burgers în București (propunere de design)</title>", "<title>SNAQ · Smashed burgers în București (propunere de design, varianta pe alb)</title>", 1, "title alb")
    l = sub1(l, "</style>\n</head>", read(B / "snippets/light.css") + "\n</style>\n</head>", 1, "light.css")
    # link de prezentare
    l = sub1(l, '<a class="foot__alt" href="alb/index.html" data-variant-link>Vezi varianta pe alb</a>', '<a class="foot__alt" href="../index.html" data-variant-link>Vezi varianta pe închis</a>', 1, "link alb->inchis")
    return l

# ------------------------------------------------------------------ V2: directia „sobru" (feedback client), din pagina ALBA + snippets/v2.css + v2.js
SVG_I = lambda inner: f'<svg class="omode__i" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>'
MODES = [
    ("pickup", "Ridici din locație", "Strada Jiului 5, București", '<path d="M5.5 8.5h13l-1 11.5h-11z"/><path d="M9 8.5V7a3 3 0 0 1 6 0v1.5"/>'),
    ("own", "Livrăm noi", "Pentru comenzi de peste 200 lei", '<path d="M3 7.5h11V16H3z"/><path d="M14 10.5h3.8L21 13.7V16h-7"/><circle cx="7" cy="17.6" r="1.6"/><circle cx="17" cy="17.6" r="1.6"/>'),
    ("courier", "Curier la ușă", "Livrat prin curieri parteneri", '<path d="M6.5 20.5V4.5a1 1 0 0 1 1-1h9a1 1 0 0 1 1 1v16"/><path d="M4 20.5h16"/><path d="M14.6 12.6v.1"/>'),
]
def order_ui(first_autofocus):
    rows = []
    for k, (key, t, d, ic) in enumerate(MODES[:2]):
        rows.append(f'<button type="button" class="omode" role="radio" aria-checked="false" tabindex="{0 if k == 0 else -1}" data-mode="{key}"{" data-autofocus" if (first_autofocus and k == 0) else ""}>'
                    f'{SVG_I(ic)}<span class="omode__txt"><span class="omode__t">{t}</span><span class="omode__d">{d}</span></span><span class="omode__dot" aria-hidden="true"></span></button>')
    glovo = E(P["meta"]["links"]["glovo"])
    return ('<div class="omodes" role="radiogroup" aria-label="Cum primești comanda">' + "".join(rows) + '</div>\n'
            '<button class="btn btn--y omode__go" type="button" data-omode-go>Continuă</button>\n'
            '<p class="omode__msg" role="status" aria-live="polite"></p>')

APP_SECTION = '''<section class="appx" id="aplicatie" aria-labelledby="appx-h">
  <div class="appx__in">
    <div class="appx__copy">
      <p class="appx__eye"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9a6 6 0 1 1 12 0c0 5 2 6 2 6H4s2-1 2-6"/><path d="M10 19a2 2 0 0 0 4 0"/></svg>Aplicația SNAQ</p>
      <h2 id="appx-h">Ofertele din locație ajung direct pe telefonul tău</h2>
      <p class="appx__lead">Instalezi SNAQ în câteva secunde, direct din browser, fără magazin de aplicații. Primești notificări cu ofertele valabile în locație și comanzi mai repede.</p>
    </div>
    <div class="appx__stage" aria-hidden="true">
      <div class="appx__glow"></div>
      <div class="phone">
        <i class="phone__btn phone__btn--l1"></i><i class="phone__btn phone__btn--l2"></i><i class="phone__btn phone__btn--r"></i>
        <div class="phone__screen">
          <img class="phone__wall" src="../img/double-bacon/hero-600.webp" alt="" width="600" height="745" loading="lazy" decoding="async">
          <div class="phone__status"><span data-ptime-s>12:30</span><span class="phone__island"></span><span class="phone__sys"><svg viewBox="0 0 18 12" aria-hidden="true"><rect x="0" y="8" width="3" height="4" rx=".7"/><rect x="5" y="5.5" width="3" height="6.5" rx=".7"/><rect x="10" y="3" width="3" height="9" rx=".7"/><rect x="15" y="0" width="3" height="12" rx=".7"/></svg><svg viewBox="0 0 16 12" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><path d="M1.5 4.5a9.5 9.5 0 0 1 13 0"/><path d="M4 7.2a6 6 0 0 1 8 0"/><circle cx="8" cy="10.2" r=".9" fill="currentColor" stroke="none"/></svg><span class="phone__bat"><i></i></span></span></div>
          <p class="phone__date" data-pdate>luni, 14 decembrie</p>
          <p class="phone__time" data-ptime>12:30</p>
          <div class="phone__stack" data-nstack></div>
          <div class="phone__quick"><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6l-1 5v3l-1 1.5V20a1 1 0 0 1-2 0v-7.5L10 11V8L9 3z"/></svg></span><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 8h3l1.5-2h7L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13" r="3.2"/></svg></span></div>
          <div class="phone__home"></div>
        </div>
      </div>
    </div>
    <div class="appx__more">
      <ul class="appx__list">
        <li><b>Ofertele din locație, primele la tine.</b> Le primești ca notificare, în ziua în care sunt valabile.</li>
        <li><b>Afli când e gata comanda.</b> Nu mai stai cu ochii pe telefon.</li>
        <li><b>Comanzi din nou din două atingeri.</b> Tava și datele tale rămân salvate.</li>
      </ul>
      <button class="btn btn--y appx__cta" type="button" data-appx-install>Instalează aplicația</button>
      <p class="appx__hint" data-appx-hint role="status" aria-live="polite"></p>
      <p class="appx__note">Notificările pornesc doar dacă le accepți. Pe ecran: exemple de notificări.</p>
    </div>
  </div>
</section>'''

def cum_section():
    """Sectiunea „Cum se face un smash": widget de sine statator; burgerul se construieste din straturile decupate, iar la final apare burgerul real."""
    L = json.loads(read(ROOT / "motion/layers/double-bacon/layers.json"))["layers"]
    X0, W, Y0, H = 0.22, 0.56, 0.33, 0.46          # fereastra din imaginea sursa care devine scena
    role = {0: "bun-t", 1: "top", 2: "top", 3: "top", 4: "bacon", 5: "cheese", 6: "patty", 7: "bun-b"}
    imgs = []
    for l in L:
        a = l["assembled"]; i = l["index"]
        left = (a["cx"] - a["w"] / 2 - X0) / W * 100; top = (a["cy"] - a["h"] / 2 - Y0) / H * 100; w = a["w"] / W * 100
        imgs.append(f'<img class="cumx__l cumx__l--{role[i]}" style="left:{left:.2f}%;top:{top:.2f}%;width:{w:.2f}%;z-index:{20 - i};--i:{i}" src="../img/double-bacon/layer_{i:02d}.webp" width="{l["w_px"]}" height="{l["h_px"]}" alt="" loading="lazy" decoding="async">')
    steps = [("Carnea ajunge pe plită", "Vită Black Angus, pe plita încinsă."),
             ("O strivim", "Presa o face subțire. Așa prinde crustă."),
             ("Cheddar și bacon", "Brânza se topește direct pe carne."),
             ("În chiflă unsă cu unt", "Sosuri, castraveți murați, ceapă prăjită. Gata de mâncat.")]
    lis = "".join(f'<li class="cumx__step"><button type="button" class="cumx__btn"><span class="cumx__n" aria-hidden="true">{k + 1}</span><span><span class="cumx__t">{E(t)}</span><span class="cumx__d">{E(d)}</span></span><span class="cumx__bar" aria-hidden="true"></span></button></li>' for k, (t, d) in enumerate(steps))
    return ('<section class="cumx" id="cum" aria-labelledby="cum-h" data-step="4">\n  <div class="cumx__in">\n'
            '    <header class="cumx__head"><p class="eyebrow">Noi strivim. Tu mănânci.</p><h2 class="h2" id="cum-h">Cum se face un smash</h2></header>\n'
            '    <div class="cumx__stage" aria-hidden="true"><div class="cumx__scene"><span class="cumx__halo"></span><span class="cumx__steam"><i></i><i></i><i></i></span>'
            + "".join(imgs) + '<span class="cumx__press"></span><span class="cumx__plate"></span><span class="cumx__shadow"></span>'
            '<img class="cumx__final" src="../img/double-bacon/hero-600.webp" width="600" height="745" alt="" loading="lazy" decoding="async"></div></div>\n'
            f'    <ol class="cumx__steps">{lis}</ol>\n'
            '    <p class="fine cumx__note">Imagine concept, se înlocuiește cu filmări SNAQ.</p>\n  </div>\n</section>')

def _ic(d): return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
CLUB_PERKS = [
    ("data-acc-open=\"home\"", '<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4h4"/>', "Ca data trecută", "Comanda ta preferată, dintr-o atingere."),
    ("data-acc-open=\"builder\"", '<path d="M4 10a8 5 0 0 1 16 0z"/><path d="M3.5 13.5h17"/><path d="M4 17h16a0 0 0 0 1 0 0 3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z"/>', "Burgerul tău", "Fără ceapă, fără sos. Îl salvezi o dată."),
    ("data-acc-open=\"bday\"", '<path d="M4 20h16v-7H4z"/><path d="M4 16c2 1.2 4 1.2 6 0s4-1.2 6 0 3 .6 4 0"/><path d="M12 13V9"/><path d="M12 6.5c-.8-.9-.8-1.8 0-3 .8 1.2.8 2.1 0 3z"/>', "Ziua ta", "Un cadou de la noi, în ziua ta."),
    ("data-acc-open=\"friend\"", '<circle cx="9" cy="8" r="3.2"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><path d="M18 8v6M15 11h6"/>', "Adu un prieten", "Amândoi primiți ceva bun."),
    ("data-wrap-open", '<path d="M5 3h14v18l-7-4-7 4z"/><path d="M9 9h6M9 12.5h4"/>', "Anul tău SNAQ", "Anul tău, strivit în câteva cifre."),
    ("data-go-app", '<path d="M6 9a6 6 0 1 1 12 0c0 5 2 6 2 6H4s2-1 2-6"/><path d="M10 19a2 2 0 0 0 4 0"/>', "Burgerul lunii", "Îl afli primul, din notificare."),
]
def club_section():
    perks = "".join(f'<li><button type="button" class="perk" {a}>{_ic(d)}<b>{t}</b><span>{x}</span></button></li>' for a, d, t, x in CLUB_PERKS)
    return ('<section class="club" id="club" aria-labelledby="club-h">\n  <div class="club__in">\n'
            '    <header class="club__head"><p class="eyebrow">Clubul SNAQ</p><h2 class="h2" id="club-h">Fiecare smash se strânge</h2>'
            '<p class="club__lead">Comanzi direct de la noi și primești o ștampilă pe cartonaș. La a 8-a, burgerul e din partea noastră.</p></header>\n'
            '    <div class="club__stage" data-club-stage></div>\n'
            f'    <ul class="perks">{perks}</ul>\n'
            '    <div class="club__go"><button class="btn btn--y" type="button" data-acc-open data-club-cta>Intră în club</button></div>\n'
            '    <p class="fine club__note">Demo: contul, ștampilele și starea comenzii sunt simulate. Recompensele și numărul de ștampile se stabilesc cu SNAQ.</p>\n'
            '  </div>\n</section>')

def build_v2(d):
    """d = html-ul variantei pe alb. Pornim de la ea (fara video, imagini din ../img/) si aplicam directia sobra: CSS + patch-uri de text/DOM (assert pe numar)."""
    l = d
    l = sub1(l, "<title>SNAQ · Smashed burgers în București (propunere de design, varianta pe alb)</title>", "<title>SNAQ · Smashed burgers în București (propunere de design, v2)</title>", 1, "title v2")
    l = sub1(l, '<meta name="description" content="Smashed burgers în București. Alegi promoția, vezi ce are în el, comanzi pe Glovo, Wolt sau Bolt.">',
             '<meta name="description" content="Smashed burgers în București. Alegi burgerul, vezi ce are în el și comanzi: pe Glovo, Wolt sau Bolt, cu ridicare din locație sau livrat de noi.">', 1, "meta v2")
    l = sub1(l, "</style>\n</head>", read(B / "snippets/v2.css") + "\n" + read(B / "snippets/club.css") + "\n</style>\n</head>", 1, "v2.css + club.css")
    l = sub1(l, "</body>", f"<script>\n{read(B / 'snippets/v2.js')}\n</script>\n</body>", 1, "v2.js")
    # --- hero: un singur rand mic (h1 semantic, vizual mic) in loc de banda + H1 mare
    l = rx(l, r'<div class="hero__intro">\s*<p class="hero__eyebrow">.*?</p>\s*<h1 class="hero__h1">Smash burgers din București</h1>\s*</div>',
           '<div class="hero__intro">\n    <h1 class="hero__h1">Smash burgers · București</h1>\n  </div>', 1, label="hero intro")
    l = sub1(l, '<p class="hero__deliv">Livrare prin Glovo, Wolt sau Bolt</p>', '<p class="hero__deliv"><span>Ridici din locație sau îți livrăm</span><span aria-hidden="true">·</span><button type="button" class="linkbtn" data-open="order">sau pe Glovo, Wolt, Bolt</button></p>', 1, "deliv")
    # --- sheet platforme: ramane „cea existenta"; -25% Prime devine rand mic sub Glovo; in loc de radio-uri „direct" = trimitere la meniu
    def _sheet(m):
        plats = re.sub(r'(data-platform="glovo".*?</a>)', lambda g: g.group(1) + '\n      <span class="plat-sub">-25% cu Glovo Prime</span>', m.group(3), count=1, flags=re.S)
        return (m.group(1) + 'Comandă pe platforme' + m.group(2) + 'Pe aplicația pe care o ai deja' + plats +
                '\n    <p class="odirect__lbl">Sau direct de la noi</p>\n    <p class="order-sheet__sub">Ridici din locație sau îți livrăm.</p>\n    <a class="btn btn--y odirect__go" href="#meniu" data-close-link>Alege din meniu</a>' + m.group(4))
    l = rx(l, r'(<h2 id="order-title">)Unde comanzi\?(</h2>\s*<p>)Pe aplicația pe care o ai deja\.(</p>\s*<div class="plats">.*?</div>)(\n  </div>\n</div>)', _sheet, 1, label="sheet")
    # --- sectiunea Comanda: direct (meniu -> tava) + platforme + rand „aplicatie"
    def _final(m):
        plats = re.search(r'<div class="plats" data-reveal>.*?</div>', m.group(1), flags=re.S).group(0)
        direct = (
            '<p class="lead">Alegi din meniu, pui în tavă și trimiți comanda.</p>\n'
            '    <div class="direct" data-reveal>\n'
            f'      <div class="direct__r">{SVG_I(MODES[0][3])}<span><span class="direct__t">Ridici din locație</span><span class="direct__d">{MODES[0][2]}</span></span></div>\n'
            f'      <div class="direct__r">{SVG_I(MODES[1][3])}<span><span class="direct__t">Livrăm noi</span><span class="direct__d">{MODES[1][2]}</span></span></div>\n'
            '      <div class="direct__go"><a class="btn btn--y" href="#meniu">Alege din meniu</a><button class="btn btn--o" type="button" data-tava-open>Vezi tava</button></div>\n'
            '    </div>\n'
            '    <p class="odirect__lbl">Sau pe aplicația pe care o ai deja</p>\n    ' + plats + '\n'
            '    <div class="app-row" data-app-row hidden><p class="app-row__t"><b>SNAQ ca aplicație:</b> comanzi mai repede și primești notificări cu ofertele din locație.</p>'
            '<button class="btn btn--o" type="button" data-app-install hidden>Instalează aplicația</button>'
            '<p class="app-row__ios" data-app-ios hidden>Apasă <svg class="shareico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V4M8.5 7.5L12 4l3.5 3.5"/><path d="M7 11H6a1 1 0 0 0-1 1v7a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-7a1 1 0 0 0-1-1h-1"/></svg> Partajează, apoi «Adaugă pe ecranul principal».</p></div>')
        return direct + m.group(2)
    l = rx(l, r'(<p class="lead">Comandă pe aplicația pe care o ai deja\.</p>\s*<div class="plats" data-reveal>.*?</div>)(\n  </div>\n</section>)', _final, 1, label="sectiunea comanda")
    # --- meniu: nota noua, fara eticheta de reducere, fara „Prețuri de pe Wolt"
    l = sub1(l, '<p class="eyebrow">Prețuri de pe Wolt</p>', "", 1, "eyebrow meniu")
    l = sub1(l, '<p class="menu__note">De confirmat cu SNAQ. Pe Glovo și Bolt pot diferi; reducerea de -20% e doar pe Glovo.</p>',
             '<p class="menu__note">Prețuri orientative, se actualizează cu cele din locație. Reducerea de -20% e pe Glovo.</p>', 1, "nota meniu")
    # --- panou navigare: fara card de promotii si fara butoane de platforme
    ARW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
    links = "".join(f'<a href="#{h}" data-close-link><span>{t}</span></a>' for h, t in [("meniu", "Meniul"), ("aplicatie", "Aplicația"), ("cum", "Cum facem"), ("club", "Clubul SNAQ"), ("local", "Localul"), ("comanda", "Comandă")])
    l = rx(l, r'<nav class="menu-panel__links" aria-label="Secțiuni">.*?</nav>', lambda m: f'<nav class="menu-panel__links" aria-label="Secțiuni">\n      {links}\n    </nav>\n    <button class="btn btn--y menu-panel__cta" type="button" data-open="order" data-from-menu>Comandă</button>', 1, label="linkuri panou")
    # --- dock: rand mic normal + buton galben
    l = sub1(l, "<b>Ți-e foame?</b>", '<span class="dock__t">Ți-e foame?</span>', 1, "dock")
    # --- footer: fara link spre alta varianta; fara „promotia" in nota
    l = sub1(l, '    <a class="foot__alt" href="../index.html" data-variant-link>Vezi varianta pe închis</a>\n', "", 1, "footer link")
    # ------------------------------------------------------------------ TAVA + CHECKOUT + PWA (runda 3)
    SV_PLUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>'
    SV_MINUS = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M5 12h14"/></svg>'
    SV_CHEV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>'
    SV_TRAY = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 30h38l-3 9a2 2 0 0 1-2 1.5H10A2 2 0 0 1 8 39z"/><path d="M13 30c0-8 4.8-13 11-13s11 5 11 13"/><path d="M24 12v5"/></svg>'
    SV_BACK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>'
    SV_X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
    # --- hero: pret de lista (fara Glovo redus/taiat, fara Prime), chip de oferta apasabil, CTA „Adauga in tava"
    prices = iter([p["price"] for p in products])
    l = rx(l, r'<p class="prod__price" data-price="[\d,]+"><span class="now">[\d,]+ <small>lei</small></span> <s class="was" aria-label="preț întreg">[\d,]+ lei</s></p>',
           lambda m: (lambda pr: f'<p class="prod__price" data-price="{fm(pr).replace(",00","")}"><span class="now">{fm(pr).replace(",00","")} <small>lei</small></span></p>')(next(prices)), len(products), label="pret hero")
    l = sub1(l, '<span class="prod__prime">-25% cu Glovo Prime</span>\n        ', "", len(products), "prime scos")
    l = sub1(l, '<span class="badge">-20% pe Glovo</span>', f'<button class="badge-btn" type="button" data-open="order" aria-haspopup="dialog" aria-label="-20% pe Glovo. Vezi platformele de livrare"><span class="badge">-20% pe Glovo {SV_CHEV}</span></button>', len(products), "badge chip")
    l = rx(l, r'<button class="hero__cta" type="button" data-open="order">Comandă acum <svg.*?</svg></button>',
           f'<button class="hero__cta" type="button" data-add-active>{SV_PLUS}<span>Adaugă în tavă · <span class="cta__p" data-cta-price>{products[0]["price"]}</span> lei</span></button>', 1, label="cta hero")
    # --- „Comanda" spre meniu (dock, bara de sus, panou, sectiunea Localul): linkuri normale, fara sheet
    l = sub1(l, '<button class="btn btn--y top__order" type="button" data-open="order">Comandă</button>', '<a class="btn btn--y top__order" href="#meniu">Comandă</a>', 1, "top order")
    l = sub1(l, '<button class="btn btn--y" type="button" data-open="order">Comandă</button>\n</div>', '<a class="btn btn--y" href="#meniu">Comandă</a>\n</div>', 1, "dock comanda")
    l = sub1(l, '<button class="btn btn--y" type="button" data-open="order">Comandă acum</button>', '<a class="btn btn--y" href="#meniu">Comandă acum</a>', 1, "local comanda")
    l = sub1(l, '<button class="btn btn--y menu-panel__cta" type="button" data-open="order" data-from-menu>Comandă</button>', '<a class="btn btn--y menu-panel__cta" href="#meniu" data-close-link>Comandă</a>', 1, "panou comanda")
    # --- meniu: „+" / stepper pe fiecare produs
    import unicodedata
    def slug_of(n):
        n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()
        return re.sub(r"[^a-z0-9]+", "-", n).strip("-")
    items = []
    for c in P["menu"]:
        for name, price in c["items"]:
            pr = float(str(price).replace(",", "."))
            it = {"id": slug_of(name), "cat": c["cat"], "name": name, "price": pr}
            if name in promo: it["thumb"] = f"../img/{promo[name]['slug']}/thumb-128.webp"
            items.append(it)
    assert len({i["id"] for i in items}) == len(items), "id-uri duplicate in meniu"
    assert all(promo[n]["slug"] == slug_of(n) for n in promo), "slug produs != id meniu"
    byname = {i["name"]: i for i in items}
    def madd(m):
        name = html.unescape(m.group(1)); it = byname[name]; n = E(name)
        return m.group(0) + f'<div class="madd" data-id="{it["id"]}" data-n="{n}"><button class="madd__plus" type="button" aria-label="Adaugă în tavă: {n}"></button></div>'
    l = rx(l, r'<li class="mrow"><span class="mrow__n">([^<]+)(?:<span class="tag">[^<]*</span>)?</span><span class="mrow__p">[^<]*<small>lei</small></span>', madd, len(items), label="madd")
    # --- script de stare A2: modalele se pot comanda din tava.js (API) + eveniment generic
    l = sub1(l, "document.dispatchEvent(new CustomEvent(el.id==='order'?'order:open':'menu:open',{bubbles:true}));",
             "document.dispatchEvent(new CustomEvent(el.id==='order'?'order:open':'menu:open',{bubbles:true}));document.dispatchEvent(new CustomEvent('modal:open',{detail:{id:el.id}}));", 1, "modal open evt")
    l = sub1(l, "document.dispatchEvent(new CustomEvent(el.id==='order'?'order:close':'menu:close',{bubbles:true}));",
             "document.dispatchEvent(new CustomEvent(el.id==='order'?'order:close':'menu:close',{bubbles:true}));document.dispatchEvent(new CustomEvent('modal:close',{detail:{id:el.id}}));", 1, "modal close evt")
    l = sub1(l, "window.SNAQHero={go:go,", "window.SNAQModal={open:openModal,close:closeModal,get current(){return modalOpen}};\nwindow.SNAQHero={go:go,", 1, "SNAQModal")
    # --- head: PWA
    l = sub1(l, '<meta name="color-scheme" content="light">', '<meta name="color-scheme" content="light">\n<link rel="manifest" href="manifest.webmanifest">\n<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="SNAQ">\n<meta name="apple-mobile-web-app-status-bar-style" content="default">', 1, "pwa head")
    # --- „Comanda din nou" (sub hero) + bara Tava + fereastra Tava (shell; continutul il randeaza tava.js leneș) + live region
    l = sub1(l, '</section>\n<div class="order-sheet" id="order"', '</section>\n<section class="reorder" id="reorder" aria-label="Comanda ta anterioară" hidden><div class="reorder__in"><p class="reorder__t">Comandă din nou</p><p class="reorder__l" data-reorder-list></p><button class="btn btn--o reorder__go" type="button" data-reorder>Pune în tavă</button></div></section>\n<div class="order-sheet" id="order"', 1, "reorder")
    shell = (
        f'<div class="tbar" id="tbar" aria-hidden="true" inert><button class="tbar__open" type="button" data-tava-open aria-haspopup="dialog"><span class="tbar__ico" aria-hidden="true">{SV_TRAY}</span>'
        '<span class="tbar__txt"><b>Tava</b> · <span data-bar-n>0 produse</span> · <b><span data-bar-t>0</span> lei</b></span><span class="tbar__cta">Vezi tava</span></button></div>\n'
        '<div class="sr-only" id="tava-live" role="status" aria-live="polite"></div>\n'
        '<div class="tava" id="tava" role="dialog" aria-modal="true" aria-labelledby="tava-title" hidden>\n  <div class="tava__bg" data-close></div>\n  <div class="tava__panel">\n'
        f'    <div class="tava__head"><button class="tava__back" type="button" hidden aria-label="Înapoi">{SV_BACK}</button><h2 id="tava-title" tabindex="-1" data-autofocus>Tava</h2><button class="x tava__x" type="button" data-close aria-label="Închide tava">{SV_X}</button></div>\n'
        '    <ol class="steps3" aria-label="Pașii comenzii" hidden><li class="steps3__i is-on"><span class="steps3__n">1</span><span class="steps3__l">Tava</span></li><li class="steps3__i"><span class="steps3__n">2</span><span class="steps3__l">Cum primești</span></li><li class="steps3__i"><span class="steps3__n">3</span><span class="steps3__l">Trimite</span></li><li class="steps3__bar" aria-hidden="true"><i class="steps3__fill"></i></li></ol>\n'
        '    <div class="tava__body"><div class="tava__stage"></div></div>\n    <div class="tava__foot"></div>\n    <p class="tava__live" role="status" aria-live="polite"></p>\n  </div>\n</div>\n')
    # config + date pentru asamblare (SNAQ_CFG: o singura sursa pentru numar, prag, push)
    O = P["meta"]["order"]
    cfg = ("window.SNAQ_CFG={\n"
           f"/* {O['whatsapp_number_note']} */\nwhatsapp_number:{json.dumps(O['whatsapp_number'])},\n"
           f"free_delivery_min:{O['free_delivery_min']},\npickup_address:{json.dumps(O['pickup_address'], ensure_ascii=False)},\n"
           f"/* {O['push_backend_note']} */\npush_backend:{json.dumps(O['push_backend'])},\n"
           f"upsell_ids:{json.dumps(O['upsell_ids'])},\nlinks:{json.dumps(P['meta']['links'])},\n"
           f"items:{json.dumps(items, ensure_ascii=False, separators=(',', ':'))}\n}};\n")
    asm = {}
    for p_ in products:
        sl = p_["slug"]; lj = json.loads((MO / "layers" / sl / "layers.json").read_text())
        L_ = lj["layers"]; K = 0.84   # spatiu intre straturi comprimat (K<1) ca burgerul sa para asamblat, nu plutind
        cyc = sum(a["assembled"]["cy"] for a in L_) / len(L_)
        cy_ = [cyc + (a["assembled"]["cy"] - cyc) * K for a in L_]
        x0 = min(a["assembled"]["cx"] - a["assembled"]["w"] / 2 for a in L_); x1 = max(a["assembled"]["cx"] + a["assembled"]["w"] / 2 for a in L_)
        y0 = min(c - a["assembled"]["h"] / 2 for c, a in zip(cy_, L_)); y1 = max(c + a["assembled"]["h"] / 2 for c, a in zip(cy_, L_))
        bw, bh = x1 - x0, y1 - y0
        asm[sl] = {"ar": round(bw * lj["aspect"] / bh, 4), "layers": [
            {"f": f"layer_{a['index']:02d}-s.webp", "l": round((a["assembled"]["cx"] - a["assembled"]["w"] / 2 - x0) / bw * 100, 2),
             "t": round((c - a["assembled"]["h"] / 2 - y0) / bh * 100, 2), "w": round(a["assembled"]["w"] / bw * 100, 2)} for c, a in zip(cy_, L_)]}
    cfg += "window.SNAQ_ASM=" + json.dumps(asm, separators=(",", ":")) + ";\n"
    l = sub1(l, f"<script>\n{read(B / 'snippets/v2.js')}\n</script>\n</body>", shell + f"<script>\n{cfg}</script>\n<script>\n{read(B / 'snippets/v2.js')}\n</script>\n</body>", 1, "shell + cfg")
    # --- „Cum se face un smash": inlocuim cadrele mici cu burgerul construit din straturi
    l = rx(l, r'<section class="sec" id="cum" aria-labelledby="cum-h">.*?</section>', lambda m: cum_section(), 1, label="sectiunea cum")
    # --- sectiunea Aplicatia (PWA + notificari), imediat dupa hero
    l = sub1(l, '<section class="cumx" id="cum"', APP_SECTION + '\n<section class="cumx" id="cum"', 1, "sectiunea aplicatie")
    l = sub1(l, '<a href="#hero">Promoții</a>', '<a href="#hero">Promoții</a><a href="#aplicatie">Aplicația</a>', 1, "nav aplicatie")
    # --- verificari finale
    # --- Clubul SNAQ (demo UI): sectiune, cont in bara de sus, link in nav, club.js
    l = sub1(l, '<section class="sec menu" id="meniu"', club_section() + '\n<section class="sec menu" id="meniu"', 1, "sectiunea club")
    SV_USER = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8.5" r="3.6"/><path d="M4.8 20a7.2 7.2 0 0 1 14.4 0"/></svg>'
    l = sub1(l, '<a class="btn btn--y top__order" href="#meniu">Comandă</a>', f'<button class="top__acc" type="button" data-acc-open aria-label="Intră în Clubul SNAQ">{SV_USER}<span class="top__av" aria-hidden="true"></span></button>\n  <a class="btn btn--y top__order" href="#meniu">Comandă</a>', 1, "cont bara sus")
    l = sub1(l, '<a href="#cum">Cum facem</a><a href="#local">Localul</a>', '<a href="#cum">Cum facem</a><a href="#club">Clubul</a><a href="#local">Localul</a>', 1, "nav club")
    l = sub1(l, "</body>", f"<script>\n{read(B / 'snippets/club.js')}\n</script>\n</body>", 1, "club.js")
    vis = re.sub(r"<(style|script)\b.*?</\1>", "", l, flags=re.S)
    return l

# ------------------------------------------------------------------ iesiri
out = B / "snaq-demo-v5.html"
out.write_text(t, encoding="utf-8")
if DIST.exists(): shutil.rmtree(DIST)
(DIST / "media").mkdir(parents=True)
shutil.copy(out, DIST / "index.html")
for s in [p["slug"] for p in products]:
    shutil.copytree(IMG / s, DIST / "img" / s, ignore=shutil.ignore_patterns("*.json"))
    shutil.copy(B / "media" / f"{s}.mp4", DIST / "media" / f"{s}.mp4")
for n in ("press", "assemble", "local"):
    shutil.copy(IMG / f"{n}.webp", DIST / "img" / f"{n}.webp")
(DIST / "alb").mkdir()
light_html = build_light(t)
(DIST / "alb" / "index.html").write_text(light_html, encoding="utf-8")
print(f"alb/index.html {len(light_html)/1024:.0f} KB (imagini din ../img/, fara video)")
(DIST / "v2").mkdir()
v2_html = build_v2(light_html)
(DIST / "v2" / "index.html").write_text(v2_html, encoding="utf-8")
# --- v2: PWA (manifest, iconite, service worker) + modulul leneș tava.js
import hashlib
from PIL import Image as _PI, ImageDraw as _ID
(DIST / "v2" / "icons").mkdir()
_logo = _PI.open(ROOT / "src/site/src/img/logo.png").convert("RGB")
_YEL = (248, 176, 24)
def _circle(size):
    im = _logo.resize((size, size), _PI.LANCZOS).convert("RGBA"); m = _PI.new("L", (size * 4, size * 4), 0)
    _ID.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255); im.putalpha(m.resize((size, size), _PI.LANCZOS)); return im
def _on_yellow(size, frac):
    bg = _PI.new("RGB", (size, size), _YEL); d = round(size * frac); c = _circle(d); bg.paste(c, ((size - d) // 2, (size - d) // 2), c); return bg
_circle(192).save(DIST / "v2/icons/icon-192.png", optimize=True)
_circle(512).save(DIST / "v2/icons/icon-512.png", optimize=True)
_on_yellow(512, .62).save(DIST / "v2/icons/icon-maskable-512.png", optimize=True)   # logo in zona sigura (cerc de 80%), fundal galben plin
_on_yellow(180, .78).save(DIST / "v2/icons/apple-touch-icon.png", optimize=True)      # iOS: opac, fara transparenta
(DIST / "v2" / "manifest.webmanifest").write_text(json.dumps({
    "id": "./", "name": "SNAQ", "short_name": "SNAQ", "description": "Smashed burgers în București. Alegi, pui în tavă, trimiți comanda.",
    "lang": "ro", "dir": "ltr", "display": "standalone", "start_url": "./", "scope": "./",
    "theme_color": "#FBF8F2", "background_color": "#FBF8F2", "categories": ["food"],
    "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
              {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
              {"src": "icons/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, ensure_ascii=False, indent=2), encoding="utf-8")
shutil.copy(B / "snippets/tava.js", DIST / "v2/tava.js")
_ver = hashlib.sha1((v2_html + read(B / "snippets/tava.js") + read(B / "snippets/sw.js")).encode()).hexdigest()[:10]
(DIST / "v2" / "sw.js").write_text(read(B / "snippets/sw.js").replace("__VERSION__", _ver), encoding="utf-8")
print(f"v2/index.html {len(v2_html)/1024:.0f} KB (imagini din ../img/, fara video)")
size = lambda p: sum(f.stat().st_size for f in Path(p).rglob("*") if f.is_file())
print(f"html {len(t)/1024:.0f} KB | dist img {size(DIST/'img')/1024:.0f} KB | media {size(DIST/'media')/1024:.0f} KB")
