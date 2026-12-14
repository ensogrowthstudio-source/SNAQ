import base64, json, os

ROOT = "/home/claude/snaq"
WOLT = "https://wolt.com/en/rou/bucharest/restaurant/snaq-bucuresti-67e18e2d1a65d8f28b44f506"


def b64(path, mime):
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def font(name):
    return b64(f"{ROOT}/fonts/{name}.woff2", "font/woff2")


def img(name, mime="image/jpeg"):
    ext = "png" if mime == "image/png" else "jpg"
    return b64(f"{ROOT}/img/{name}.{ext}", mime)


# Meniul si preturile: doar din pagina Wolt (citita 25.11.2026). Fara descrieri inventate.
MENU = [
    {"cat": "Burgeri", "items": [["Classic", 43], ["SnaqBurger", 47], ["Special", 50], ["El Chapo", 48],
                                  ["Chicken Smash", 40], ["Double Bacon", 52], ["Egg&Bacon", 52]]},
    {"cat": "Double", "items": [["Double Classic", 56], ["Double SnaqBurger", 60], ["Double Special", 63],
                                 ["Double El Chapo", 60], ["Double Chicken Smash", 50], ["Big Double Bacon", 64],
                                 ["Double Egg&Bacon", 64], ["Triple Smash", "70,90"]]},
    {"cat": "Rolls", "items": [["Smashed Chicken Roll", 49], ["Smashed Beef Roll", 56], ["Italian Beef Roll", 60],
                               ["Beef Cheesy Roll", 59]]},
    {"cat": "Cartofi", "items": [["Naked Fries", 22], ["Cheesy Garlic Fries", 36], ["Paysan Fries", 36],
                                 ["Mexicanos Fries", 36], ["Crispy Bacon Fries", 42], ["El Chapo Fries", 64]]},
    {"cat": "Salate", "items": [["Salata Greceasca", 36], ["Salata Chicken Parmesan", 46], ["Lettuce", 22]]},
    {"cat": "Sosuri", "items": [[n, 7] for n in ["Andalouse", "Truffle Mayo", "Pesto", "Tzatziki", "Ketchup", "Mayo",
                                                  "Tartar", "Mustard", "Beconnaise", "Spicy Ketchup"]]},
    {"cat": "Baby", "items": [["Cheeseburger", 21], ["Snaq Dog", 21]]},
]


def burger(prefix, vb, build=False):
    """Burger ilustrat (SVG propriu, nu poza produsului). Straturile au clase pentru animatie."""
    p = prefix
    press = ""
    if build:
        press = f'''<g class="l-pr" style="opacity:0"><rect x="176" y="-150" width="48" height="190" rx="8" fill="#7b868b"/><rect x="26" y="40" width="348" height="26" rx="8" fill="#c3cbce"/><rect x="26" y="40" width="348" height="8" rx="4" fill="#e7ecee"/></g>'''
    ident = ' id="bsvg"' if build else ""
    ball = f'<g class="l-ba" style="opacity:0"><ellipse cx="200" cy="274" rx="46" ry="34" fill="url(#{p}gp)"/><ellipse cx="186" cy="262" rx="20" ry="9" fill="#fff" opacity=".14"/></g>' if build else ""
    return f'''<svg{ident} viewBox="{vb}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustrație: burger smash în straturi">
<defs>
 <linearGradient id="{p}gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9922A"/><stop offset="1" stop-color="#B8651A"/></linearGradient>
 <linearGradient id="{p}gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFB93D"/><stop offset=".55" stop-color="#E88A22"/><stop offset="1" stop-color="#C46E18"/></linearGradient>
 <linearGradient id="{p}gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ED04A"/><stop offset="1" stop-color="#3F8F2B"/></linearGradient>
 <linearGradient id="{p}gp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6A3320"/><stop offset="1" stop-color="#2E150C"/></linearGradient>
</defs>
<ellipse cx="200" cy="356" rx="160" ry="13" fill="#000" opacity=".38"/>
<g class="l-bb"><path d="M50 318C50 346 74 354 106 354H294C326 354 350 346 350 318V304H50Z" fill="url(#{p}gb)"/><path d="M70 342C120 349 280 349 330 342" stroke="#fff" stroke-opacity=".18" stroke-width="4" fill="none" stroke-linecap="round"/></g>
{ball}
<g class="l-pa"><path d="M30 296L46 280L62 291L82 275L102 289L124 273L148 287L172 271L198 287L224 271L250 288L276 274L300 289L324 275L348 290L368 280L374 298L360 308H40Z" fill="url(#{p}gp)"/><path d="M30 296L46 280L62 291L82 275L102 289L124 273L148 287L172 271L198 287L224 271L250 288L276 274L300 289L324 275L348 290L368 280" fill="none" stroke="#B5622A" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/><g fill="#B5622A" opacity=".7"><circle cx="90" cy="296" r="3"/><circle cx="150" cy="298" r="2.6"/><circle cx="212" cy="295" r="3"/><circle cx="270" cy="299" r="2.4"/><circle cx="330" cy="296" r="3"/></g></g>
{press}
<g class="l-ch"><path d="M56 262H344L352 282L332 277L324 302L306 279H96L86 292L70 277L48 284Z" fill="#FFC531" stroke="#E39A10" stroke-width="2.5" stroke-linejoin="round"/></g>
<path class="l-sa" d="M92 272q15-15 30 0t30 0t30 0t30 0t30 0t30 0t30 0" stroke="#F5DDA6" stroke-width="8" fill="none" stroke-linecap="round" stroke-dasharray="400" stroke-dashoffset="400" style="opacity:0"/>
<g class="l-to"><ellipse cx="140" cy="256" rx="76" ry="11" fill="#D52E1D"/><ellipse cx="140" cy="253" rx="58" ry="6" fill="#EE5A3F"/><ellipse cx="262" cy="254" rx="76" ry="11" fill="#DC3722"/><ellipse cx="262" cy="251" rx="58" ry="6" fill="#F26548"/></g>
<g class="l-le"><path d="M42 250q13-20 26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0V264H42Z" fill="url(#{p}gl)"/><path d="M42 250q13-20 26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0t26 0" fill="none" stroke="#B5E87A" stroke-width="3" stroke-linecap="round" opacity=".7"/></g>
<g class="l-bt"><path d="M46 236C46 120 118 76 200 76C282 76 354 120 354 236C354 248 342 254 328 254H72C58 254 46 248 46 236Z" fill="url(#{p}gt)"/><ellipse cx="150" cy="128" rx="62" ry="22" fill="#fff" opacity=".22" transform="rotate(-18 150 128)"/><g fill="#FFEFC2"><ellipse cx="130" cy="112" rx="8" ry="4" transform="rotate(-25 130 112)"/><ellipse cx="190" cy="98" rx="8" ry="4" transform="rotate(10 190 98)"/><ellipse cx="248" cy="116" rx="8" ry="4" transform="rotate(30 248 116)"/><ellipse cx="108" cy="162" rx="8" ry="4" transform="rotate(-40 108 162)"/><ellipse cx="170" cy="150" rx="8" ry="4" transform="rotate(5 170 150)"/><ellipse cx="236" cy="156" rx="8" ry="4" transform="rotate(-15 236 156)"/><ellipse cx="292" cy="170" rx="8" ry="4" transform="rotate(40 292 170)"/><ellipse cx="144" cy="196" rx="8" ry="4" transform="rotate(-10 144 196)"/><ellipse cx="214" cy="192" rx="8" ry="4" transform="rotate(20 214 192)"/><ellipse cx="270" cy="214" rx="8" ry="4" transform="rotate(-30 270 214)"/></g></g>
</svg>'''


def marq(items):
    out = []
    for it in items:
        out.append(f"<span>{it}</span><span class=\"dot\">•</span>")
    return "".join(out)


def assemble(template_path, out_path, extra_css="", repl=None):
    html = open(template_path, encoding="utf-8").read()
    base = {
        "F_ANTON": font("anton-400"), "F_ARCH4": font("archivo-400"), "F_ARCH7": font("archivo-700"),
        "LOGO": img("logo", "image/png"),
        "IMG_press": img("press"), "IMG_sauce": img("sauce"), "IMG_assemble": img("assemble"),
        "IMG_bun": img("bun"), "IMG_local": img("local"), "IMG_cook": img("cook"), "IMG_wrap": img("wrap"),
        "WOLT": WOLT, "MENU_JSON": json.dumps(MENU, ensure_ascii=False),
    }
    if repl:
        base.update(repl)
    for k, v in base.items():
        html = html.replace(f"%%{k}%%", v)
    if extra_css:
        html = html.replace("</style>", extra_css + "\n</style>", 1)
    left = [s for s in html.split("%%")[1::2] if s.isidentifier() or s.isupper()]
    open(out_path, "w", encoding="utf-8").write(html)
    return os.path.getsize(out_path), left
