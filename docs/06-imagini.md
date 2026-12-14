# 06 · Imagini și video

## Toate imaginile cu mâncare sunt generate (concept)
Nu avem nicio poză reală de calitate de la SNAQ. Singurele cadre reale sunt `source/src/site/src/img/` (`press.jpg`, `assemble.jpg`, `cook.jpg`, `sauce.jpg`, `local.jpg`, `logo.png`), extrase de pe Instagram-ul lor și mici (274 px, `local.jpg` 748×960). Doar `local.jpg` mai e folosită, în secțiunea Localul.

## Originale: `source/assets/gen/`
| Produs | Fișiere | Ce e |
|---|---|---|
| `double-bacon` | `hero.png` (1856×2304), `exploded.png` (1696×2528), `loop.mp4` (834×1112, 5 s) | 1 carne, 2 bacon, cheddar, murături, sosuri |
| `double-el-chapo` | la fel | 2 cărni, 3 feluri de ceapă |
| `italian-beef-roll` | la fel | lipie tăiată în două |

Fișierele `*_rej1.*` sunt variante respinse. `MANIFEST.json` are pentru fiecare: job id Higgsfield, promptul, referințele, verdictul QC. `README.md` / `HANDOFF.md` au detaliile.

Cum s-au făcut: Higgsfield (MCP), **Nano Banana Pro 2K** pentru imagini, **Seedance 2.5 720p** pentru video, toate pe trial gratuit (0 credite, 12 joburi, 25.11.2026). Referința fiecărui produs: crop din captura „Promoții" de pe Glovo (`source/assets/ref/`). **Trial-ul a expirat pe 28.11.2026**: orice generare nouă costă și cere aprobarea lui Eduard, cu costul arătat înainte.

Lecții:
- O imagine generată pusă ca referință e copiată aproape identic, iar promptul e ignorat (am cerut triplu și a ieșit același burger). Referința principală trebuie să fie produsul real; stilul se descrie în text.
- Filtrul de conținut dă uneori fals pozitiv pe burgeri („nsfw"). Reformulează neutru: „commercial food photography", „grilled beef patty".
- Exploded: cere „goluri mari și egale între straturi, fundal plat uniform". Altfel straturile se lipesc (bacon+cheddar la Double Bacon, cheddar+carne la Double El Chapo).

## Pipeline-ul de straturi (pentru „Ce are?" și widgetul „Cum se face un smash")
```bash
python3 source/motion/cut_layers.py <slug>     # assets/gen/<slug>/exploded.png -> motion/layers/<slug>/
```
1. Găsește benzile orizontale de fundal dintre straturi.
2. Taie fiecare bandă și scoate fundalul cu `rembg` (u2net) sau, dacă nu merge, cu chroma-key.
3. Curăță marginile (defringe, choke 2 px) și exportă WebP q82 (max 900 px).
4. Scrie `layers.json` cu pozițiile în exploded și cele estimate pentru burgerul asamblat (`assembled.cx/cy/w/h`, relative la imaginea sursă).
5. Face `hero_cut.webp`, hero-ul decupat transparent, și foi de verificare `_sheet_dark.png` / `_sheet_light.png`.

Widgetul „Cum se face un smash" folosește straturile `double-bacon` (0 = chiflă sus … 7 = chiflă jos; 4 bacon, 5 cheddar, 6 carne) poziționate din `assembled`. La final arată `hero-600.webp`, burgerul real. Maparea e în `cum_section()` din `build_v5.py`.

## Optimizare pentru web (automat la build)
- `source/build/tools/make_images.py` (rulează la build dacă lipsește `build/img/meta.json`; forțat cu `--images`): hero-uri AVIF q60 + WebP la 600 și 1000 px, straturi la două mărimi (`layer_NN.*` și `layer_NN-s.*`), pozele mici reale, logo. Ieșire: `source/build/img/`.
- `source/build/tools/encode_loops.py`: video H.264, fără audio, faststart, buclă ping-pong, fundalul corectat la `#0D0B09`, ~250–500 KB fiecare. Ieșire: `source/build/media/` + `loops.json`. Doar pagina închisă folosește video.
- Miniaturile de 112 px pentru chip-uri se fac în `build_v5.py` din `hero_cut.webp`.

## Ce trebuie înlocuit când vin poze reale
- Hero: câte o poză per produs, decupabilă (fundal uniform), în aceeași lumină.
- „Cum se face un smash": ideal un video real de pe plită (bila, presa, crusta), care înlocuiește animația din straturi.
- Localul: o poză mare a localului.
- Logo vectorial sau PNG ≥ 1024 px, pentru iconițele aplicației.
După înlocuire scoate rândul „Imagini concept generate…" din footer (`meta.concept_line`) doar dacă nu mai rămâne nicio imagine generată.
