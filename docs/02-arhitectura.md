# 02 · Arhitectura

## Ideea de bază
Site static, fără framework, fără server. Un singur script Python, `source/build/build_v5.py`, ia un **template HTML** și îl transformă prin **patch-uri cu assert**, apoi scrie trei pagini. CSS-ul, JS-ul, fonturile (base64) și GSAP sunt **inline** în fiecare HTML. Imaginile și video-urile sunt fișiere alăturate.

```
source/ux/v5.template.html ─┐
source/build/products.v5.json ┤
source/motion/*.css|js, GSAP ─┼─► build_v5.py ─► build/dist/index.html        (v5 închis)
source/src/site/src/fonts     ┤                ├► build/dist/alb/index.html    (v5 alb)    = build_light(închis)
source/build/snippets/*       ┘                └► build/dist/v2/index.html     (v2 activ)  = build_v2(alb)
                                                   + dist/img/**  dist/media/*.mp4  dist/v2/{tava.js,sw.js,manifest,icons}
```

**Lanțul contează:** v2 pornește din HTML-ul paginii albe, care pornește din cel închis. O schimbare în template sau în pașii comuni le atinge pe toate trei. De asta există regula cu sha256 (vezi `CLAUDE.md`).

## Pașii din build_v5.py (în ordine)
| Linii aprox. | Ce face |
|---|---|
| 24–36 | utilitare: `sub1()` (înlocuire exactă cu assert pe număr), `rx()` (regex cu assert), `b64()` |
| 38–70 | imagini: rulează `build/tools/make_images.py` dacă lipsește `build/img/meta.json` (sau cu `--images`); face miniaturile 112 px din `motion/layers/<slug>/hero_cut.webp`; `hero_srcset()` |
| 149–207 | **pas 1:** umple placeholderele din template cu produsele și meniul din `products.v5.json`; corectează CSS/JS din template |
| 208–310 | **pas 2:** inlinează `type.css`, `motion.css`, `motion.js` (cu patch-uri minime: poarta video, hidratarea straturilor), GSAP + ScrollTrigger din `motion/node_modules`, `snippets/glue.js`, `snippets/overrides.css` |
| 311–325 | **pas 3:** căile imaginilor (regex), logo inline |
| 326–332 | **pas 4:** harta JSON a straturilor (la final, ca regex-urile să n-o atingă); linkul de prezentare între variante |
| 333–351 | `build_light()`: tema albă (`snippets/light.css`), fără `<video>`, imagini din `../img/` |
| 359–426 | `order_ui()`, `APP_SECTION` (secțiunea Aplicația, HTML), `cum_section()` (widgetul „Cum se face un smash", poziționează straturile din `motion/layers/double-bacon/layers.json`) |
| 427–560 | `build_v2()`: `snippets/v2.css` + `v2.js`, texte, tavă, checkout, panou, secțiuni noi, configul `SNAQ_CFG` din `meta.order` |
| 561–606 | ieșiri: scrie paginile; pentru v2: manifest, iconițe (din logo), `sw.js` cu versiune = hash, `tava.js` |

**Regula de lucru:** schimbările pentru v2 se fac în `snippets/v2.css`, `snippets/v2.js`, `snippets/tava.js`, `snippets/sw.js` și în `build_v2()`. Nu edita niciodată `dist/` de mână: se suprascrie la build.

## Datele: `source/build/products.v5.json`
- `meta`: `currency`, `price_source`, `badge` („-20% pe Glovo"), `prime_line`, `concept_line`, `links` {glovo, wolt, bolt}, `order` (vezi mai jos).
- `meta.order`: `whatsapp_number` (**gol intenționat**), `free_delivery_min` (200), `pickup_address`, `push_backend` (false), `upsell_ids` (cartofii sugerați în tavă).
- `products`: cele 3 din hero (`double-bacon`, `double-el-chapo`, `italian-beef-roll`): nume, preț, descriere, `offer` (prețurile Glovo), straturi și etichete pentru „Ce are?".
- `menu`: 7 categorii (Burgeri, Double, Rolls, Cartofi, Salate, Sosuri, Baby), 41 de produse cu preț Wolt și id.

## Pagina v2, de sus în jos
| Secțiune | id | Ce e | Cod |
|---|---|---|---|
| Bara de sus | `top` | logo + „SNAQ" + nav (desktop) / hamburger + panou `#menu-panel` | template + v2.css |
| Hero | `hero` | 3 produse (chip-uri cu miniatură, swipe, ‹ 1/3 ›, tastatură), SMASH filigran, „Ce are?" (burgerul se desface în straturi), chip „-20% pe Glovo" (deschide platformele), CTA „Adaugă în tavă · 52 lei" | template (`window.SNAQHero`) + motion.js + v2 |
| Comandă din nou | `reorder` | rând discret, doar dacă există o comandă anterioară în localStorage | v2.js / tava.js |
| Aplicația SNAQ | `aplicatie` | singura bandă închisă: telefon realist cu ecran de blocare (oră reală), notificări tip sticlă care sosesc în buclă, 3 beneficii, „Instalează aplicația" | `APP_SECTION` + v2.css (`.appx`, `.phone`, `.ntf`) + v2.js |
| Cum se face un smash | `cum` | widget care pornește singur în ecran: carnea pe plită, presa o strivește, cheddar + bacon, apoi burgerul real; 4 pași (pe mobil: rând 1–2–3–4 cu textul pasului curent) | `cum_section()` + v2.css (`.cumx`) + v2.js |
| Meniul | `meniu` | tab-uri pe categorii, „+" / stepper pe fiecare produs | template + v2 |
| Localul | `local` | adresa, Maps, poza localului (pe mobil textul deasupra pozei) | template + v2.css |
| Comandă | `comanda` | ridicare / livrare informativ, „Alege din meniu", „Vezi tava", Glovo / Wolt / Bolt, rândul despre aplicație | `order_ui()` + v2 |
| Footer | — | Instagram, „Imagini concept…", nota de propunere Enso | template |
| Dock / bara Tava | `dock`, `tbar` | jos: „Ți-e foame? · Comandă"; când tava are ceva: „Tava · N produse · X lei · Vezi tava" | v2.js |
| Fereastra Tava | `tava` | checkout în 3 pași | tava.js (încărcat leneș) |
| Sheet platforme | `order` | Glovo (link), Wolt, Bolt (fără link), „-25% cu Glovo Prime" | template + v2 |

## API-uri JS globale (cine pe cine cheamă)
- `window.SNAQHero` (template): `go(i)`, `next()`, `prev()`, `explode(open)`, `active`, `count`. Emite `hero:change` și `hero:explode`.
- `window.SNAQMotion` (motion.js, GSAP): `init(root)`, `change(from,to,dir)`, `explode(i,open)`, `refresh()`, `destroy()`. Dacă lipsește, site-ul merge fără animații.
- `window.SNAQHydrate` (glue.js): încarcă leneș straturile pentru „Ce are?".
- `window.SNAQTava` (v2.js): starea tăvii: `cfg`, `add`, `setQty`, `count`, `total`, `lines`, `fmt`, `plural`, plus `app` (instalare PWA: `canInstall()`, `install()`, `ios`, `standalone`, `shareIcon`).
- `window.SNAQCheckout` (tava.js): fereastra Tava și pașii checkout-ului.
- `window.SNAQ_CFG`: configul injectat la build din `meta.order`.

## Tava + checkout (detalii complete în `source/qa/CHECKOUT.md`)
- **Stocare:** `localStorage` `snaq.tava.v1` (tava), `snaq.last.v1` (ultima comandă), `snaq.contact.v1` (datele, doar cu bifa activă). Totul în try/catch, cu fallback în memorie.
- **Încărcare:** nucleul (stare, „+", bară, zborul miniaturii) e inline. `tava.js` (~35 KB) se cere la prima interacțiune sau la 5 s după `load`, în idle.
- **Pașii:** 1 Tava (stepper, bara spre 200 lei, „Adaugi cartofi?") → 2 Cum primești (Ridic: prenume, telefon, când vii; Livrare ≥200: plus adresă; Livrare <200: fără formular, „Mai adaugi X lei" sau platformele) → 3 Trimite (previzualizarea mesajului, „Trimite comanda pe WhatsApp").
- **Trimiterea:** `https://wa.me/?text=<mesaj>`. Cu număr completat devine `https://wa.me/<număr>?text=…`. Datele personale ajung doar în textul WhatsApp; nicio altă cerere de rețea.
- **După:** „Am deschis WhatsApp…" → „Am trimis" → „Comandă trimisă" (animație cu straturile, salvează comanda, golește tava, card de instalare a aplicației).
- Validare inline (telefon RO 07… / +40…), `aria-invalid`, focus pe primul câmp greșit, Esc/X, focus trap, câmpurile ≥16 px (fără zoom pe iOS).

## PWA (doar v2)
- `dist/v2/manifest.webmanifest`: standalone, `start_url` și `scope` `./`, culori `#FBF8F2`; iconițe 192/512/maskable 512 + apple-touch-icon 180, generate la build din logo (`_circle`, `_on_yellow`).
- `dist/v2/sw.js`: network-first pentru HTML/JS (timeout 4 s, apoi cache), cache-first pentru imagini/media; versiunea cache-ului = hash din conținut, schimbată la fiecare build. Nu se înregistrează din `file://`.
- Instalare: `beforeinstallprompt` pe Android/desktop; pe iOS, instrucțiuni (Partajează → Adaugă pe ecranul principal).
- Notificări: permisiunea se cere **doar** la apăsarea unui buton. Notificarea e **locală** (`registration.showNotification`). **Nu există server de push**, deci nu se trimit oferte și nu se urmărește comanda. Cum se face real: `07-urmatorul-nivel.md`.

## Motion
- GSAP 3 (`^3.15.1`, ScrollTrigger inclus) în `source/motion/node_modules`, inlinat la build. Fără CDN.
- `motion.js`: intro „strivit" (SMASH + căderea burgerului), schimbarea produsului (~650 ms, întreruptibilă), explode/reasamblare, idle (respirație ±4 px), un singur efect de scroll la ieșirea din hero (scrub, fără pin). Tokeni: `source/motion/MOTION-SPEC.md`.
- Widgetul „Cum se face un smash" și telefonul din secțiunea Aplicația sunt **CSS keyframes + JS mic** (v2.js), nu GSAP. Pornesc cu `IntersectionObserver` și se opresc când ies din ecran sau când fila e ascunsă.
- `prefers-reduced-motion: reduce` → fără intro/idle/zbor; widget-urile arată starea finală.

## Clubul SNAQ (demo UI, 17.12.2026)
Strat de experiență doar pentru prezentare, fără nimic real în spate. Fișiere: `snippets/club.js` + `snippets/club.css`, inlinate în v2 de `build_v2()` (secțiunea `#club` din `club_section()`, butonul de cont din bara de sus, linkul „Clubul" din nav și din panou).
- **Cartonașul:** 8 locuri, presa coboară și „strivește" ștampila (Web Animations, doar transform/opacity). Secțiunea pune singură 3 ștampile când intră în ecran.
- **Contul:** prenume + telefon, apoi „codul din SMS" (demo: orice 4 cifre, nu pleacă nimic). Acasă: cartonașul, „Ca data trecută" (din `snaq.last.v1`), Burgerul tău (scoți straturi din Double Bacon; nota ajunge în mențiunile comenzii), Ziua ta, Adu un prieten, Anul tău SNAQ.
- **Starea comenzii:** `tava.js` emite `snaq:order` la „Am trimis". După închiderea tăvii apare pastila „Comanda ta": Pe plită → Strivit → În chiflă → Gata (câte 7 s, simulat), apoi ceremonia ștampilei.
- **Anul tău SNAQ:** story-uri pe tot ecranul; sub 3 comenzi folosește date demo și scrie „Exemplu cu date demo".
- Stare: `localStorage` `snaq.club.v1`. Reset din consolă: `SNAQClub.reset()`.
