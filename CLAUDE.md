# SNAQ — site de prezentare (Enso Studio)

Citește asta întâi. Detaliile sunt în `docs/` (ordinea de citit e la final).

## Ce e
Homepage demo pentru **SNAQ** (smashed burgers, Strada Jiului 5, București, IG @snaq.ro), făcut de **Enso Studio** (Eduard, agenție de social media din București) ca să câștige clientul. Clientul a văzut demo-ul, i-a plăcut direcția și a cerut comenzi directe. E un **site de prezentare**: comenzile, platformele și notificările arată real, dar nu sunt legate de niciun sistem.

**Varianta activă e v2:** https://ensogrowthstudio-source.github.io/SNAQ/v2/
Celelalte două (închis `/SNAQ/`, alb `/SNAQ/alb/`) sunt versiuni vechi, păstrate pentru comparație. **Nu le schimba** decât dacă se cere explicit.

## Comenzi
```bash
cd source/motion && npm ci            # o singură dată: GSAP 3 (gitignored)
python3 source/build/build_v5.py      # construiește cele 3 pagini în source/build/dist/
python3 -m http.server 8080 -d source/build/dist   # previzualizare: http://localhost:8080/v2/
```
Build-ul e determinist: aceeași sursă dă exact aceiași octeți (verificat 14.12.2026 față de ce e live).
Deploy: vezi `docs/04-deploy.md` (ramura `gh-pages`). Nu publica fără cererea lui Eduard.

## Structura
```
CLAUDE.md                 acest fișier
docs/                     documentația completă
dist/                     copia build-ului publicat (oglinda lui source/build/dist)
netlify.toml              publică dist/ dacă se leagă Netlify (nu e legat acum)
source/                   spațiul de lucru complet (build-ul rulează de aici)
  build/build_v5.py       scriptul care face tot (citește ux/, motion/, src/, build/snippets/)
  build/products.v5.json  DATELE: produse, prețuri, meniu, ofertă, linkuri, config comenzi
  build/snippets/         CSS/JS pe variante: v2.css, v2.js, tava.js, sw.js, light.css, overrides.css, glue.js
  build/tools/            make_images.py (imagini optimizate), encode_loops.py (video)
  build/img/ build/media/ imagini AVIF/WebP și MP4 optimizate (generate, dar ținute în repo)
  ux/v5.template.html     markup-ul de bază + JS-ul de stare al hero-ului
  motion/                 motion.js (GSAP), motion.css, type.css, cut_layers.py, layers/ (straturi decupate)
  assets/gen/             imaginile și video-urile ORIGINALE generate cu Higgsfield (sursa de adevăr)
  src/                    fisa.md, plan-v5.md, site/src (v4 vechi, fonturi, poze reale mici, logo)
  qa/                     rapoarte de verificare (*.md) + qa/tools (scripturi Playwright)
```

## Reguli care nu se negociază
1. **Nimic inventat.** Prețuri, oferte, program, telefon, ingrediente: doar din sursele din `docs/01-proiect.md`. Ce nu e confirmat rămâne marcat „de confirmat cu SNAQ".
2. **Fără număr de WhatsApp/telefon** în pagină sau în cod până nu-l dă Eduard (`meta.order.whatsapp_number` rămâne `""`).
3. **Imaginile sunt concept generat.** Rândul „Imagini concept generate, se înlocuiesc cu foto SNAQ." rămâne în footer până vin poze reale.
4. **Paginile închis și alb nu se schimbă** când lucrezi pe v2. Verifică sha256 pe `dist/index.html` și `dist/alb/index.html` înainte și după build.
5. **Orice înlocuire din `build_v5.py` are assert pe numărul de apariții.** Dacă un assert pică, înseamnă că sursa s-a schimbat: repară patch-ul, nu scoate assert-ul.
6. **Mobil întâi.** Testează la 360×640, 390×844, 440×956 și 1440×900, cu scroll real prin toată pagina (nu doar capturi în puncte fixe). Vezi `docs/05-qa.md`.
7. **Animăm doar `transform` și `opacity`**, cu fallback pentru `prefers-reduced-motion`. Fără scroll-jacking, fără auto-play pe slider-ul de produse.
8. **Texte în română cu ș/ț cu virgulă**, vorba omului, fără majuscule forțate pe butoane, fără emoji, fără urgență falsă sau recenzii inventate.
9. **Nu publici, nu trimiți nimic clientului.** Eduard decide. Deploy pe `gh-pages` doar când cere el.
10. **Costuri:** nicio generare plătită (Higgsfield etc.) fără costul arătat și „da" de la Eduard. Trial-ul gratuit Higgsfield a expirat pe 28.11.2026.

## Lecții învățate (greșeli de nerepetat)
- Clientul a cerut „mai minimalist, mai puține scrisuri mari". Asta NU înseamnă să scoți elementele de conversie (ofertă, platforme, CTA). Înseamnă ierarhie: un singur lucru tare pe ecran.
- Animațiile legate de scroll (sticky + pași) au produs suprapuneri pe mobil. Widget-urile care pornesc singure când intră în ecran sunt mai sigure.
- Capturile în puncte fixe nu prind bug-uri. Parcurge pagina cu `mouse.wheel` cadru cu cadru și uită-te la fiecare.
- Când pui o imagine generată ca referință în Higgsfield, modelul o copiază și ignoră schimbările din prompt.

## Ordinea de citit în docs/
1. `docs/01-proiect.md` — clientul, feedback-ul lui, ce e confirmat și ce nu, istoricul deciziilor
2. `docs/02-arhitectura.md` — cum funcționează build-ul și fiecare bucată din v2
3. `docs/03-design.md` — culori, fonturi, tokeni, registrul vizual v2
4. `docs/04-deploy.md` — GitHub, gh-pages, Netlify, cum publici și verifici
5. `docs/05-qa.md` — cum testezi, ce e verificat, bug-uri cunoscute
6. `docs/06-imagini.md` — de unde vin imaginile, cum se regenerează și se decupează
7. `docs/07-urmatorul-nivel.md` — ce urmează, în ordine
