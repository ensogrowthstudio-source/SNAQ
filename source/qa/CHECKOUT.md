# CHECKOUT v2 — „Tava", checkout pe WhatsApp, PWA

Livrabil: `build/dist/v2/` = `index.html` + `tava.js` (modul leneș) + `sw.js` + `manifest.webmanifest` + `icons/`. Construit de `python3 build/build_v5.py` (`build_v2()` + `snippets/v2.css|v2.js|tava.js|sw.js`). `dist/index.html` și `dist/alb/index.html` neschimbate (sha256 61bb2da5… / 208ecb30…, verificat înainte și după).

## Fluxul
Hero: preț de listă (52 / 60 / 60), CTA „Adaugă în tavă · 52 lei" (se schimbă cu produsul). „-20% pe Glovo" e acum chip apăsabil (țintă 44 px) care deschide fereastra platformelor (Glovo cu link, Wolt, Bolt; „-25% cu Glovo Prime" e rând mic sub Glovo). Scos din hero: prețul redus/tăiat, „-25% cu Prime", rândul „Promoțiile de acum · -20%" din capul hero-ului (dubla chip-ul). Meniul: „+" pe fiecare din cele 41 de produse, apoi stepper − n +. Bara de jos „Tava · 2 produse · 104 lei · Vezi tava" (pe desktop pastilă jos-dreapta); goală, rămâne dock-ul cu „Comandă" -> meniu. „Comandă" din bara de sus, panou, secțiunea Localul = link la `#meniu`.

Fereastra Tava (bottom sheet pe mobil, panou lateral pe desktop), pași „1 Tava · 2 Cum primești · 3 Trimite", fără cont:
1. Tava: rânduri cu miniatură (doar cele 3 din hero au poză), stepper, total, bară de progres spre 200 lei, un singur rând „Adaugi cartofi?" (Naked Fries, Cheesy Garlic Fries; dispare dacă ai deja cartofi).
2. Cum primești: Ridic din locație (Prenume, Telefon, „Când vii?" 3 chip-uri, mențiune pliată) sau Livrare. Livrare ≥200: Prenume, Telefon, Adresă (`street-address`), „Bloc, scară, etaj, interfon" (opțional), mențiune. Livrare <200: fără formular, „Livrăm noi comenzile de peste 200 lei. Mai adaugi X lei", „Adaugă din meniu", „sau comandă prin Glovo, Wolt, Bolt", „Sau ridici din locație". Plata: „Plătești la ridicare/livrare". Bifă „Ține minte datele pe acest telefon" (implicit bifată, „Rămân doar pe acest dispozitiv").
3. Trimite: rezumat + previzualizarea exactă a mesajului + „Trimite comanda pe WhatsApp" (`<a target=_blank rel=noopener>` spre `wa.me`). Apoi „Am deschis WhatsApp cu comanda ta. Apasă trimite acolo." (cu „Deschide din nou", „Copiază mesajul", „Înapoi la comandă"), „Am trimis" -> „Comandă trimisă" (salvează ultima comandă, golește tava, resetează formularul), „Comandă din nou" sub hero la următoarea vizită.

Mesaj (exemplu verificat):
```
Comandă SNAQ — RIDICARE (în 30 de minute)
2 × Double Bacon
1 × Naked Fries
Total: 126 lei
Nume: Andrei · Tel: 0722 123 456
Mențiuni: Fără ceapă, te rog
Plată: la ridicare
```
Livrare: `Comandă SNAQ — LIVRARE`, plus `Adresă: …, bloc/scară/etaj`. Rândul „Plată:" e adaos al meu (utile pentru bucătărie), nu era în exemplu.

## Decizii
- **Număr WhatsApp: gol, din decizia lui Eduard.** `SNAQ_CFG.whatsapp_number` (sursa: `products.v5.json` -> `meta.order.whatsapp_number`, cu comentariu „se completează cu numărul SNAQ"). Gol -> `https://wa.me/?text=…` (WhatsApp cere alegerea destinatarului) și pe ecranul 3 apare „Demo: numărul locației se adaugă la lansare." Completat (format `407XXXXXXXX`, fără +) -> `https://wa.me/<număr>?text=…`, rândul demo dispare. `grep 784` în `dist/v2`: 0 apariții.
- Datele personale: doar în textul WhatsApp. URL-ul paginii nu se schimbă (verificat), nicio cerere de rețea în afară de `wa.me` (verificat pe tot fluxul). Contactul rămâne în localStorage doar dacă bifa e activă.
- Radio-urile „doar prezentare" din V2 (Ridici/Livrăm/Curier + „Continuă" -> „în pregătire") au fost înlocuite de fluxul real. Secțiunea Comandă: ridicare/livrare informativ, „Alege din meniu", „Vezi tava", platformele, rândul de aplicație. Sheet-ul platformelor: „Comandă pe platforme", platformele, „Sau direct de la noi" -> „Alege din meniu".
- Tava se păstrează în `localStorage` (`snaq.tava.v1`, try/catch cu fallback în memorie; ultima comandă `snaq.last.v1`, contact `snaq.contact.v1`).
- Încărcare leneșă: nucleul (stare, „+", bară, zbor) e inline (~12 KB); `tava.js` (~35 KB) se cere la prima interacțiune sau la 5 s după `load`, în idle. HTML-ul v2 a crescut 313 -> 358 KB (CSS nou ~25 KB, 41 butoane „+").
- Hero-ul primește `padding-bottom` cât timp bara Tava e vizibilă (altfel acoperea CTA-ul pe 360×640); burgerul se micșorează puțin la primul „adaugă".
- Animații (GSAP, doar transform/opacity; excepție: bifa desenată = `stroke-dashoffset`): zbor în arc ~360 ms + bounce + count-up (total ~600 ms, întreruptibil: al doilea „adaugă" termină zborul anterior); bară de progres cu ease + bifă desenată + puls galben la ≥200; slide orizontal între pași + indicator animat; „Comandă trimisă": straturile din `../img/<slug>/layer_*-s.webp` cad de jos în sus, squash, bifă (~1,4 s, o singură dată; spațiul dintre straturi comprimat 0,84 ca să pară asamblat). `prefers-reduced-motion`: fără zbor/cădere, doar fade (testat, fluxul complet trece).

## PWA, ce e real vs demo
Real: `manifest.webmanifest` (name/short_name „SNAQ", standalone, `start_url`/`scope` `./`, theme/background `#FBF8F2`, icoane 192/512/maskable 512 + `apple-touch-icon` 180 în `icons/`, meta `apple-mobile-web-app-*`); `sw.js` (network-first HTML/JS/manifest cu fallback pe cache și timeout 4 s, cache-first imagini/media, versiune de cache din hash la fiecare build, `notificationclick`); înregistrat ca `./sw.js` doar pe http(s) (din `file://` nu se înregistrează, 0 erori); `beforeinstallprompt` capturat -> buton „Instalează aplicația" în secțiunea Comandă (rând „SNAQ ca aplicație: comanzi mai repede și primești notificări."); pe iOS (orice browser, neinstalat) instrucțiunea cu pictograma Share; nimic dacă rulează standalone. Cardul „Vrei să știi când e gata? Instalează SNAQ pe telefon și te anunțăm." pe ecranul „Comandă trimisă". Permisiunea de notificări se cere DOAR la apăsarea „Anunță-mă când e gata"; după acord apare o notificare de sistem prin `registration.showNotification` („SNAQ · Am notat comanda ta."). Pe iOS în Safari nu există buton, doar instrucțiunea de instalare.

**Demo, nu real:** nu există server de push. Notificarea e locală, declanșată din pagină imediat după acord; **nu urmărește starea comenzii**. `SNAQ_CFG.push_backend:false` (cu comentariu: starea reală cere un serviciu de push, ex. OneSignal, legat de sistemul de comenzi). Textul din UI („te anunțăm") e cel cerut; după acord, UI spune doar „Notificările sunt pornite pe acest telefon." Nici comanda nu ajunge la SNAQ decât dacă omul apasă „trimite" în WhatsApp; „Am trimis" e declarativ, fără confirmare.

## Verificări (Playwright Chromium, servit cu `http.server`, `/v2/`)
- Flux complet a (ridicare), b (livrare ≥200), c (livrare <200: prag + platforme + „Adaugă din meniu" + revenire) la 360×640, 390×844, 440×956 (touch) și 1440×900: 60 de verificări per viteză, 0 eșecuri, plus 390 cu reduced-motion (0 eșecuri). Include: mesajul decodat din URL comparat cu textul așteptat și cu previzualizarea, telefon gol/greșit/+40 cu spații, focus pe primul câmp greșit, `aria-invalid`/`aria-describedby`, înapoi fără pierdere de date, persistența tăvii după reload, „Comandă din nou", stepper la 0 scoate produsul, upsell care apare/dispare, ținerea minte (bifat/debifat), 0 pageerror/console error, nicio cerere externă în afară de `wa.me`.
- Tastatură: Tab/Shift+Tab rămân în fereastră (focus trap), Esc închide și tava rămâne, focusul revine pe bara Tava, Enter pe butoane, radio cu săgeți.
- a11y (`qa/tools/a11y.py`, 4 viewport-uri, stări: hero, hero+bară, meniu, comandă, platforme, tava, pas 2, pas 3, confirmare, trimisă): 0 overflow orizontal (și la final de pagină), 0 contraste sub 4,5:1 (3:1 text mare), ținte ≥44 px în ferestre și în hero. Excepție veche, aceeași ca în V2.md: după scroll, motion.js scalează hero-ul (~0,86), deci „-20% pe Glovo", săgețile și „Ce are?" măsoară 38 px; nescalate au 44.
- PWA (`qa/tools/pwa.py`, 37 verificări, 0 eșecuri): manifest + iconițe cu dimensiunile declarate, `Page.getInstallabilityErrors` = 0, SW activ cu scope `/v2/`, pagina controlată după reload, **offline după prima vizită** (pagina, hero, miniaturi, tava funcționează), BIP sintetic -> buton -> `prompt()` apelat, iOS UA -> instrucțiune și fără buton de notificări, standalone -> nimic, notificare reală (`getNotifications()` = 1, titlul corect; necesită `channel='chromium'`, headless-shell raportează permisiunea mereu „denied"), permisiune neîntrebată înainte de buton, `file://`: 0 erori, 0 imagini rupte.
- Lighthouse mobil (4G simulat, CPU 4x, server cu gzip), 7 rulări v2 nou: LCP mediana 2,64 s (2,34–2,65), CLS 0,0002, TBT mediana 122 ms. Aceeași mașină, v2 înainte de modificări: LCP mediana 2,63 s (2,25–3,45). Adică **fără regresie, dar ținta ≤2,5 s nu e atinsă în mediană pe mașina asta** (în V2.md aveam 2,25–2,40; mașina e mai lentă acum, și baza arată la fel). Rapoarte: `qa/lh/v2_gz_*.json`.
- Capturi: `qa/shots-checkout/` (fiecare pas, 4 viewport-uri, `_contact_390.png`), video `flux_ridicare.webm` (390×844, ~22 s, flux a).

## Ce n-am putut verifica / ce rămâne
- Nu am telefon real: tastatura mobilă (panoul urcă după `visualViewport`, `scrollIntoView` la focus) e implementată, netestată cu tastatură reală; iOS Safari (instalare, notificări în aplicația instalată, 16.4+) netestat, doar cu UA emulat; WhatsApp ca aplicație (deschiderea `wa.me`) netestată.
- Doar Chromium; nu Firefox/WebKit. Autofill-ul browserului (atribute corecte) netestat în practică.
- Wolt și Bolt nu au link (butoanele nu fac nimic, ca înainte).
- Logo-ul sursă are 150 px: iconițele 512 sunt mărite, deci ușor moi. Cu un logo vectorial/≥512 px se refac la build fără alte modificări.
- Instalare pe Android: `beforeinstallprompt` depinde de euristica Chrome (nu apare la fiecare vizită).
- Miniaturi în tavă: doar cele 3 produse din hero; restul fără poză.

## De confirmat cu SNAQ
Numărul de WhatsApp; dacă mesajul e format potrivit pentru bucătărie (inclusiv rândul „Plată:"); prețurile (de listă Wolt, „orientative"); pragul de 200 lei și „curieri parteneri" (textele clientului, neconfirmate operațional); zona și timpul de livrare (nu sunt promise nicăieri); dacă vor notificări de stare reale (necesită serviciu de push + legătura cu sistemul de comenzi); linkurile Wolt/Bolt; cartofii propuși ca sugestie în tavă (Naked Fries, Cheesy Garlic Fries).
