import os, sys
sys.path.insert(0, "/home/claude/snaq")
from build_common import *

OUT = "/mnt/user-data/outputs/snaq-demo"
CHEV = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>'


def plist(where):
    rows = []
    for name in ["Glovo", "Wolt", "Bolt"]:
        if name == "Wolt":
            rows.append(f'<a class="prow" href="{WOLT}" target="_blank" rel="noopener" data-cta="{where}-wolt"><b>{name}</b><span>Deschide pagina SNAQ</span><i class="go">{CHEV}</i></a>')
        else:
            rows.append(f'<a class="prow pend" href="#" data-pending="{name}" data-cta="{where}-{name.lower()}"><b>{name}</b><span>Link de adăugat</span><i class="go">{CHEV}</i></a>')
    return "".join(rows)


def scene():
    seeds = [(150, 160, -20), (200, 144, 8), (250, 162, 28), (118, 204, -38), (172, 192, 4), (228, 196, -14),
             (282, 210, 36), (146, 238, -8), (206, 236, 18), (262, 246, -26)]
    sd = "".join(f'<g transform="rotate({r} {x} {y})"><ellipse cx="{x}" cy="{y+1.6}" rx="8.5" ry="4.2" fill="#B8651A" opacity=".45"/><ellipse cx="{x}" cy="{y}" rx="8.5" ry="4.2" fill="#FFF1CC"/></g>' for x, y, r in seeds)
    waves = "".join("q-12.5 14 -25 0" if i == 0 else "t-25 0" for i in range(12))
    drops = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFB52E" style="--dx:{dx}px;--dy:{dy}px"/>'
                    for x, y, r, dx, dy in [(70, 312, 5, -46, -30), (52, 324, 4, -60, 6), (110, 300, 4, -24, -50),
                                            (330, 312, 5, 46, -30), (348, 324, 4, 60, 6), (290, 300, 4, 24, -50),
                                            (160, 296, 3.5, -10, -56), (240, 296, 3.5, 10, -56)])
    return f'''<svg class="s go" id="scene" viewBox="0 40 400 376" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ilustrație: presa strivește carnea pe chiflă, apoi vin brânza, roșia, salata și chifla de sus">
<defs>
 <radialGradient id="gd" cx=".42" cy=".36" r=".72"><stop offset="0" stop-color="#FFDA6E"/><stop offset=".65" stop-color="#F8B018"/><stop offset="1" stop-color="#D98F08"/></radialGradient>
 <filter id="ds" x="-20%" y="-20%" width="140%" height="150%"><feDropShadow dx="0" dy="10" stdDeviation="9" flood-color="#3A1800" flood-opacity=".45"/></filter>
 <linearGradient id="gt" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F0A44A"/><stop offset=".5" stop-color="#D9782A"/><stop offset="1" stop-color="#A4501A"/></linearGradient>
 <linearGradient id="gb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9922A"/><stop offset="1" stop-color="#9E5216"/></linearGradient>
 <linearGradient id="gp" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E3420"/><stop offset="1" stop-color="#2C120A"/></linearGradient>
 <radialGradient id="gball" cx=".38" cy=".32" r=".75"><stop offset="0" stop-color="#C46A4A"/><stop offset=".6" stop-color="#9B3E2C"/><stop offset="1" stop-color="#5E2216"/></radialGradient>
 <linearGradient id="gc" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFD34A"/><stop offset="1" stop-color="#F2A41A"/></linearGradient>
 <linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ED04A"/><stop offset="1" stop-color="#3E8A2A"/></linearGradient>
 <linearGradient id="gto" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F2603F"/><stop offset="1" stop-color="#B8271A"/></linearGradient>
 <linearGradient id="gs" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF2F3"/><stop offset=".5" stop-color="#B9C3C7"/><stop offset="1" stop-color="#7F8A8F"/></linearGradient>
 <linearGradient id="gh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5E676B"/><stop offset=".45" stop-color="#9AA5AA"/><stop offset="1" stop-color="#4D5559"/></linearGradient>
 <radialGradient id="gf" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFF6D8"/><stop offset=".45" stop-color="#FFC94A" stop-opacity=".85"/><stop offset="1" stop-color="#F8B018" stop-opacity="0"/></radialGradient>
 <radialGradient id="gsh" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#000" stop-opacity=".55"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
</defs>
<circle class="disc" cx="200" cy="236" r="172" fill="url(#gd)"/>
<g class="all">
 <ellipse cx="200" cy="380" rx="170" ry="18" fill="url(#gsh)"/>
 <g class="burger" filter="url(#ds)">
  <g class="bb"><path d="M62 330H338V342C338 362 320 372 296 372H104C80 372 62 362 62 342Z" fill="url(#gb)"/><path d="M62 330H338V336H62Z" fill="#F7B04A"/><path d="M86 356C96 362 106 364 120 364" fill="none" stroke="#FFE2A8" stroke-width="4" stroke-linecap="round" opacity=".5"/></g>
  <g class="ball"><circle cx="200" cy="292" r="38" fill="url(#gball)"/><circle cx="214" cy="300" r="3.4" fill="#5A1E12" opacity=".7"/><circle cx="188" cy="306" r="2.8" fill="#5A1E12" opacity=".7"/><circle cx="196" cy="280" r="2.4" fill="#F2B2A0" opacity=".6"/></g>
  <g class="pa"><path d="M44 326L48 312L64 318L78 302L96 314L112 300L132 312L150 298L170 310L190 296L212 310L232 298L252 312L272 299L292 313L310 300L328 314L344 304L358 316L354 332H48Z" fill="url(#gp)"/><path d="M48 312L64 318L78 302L96 314L112 300L132 312L150 298L170 310L190 296L212 310L232 298L252 312L272 299L292 313L310 300L328 314L344 304L358 316" fill="none" stroke="#B0602E" stroke-width="3" stroke-linejoin="round" opacity=".85"/><g fill="#1E0904" opacity=".6"><circle cx="90" cy="322" r="3"/><circle cx="150" cy="320" r="2.6"/><circle cx="246" cy="322" r="3"/><circle cx="318" cy="321" r="2.6"/></g></g>
  <g class="ch"><path d="M66 294L334 294L354 322L332 312L320 344Q314 354 308 344L298 310L214 310L206 338Q200 348 194 338L188 310L110 310L98 328Q92 336 86 326L78 312L50 322Z" fill="url(#gc)"/><path d="M92 299H180" stroke="#FFF1C0" stroke-width="3" stroke-linecap="round" opacity=".7"/></g>
  <g class="to"><ellipse cx="120" cy="288" rx="58" ry="9" fill="url(#gto)"/><ellipse cx="280" cy="288" rx="58" ry="9" fill="url(#gto)"/><ellipse cx="114" cy="285" rx="34" ry="3" fill="#FF9A80" opacity=".6"/><ellipse cx="274" cy="285" rx="34" ry="3" fill="#FF9A80" opacity=".6"/></g>
  <g class="le"><path d="M48 274H352V290{waves}Z" fill="url(#gl)"/><path d="M60 280H340" stroke="#B9EA80" stroke-width="3" stroke-linecap="round" opacity=".5"/></g>
  <g class="tb"><path d="M58 262C52 182 110 120 200 120C290 120 348 182 342 262C342 274 332 284 318 284H82C68 284 58 274 58 262Z" fill="url(#gt)"/><path d="M84 214C92 174 124 150 164 142" fill="none" stroke="#FFE7B0" stroke-width="10" stroke-linecap="round" opacity=".45"/><path d="M62 270C120 282 280 282 338 270" fill="none" stroke="#8E4512" stroke-width="5" opacity=".35"/>{sd}</g>
  <g class="steam" fill="none" stroke="#FFF6E0" stroke-width="5" stroke-linecap="round"><path d="M150 108c-10-12 10-22 0-38"/><path d="M200 98c-10-12 10-22 0-38"/><path d="M250 108c-10-12 10-22 0-38"/></g>
 </g>
 <ellipse class="flash" cx="200" cy="302" rx="190" ry="46" fill="url(#gf)"/>
 <g class="drops">{drops}</g>
 <g class="press"><rect x="168" y="172" width="64" height="22" rx="10" fill="#3A3F42"/><rect x="184" y="192" width="32" height="86" rx="6" fill="url(#gh)"/><rect x="34" y="276" width="332" height="24" rx="8" fill="url(#gs)"/><rect x="34" y="296" width="332" height="4" rx="2" fill="#5E676B"/></g>
</g>
</svg>'''


items = ["Smash", "Crocant", "Suculent", "Fără povești", "3+1 cadou", "Strada Jiului 5"]
marq = "".join(f"<span>{t}</span><i></i>" for t in items)
size, left = assemble(f"{ROOT}/src/v4.html", f"{OUT}/snaq-demo-v4.html", "",
                      {"SCENE": scene(), "MARQ": marq, "PLIST_FINAL": plist("final"), "PLIST_SHEET": plist("sheet")})
print("v4", size // 1024, "KB", "unreplaced:", left)
