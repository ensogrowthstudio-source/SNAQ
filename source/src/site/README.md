# SNAQ — propunere de design (demo, nu e site oficial)

- `direction-a.html`, `direction-b.html`: două direcții, fișiere de sine stătătoare (fonturi și imagini inlinate).
- Sursa: `a.html` (șablon cu %%placeholdere%%), `build_common.py` (meniu, burger SVG, asamblare), `build_a.py`, `build_b.py` (B = același schelet + CSS de suprapunere).
- Reconstruire (în container): căile din scripturi pointează la /home/claude/snaq; schimbă `ROOT` și `OUT` dacă muți folderul.
- Meniul și prețurile (`MENU` în build_common.py): demo, de confirmat. Sursa: pagina SNAQ de pe Wolt, 25.11.2026.
- Linkuri: Wolt real; Glovo și Bolt = „link de adăugat" (nu avem linkurile).
- Poze reale: doar cadre mici din filmările SNAQ (low-res) și poza interiorului trimisă de Eduard. Burgerul din hero și din secțiunea „Cum facem" e ilustrație SVG, nu poza produsului.
- Nimic publicat. Doar Eduard publică.

## v2 (25.11.2026, direcția A rafinată)
- `snaq-demo-v2.html` = varianta de lucru. Sursa: `src/v2.html` + `build_v2.py`. `direction-a.html` / `direction-b.html` rămân ca istoric.
- UX de conversie: 3 platforme la 1 tap în hero, bară de comandă lipicioasă (dock) după hero, meniu cu + / − și listă (total, copiabilă, persistă în sesiune), tab-uri cu contor, secvență: hero → meniu → poveste → local → comandă.
- Evenimente de măsurare pregătite (`data-cta` + `dataLayer.push`), neconectate la nicio unealtă de analiză.

## v3 (25.11.2026, după review critic) — varianta curentă
- `snaq-demo-v3.html`. Sursa: `src/v3.html` + `build_v3.py` (scena SVG din hero e în build_v3.py). Font titluri: Rammetto One (OFL, subset cu ș ț ă â î).
- Direcție: pop-poster / bandă desenată pe ADN-ul SNAQ (galben, negru, lilac de la mănuși, tabla ondulată din local).
- Hero: „Noi strivim. Tu mănânci." + animație SMASH (3 s, o singură dată, reluabilă la tap) + bloc de comandă Glovo/Wolt/Bolt + sticker 3+1.
- Ilustrația folosește doar ingrediente văzute în filmările SNAQ (chiflă, carne, brânză, salată).
- De confirmat cu SNAQ: oferta 3+1 și termenul, adresa, prețurile (Wolt), linkurile Glovo și Bolt, slogan-ul.

## v4 (25.11.2026) — varianta curentă, pe baza v2 (v3 respins: prea „cartoon")
- `snaq-demo-v4.html`. Sursa: `src/v4.html` + `build_v4.py`. Fonturi: Anton + Archivo.
- Hero: titlu pe un rând, mai mic; animație smash rafinată (fără contururi, disc galben de brand); un singur CTA „Comandă acum".
- Platformele: listă pe toată lățimea (fereastra de comandă + secțiunea finală), nu 3 butoane alăturate.
- Meniu cu „Adaugă" + „Alege pentru mine"; cadre reale pe secțiune galbenă; dock „Ți-e foame?".
