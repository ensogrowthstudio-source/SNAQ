# 03 · Design

## Registrul v2 (după feedback-ul clientului)
**Un singur lucru tare pe ecran: mâncarea.** Restul e calm: mult aer, linii fine de 1 px, puține chenare. Galbenul e accent, nu suprafață. Clientul a cerut „mai minimalist, mai elegant" și a dat ca exemplu SMASH-ul uriaș. Elementele de conversie (ofertă, platforme, CTA) rămân însă vizibile.

## Culori (tema albă, `snippets/light.css`)
| Token | Valoare | Folosire | Contrast |
|---|---|---|---|
| `--bg` | `#FBF8F2` | fundal alb cald | — |
| `--surface` | `#F2ECE1` | secțiuni alternante, carduri | — |
| `--card` | `#FFFDF9` | panouri ridicate (sheet) | — |
| `--ink` | `#15110C` | text principal | 17,7:1 pe bg |
| `--mute` | `#5E5548` | text secundar | 6,9:1 pe bg |
| `--line` | `rgba(21,17,12,.16)` | linii fine | — |
| `--line-strong` | `#8A8072` | borduri de butoane și chip-uri | 3,66:1 (UI) |
| `--y` | `#F8B018` | galbenul SNAQ: CTA, logo, linia activă, badge | **doar cu text negru**, niciodată alb pe galben (1,87:1) |
| `--lila` | `#5B4BB5` | accent rar | 6,35:1 |
| SMASH v2 | `#F0EADD` pe `#FBF8F2` | filigran ton pe ton | decor, exceptat |
| Banda Aplicația | `#15110C`, text `#FBF8F2` / `#CFC7B8` | singura bandă închisă din v2 | ≥ 4,5:1 |

Tema închisă (v5 `/SNAQ/`): `--bg #0D0B09`, `--ink #F8F3E8`, `--mute #B9B0A2`, `--y #F8B018`, `--lila #9D8CE0` (în `source/ux/v5.template.html`).

## Fonturi (`source/src/site/src/fonts/`, inlinate ca base64)
- **Anton 400**: doar numele produsului din hero și titlurile de secțiune, mici, cu majuscule.
- **Archivo 400 / 700**: tot restul. Nu există 600: se randează ca 700.
- `rammetto-400.woff2`: din v3, nefolosit.
- Butoane, etichete, linkuri: litere normale (sentence case).
- Câmpurile de formular ≥ 16 px.
- Verifică diacriticele pe randare: Ș, Ț, Ă, Â, Î. Titlurile Anton cu majuscule și diacritice la mijloc se verifică la 360 și 390 px.

## Spațiu, forme, ținte
- Margine laterală mobil: 20 px; desktop: 48 px; conținut max ~1120 px.
- Raze: butoane 12–14 px, carduri 12 px, notificări 18–20 px, telefon 50 px.
- Ținte tactile ≥ 44 px (pașii din widget: 48 px). Problemă cunoscută: după scroll, hero-ul e scalat (~0,86) de motion.js, iar câteva ținte ajung la ~38 px.

## Mișcare
- Tokeni: 180 / 400 / 650 ms, stagger 60 ms (detalii în `source/motion/MOTION-SPEC.md`).
- Doar `transform` și `opacity`. Excepție: bifa desenată (`stroke-dashoffset`).
- Fără scroll-jacking, fără auto-advance pe produsele din hero.
- Widget-urile (telefonul, „Cum se face un smash") rulează în buclă doar cât sunt în ecran.

## Ce a respins clientul sau Eduard (nu repeta)
- v3 pop/cartoon: „prea cartoonish".
- v4: „ieftin" (poze mici de 274 px, animație ilustrată).
- v5: „prea multe scrisuri mari care distrag atenția", cu SMASH-ul uriaș ca exemplu.
- Prima v2: „ai golit site-ul". Scoaterea ofertei și a platformelor a fost o greșeală.
- „Cum se face un smash" legat de scroll: „extrem de slab", cu suprapuneri pe mobil.
- Fonturi propuse din oficiu pentru text: nu Inter, Roboto, Open Sans, Lato, Space Grotesk, Poppins (regulă Enso).
