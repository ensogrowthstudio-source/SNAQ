# SNAQ · homepage v5 · planul mare
Stare: POARTA A APROBATĂ (25.11.2026, 22:47) · 25.11.2026 · scris pe Opus, implementarea pe Sonnet
Sursa adevărului pentru ce e confirmat: `fisa.md` (rubrica 11). Ce nu e confirmat nu intră pe pagină ca fapt.

---

## 1. Diagnosticul v4 (măsurat, nu impresie)

Capturi Playwright la 390×844 și 1440×900, fără erori în consolă.

| # | Constatare | Cum am verificat | Gravitate |
|---|---|---|---|
| 1 | Hero-ul vinde o iconiță, nu mâncare. Burgerul SVG pe disc galben arată a aplicație de livrare, nu a smash burger. | captură | critic |
| 2 | Meniul: aceeași iconiță pe 7 produse, fără ingrediente. Nimic nu face poftă, nimic nu ajută la alegere. | captură | critic |
| 3 | Pe desktop pagina are 1498 px în viewport de 1440: banda înclinată (`DIV.band`, `.track` 2757 px) iese din ecran. | `getBoundingClientRect` | moderat |
| 4 | „Comandă" pe desktop: titlu uriaș + listă pe o treime, restul galben gol. „Link de adăugat" la Glovo și Bolt pare neterminat. | captură | moderat |
| 5 | „Pe plită": 6 cadre de înălțimi diferite, legende nealiniate; cadrele de 274 px se văd moi. | captură | moderat |
| 6 | O imagine fără `alt` (logo PNG); un `h3` gol; linkurile din meniul de sus au 39 px înălțime (sub 44); `@snaq.ro` din subsol are 15 px. | Playwright | minor (WCAG 2.5.5, 1.1.1) |
| 7 | Nicio dovadă socială, niciun program, niciun „e deschis acum". Omul nu știe dacă poate comanda acum. | captură | moderat |

Contraste (calculate): galben #F8B018 pe #0D0B09 ≈ 10,5:1 ✅ · negru pe galben ≈ 10:1 ✅ · **alb pe galben 1,87:1 ❌** (nu se folosește niciodată) · gri #B9B0A2 pe fond ✅.

Ce merge și rămâne: ordinea hero → meniu → poveste → local → comandă; fluxul „Adaugă → listă → total → dock"; „Alege pentru mine"; Anton + Archivo; galbenul; `prefers-reduced-motion` și `:focus-visible` există deja.

**Concluzia:** v4 e o aplicație de comandă corectă, fără poftă și fără personalitate. v5 trebuie să rezolve poftă + încredere, fără să strice comanda în 2 tap-uri.

---

## 2. Omul și psihologia paginii

**Cine intră:** din bio-ul de Instagram, pe telefon, flămând, seara, cu o aplicație de livrare deja instalată. Nu citește. Decide în 5–10 secunde dacă comandă de aici sau închide.

**Ce trebuie să simtă, în ordine:**
1. **Poftă** (0–2 s): textură reală. Crustă, brânză care curge, chiflă lucioasă. Pofta vine din detaliu de aproape, nu din burger întreg mic.
2. **„E altceva"** (2–5 s): smash = carne strivită pe plită, crustă. Verbul e marca: *strivim*. Asta îi separă de orice burgerie.
3. **„Pot acum"** (5–8 s): e deschis, ajunge, pe aplicația mea.
4. **„Știu ce iau"** (8–30 s): 3 burgeri recomandați, nu 7 egali; sau „Alege pentru mine".
5. **Acțiune**: 2 tap-uri până în aplicația de livrare.

**Pârghii folosite, cinstit:**
| Pârghie | Cum o folosim | Ce NU facem |
|---|---|---|
| Poftă vizuală | straturi foto mari, abur, brânză topită, mișcare lentă | mâncare care nu e a lor |
| Reducerea alegerii | 3 burgeri „semnătură" în față, restul în listă; „Alege pentru mine" | ascundem meniul |
| Ancorare de preț | prețul mare, lângă produs; „Double" lângă „Classic" | prețuri barate false |
| Urgență | „Deschis acum · închide la 22:30" (doar cu program confirmat); 3+1 până pe 31.12 (doar confirmat) | numărători false, „ultimele bucăți" |
| Familiaritate | „comanzi pe aplicația pe care o ai deja"; ținem minte ultima platformă aleasă | |
| Dovadă socială | postări reale de pe IG-ul lor, când avem acordul | recenzii inventate (nu avem sursă) |
| Efort mic | CTA mereu în zona degetului, dock lipicios | scroll-jacking, intro care blochează |

---

## 3. Conceptul: „Strivit pe plită"

O singură idee care leagă tot: **burgerul se desface și se reface** în fața ta. Mecanica din referința Dribbble (burger întreg → straturi cu etichete → următorul burger), adaptată la SNAQ:
- fond închis de marcă, nu roșu;
- burger smash (carne subțire, crustă dantelată, brânză topită), nu „supreme" cu de toate;
- cuvântul mare din spate e **SMASH** (aprobat);
- adâncimea vine din bucăți blurate în prim-plan (felii de roșie, salată, scântei de grăsime), coapte în imagine, nu `filter: blur`.

Ce luăm din referință: mecanica (slider de burgeri, explodare cu etichete, prim-plan blurat). Ce nu luăm: compoziția, culorile, burgerul, frunzele.

---

## 4. Structura homepage-ului (mobile first)

### S0 · Bara de sus (lipicioasă, fond plin)
`logo · ● Deschis acum (închide la 22:30) · [Comandă]`
Statusul „deschis" se calculează din programul confirmat. Fără program confirmat: statusul lipsește, nu se ghicește.

### S1 · Hero: „Burgerul zilei" (slider, 3 burgeri semnătură)
**390×844:**
- sus: eticheta mică `01 / 03 · SNAQBURGER` și prețul;
- centru (60% din ecran): burgerul foto, mare, cuvântul SMASH uriaș în spate, ieșit din ecran în stânga și dreapta, cu burgerul peste el;
- jos, în zona degetului: `[Comandă acum]` (plin) + `Ce are?` (secundar);
- swipe stânga/dreapta = alt burger; puncte de paginare sub burger.

**Animația:**
1. La încărcare: burgerul vine „ca pus pe masă" (cade 24 px, se așază, umbra se strânge), 600 ms. Cuvântul din spate alunecă puțin. O singură dată.
2. Tap pe „Ce are?": straturile se desfac vertical (stagger 60 ms, ease out), etichetele apar pe o singură parte cu fire scurte. Al doilea tap le strânge la loc.
3. Swipe: burgerul actual iese pe orizontală cu ușoară rotire, următorul intră din cealaltă parte, cuvântul din spate și culoarea de accent se schimbă.
4. Pe desktop (1440): textul și CTA-ul în stânga, burgerul în dreapta; etichetele pe ambele părți; săgeți sus/jos ca în referință; tastele ← → merg.

**Text:** H1 real pentru SEO și cititor de ecran, „Smashed burgers în București", scris mic deasupra; cuvântul uriaș e decorativ (`aria-hidden`).

### S2 · „Cum se face un smash" (singurul moment legat de scroll)
3 pași, fiecare cât un ecran, burgerul se construiește din straturi pe măsură ce derulezi:
1. **Bila** pe plită → 2. **Presa** strivește, apare crusta → 3. **Brânza** cade și se topește, chifla se închide.
Scroll natural, fără blocare. Fiecare pas are un rând de text. Dacă e prea scump pe telefon slab sau există `prefers-reduced-motion`: trei imagini statice, una sub alta.
Variantă dacă straturile nu ies bine: clipul vertical generat (9:16, deja făcut), pe buclă, fără sunet, cu poster.

### S3 · Meniul
- Tab-uri: Burgeri · Double · Rolls · Cartofi · Salate · Sosuri · Băuturi (din Wolt).
- Burgerii au card cu imaginea compusă din aceleași straturi (Classic = mai puține, Double = două carne). Hover/tap: mică „asamblare" de 400 ms.
- Ingredientele scrise sub nume, doar din descrierile Wolt (de copiat și citat).
- Restul categoriilor: listă curată, fără poză și fără iconiță repetată.
- Grilă: 2 coloane pe mobil, 3 pe desktop, fără goluri (ultimul card lat dacă rămâne singur).
- „Alege pentru mine" rămâne: animă slider-ul de straturi ca o mașină cu fise, se oprește pe un burger, „Adaugă".

### S4 · Oferta 3+1 (doar după confirmare)
Bandă galbenă cu text negru (contrast 10:1). „3+1 cadou până pe 31.12" și ce înseamnă, într-un rând. Fără confirmare, secțiunea lipsește complet.

### S5 · Localul: „Vino pe Jiului 5"
Poza reală a interiorului (cea mai bună imagine reală pe care o avem), adresa, programul, „Deschide în Maps". Pe mobil: poza pe toată lățimea, textul sub ea.

### S6 · Comandă (final)
Pe mobil: lista ta (dacă ai adăugat ceva) + cele 3 platforme pe toată lățimea, ultima platformă folosită pusă prima, marcată „ai comandat pe Wolt data trecută". Pe desktop: lista și platformele pe două coloane, fără galben gol.
Decizie Eduard: toate 3 (Glovo, Wolt, Bolt) apar ca butoane, toate fără link deocamdată (`href` gol, fără „Link de adăugat" vizibil). Linkurile se pun după confirmarea SNAQ.

### S7 · Subsol
Instagram, adresă, program, telefon (doar confirmate), mențiunea de demo și „imagini concept generate, se înlocuiesc cu foto SNAQ".

### Dock (din v4, păstrat)
Apare după hero, dispare la secțiunea finală. Arată numărul de produse și totalul dacă ai listă, altfel „Ți-e foame? · Comandă".

---

## 5. Sistemul vizual

| Element | Decizie |
|---|---|
| Fond | #0D0B09 (aproape negru cald), textură fină de zgomot 3–4% |
| Accent | galben #F8B018; negru pe galben, niciodată alb pe galben |
| Al doilea accent | lilac #9D8CE0 (mănușile din filmări), doar în detalii (paginare, etichete), max 5% din ecran |
| Crem | #F8F3E8 pentru text lung pe fond închis |
| Titluri | Anton (display), majuscule, linii strânse |
| Text | Archivo 400/700 |
| Etichete ingrediente | Archivo 700, 13 px, cu fir de 1 px galben |
| Fotografie | aceeași lumină de studio pe toate straturile, fundal transparent, umbră comună |
| Colțuri | 14–20 px pe carduri și butoane, constant |
| Interzis | gradient decorativ, glassmorphism, emoji în UI, iconițe de burger repetate, text alb pe galben |

Regula anti-„făcut de AI": o singură idee vizuală forte (burgerul care se desface), totul în rest liniștit; tipografie mare și aliniată, nu decor.

---

## 6. Sistemul de animație

**Motor:** GSAP + ScrollTrigger (gratuite și pentru uz comercial, toate plugin-urile, conform gsap.com). Nu CSS scroll-driven: Safari iOS 18 și mai vechi nu le suportă.

| Token | Valoare |
|---|---|
| rapid | 180 ms, `power2.out` (butoane, tab-uri) |
| mediu | 400 ms, `power3.out` (carduri, etichete) |
| lent | 650 ms, `expo.out` (burgerul se așază, slider) |
| stagger straturi | 60 ms |

Reguli:
- doar `transform` și `opacity`; `will-change` doar în timpul animației;
- un singur moment mare pe ecran odată;
- nimic nu blochează conținutul: textul și CTA-ul sunt vizibile din primul cadru;
- `prefers-reduced-motion`: burgeri statici, slider cu tranziție de opacitate, fără explodare animată (straturile apar direct desfăcute);
- swipe cu prag de 40 px și fără să blocheze scroll-ul vertical;
- auto-avans slider: NU (WCAG 2.2.2 și enervant).

---

## 7. Texte (UX copy), aprobate: se folosește coloana „Text propus"

| Id | Unde | Text propus | Alternativă |
|---|---|---|---|
| T1 | H1 mic | Smashed burgers în București | — |
| T2 | cuvânt decorativ | SMASH | — |
| T3 | sub burger | Noi strivim. Tu mănânci. | Crocant. Suculent. Fără povești. (din bio, de confirmat) |
| T4 | CTA principal | Comandă acum | — |
| T5 | CTA secundar hero | Ce are? | Vezi ce e în el |
| T6 | S2 titlu | Cum se face un smash | — |
| T7 | S2 pași | Bila pe plită. · Strivită, până face crustă. · Brânza, cât e fierbinte. | — |
| T8 | meniu | Nu te poți hotărî? · Alege pentru mine | — |
| T9 | status | Deschis acum · închide la {ora} / Închis · deschide la {ora} | — |
| T10 | final | Comandă pe aplicația pe care o ai deja. | — |
| T11 | dock gol | Ți-e foame? · Comandă | — |
| T12 | dock cu listă | {n} produse · {total} lei · Comandă | — |
| T13 | listă goală | Lista e goală. Apasă „Adaugă" la ce-ți place. | — |
| T14 | copiere listă | Lista e copiată. Lipește-o în aplicație la „Mențiuni". | — |

Același verb peste tot: „Comandă". Nu „Order", nu „Cumpără".

---

## 8. Accesibilitate (WCAG 2.1 AA), de bifat în implementare

- H1 real, ordine h1 → h2 → h3, fără titluri goale.
- `alt` la toate imaginile reale; straturile decorative `alt=""`; burgerul compus are `alt` cu numele și ingredientele.
- Slider: `role="region"` + `aria-roledescription="carusel"`, butoane „Burgerul anterior / următor" cu nume, `aria-live="polite"` pe numele burgerului, săgeți ← → de pe tastatură.
- „Ce are?" = buton cu `aria-expanded`; etichetele sunt și listă text pentru cititorul de ecran.
- Ținte de atingere minim 44×44 (inclusiv meniul de sus și linkul de Instagram).
- Focus vizibil pe fond închis și pe galben (contur dublu negru/galben).
- Zoom 200% fără tăieturi; text în `rem`.
- Video: fără sunet, cu buton de pauză dacă rulează peste 5 s.

---

## 9. Performanță (buget)

| Ce | Buget |
|---|---|
| Prima zonă pe 4G | sub 600 KB (HTML + CSS + fonturi subset + primul burger) |
| Un strat de burger | WebP, 2x pentru 390 px, ~30–60 KB |
| GSAP + ScrollTrigger | ~45 KB gz (se măsoară) |
| Video S2 (dacă se folosește) | sub 1,5 MB, 720p, încărcat leneș, cu poster |
| LCP mobil | sub 2,5 s; CLS sub 0,1 |

Burgerul din hero are dimensiuni fixate (fără salt de layout). Restul burgerilor se încarcă după primul.

---

## 10. Imaginile de generat (Higgsfield, gratuit până sâmbătă 28.11, 18:20)

Regula: ingrediente doar cele din filmările SNAQ (chiflă brioche, carne smash cu crustă, cheddar topit, salată, roșie, sos alb, bacon dacă apare la Double Bacon pe Wolt). Toate marcate „concept".

| # | Ce | Model | Câte |
|---|---|---|---|
| G1 | Burger „exploded" din lateral, straturi depărtate vertical, fundal uniform, lumină de studio. Probă de calitate: dacă arată a plastic, ne oprim. | Nano Banana Pro 2K | 3 variante |
| G2 | Aceeași lumină: chiflă jos, chiflă sus, carne cu crustă, carne dublă, brânză topită, salată, roșie, sos (straturi separate dacă G1 nu se taie curat) | Nano Banana Pro 2K | 4–8 |
| G3 | Bucăți pentru prim-plan (felie de roșie, frunză, picături de grăsime), de blurat | Nano Banana Pro 2K | 2 |
| G4 | S2 de rezervă: clipul 9:16 existent (deja generat, bun) | — | 0 |

Ordinea: G1 → stop, alegi tu → G2/G3. Câte una odată. Fundalul se scoate local (rembg) sau prin Adobe, nu prin `remove_background` din Higgsfield (plătit).

---

## 11. Fazele pentru Sonnet (implementare)

Cod: `_lucru/snaq/2026-11-25_site-prezentare/site/src/v5.html` + `build_v5.py` (v2–v4 rămân neatinse). Un singur fișier de ieșire `snaq-demo-v5.html`, imagini inlinate cum cere regula casei. GSAP adus din npm și inlinat (fără CDN).

| Faza | Ce iese | Poarta |
|---|---|---|
| 0 | acest plan + textele T1–T14 aprobate | A (Eduard) |
| 1 | G1, 3 variante → Eduard alege | alegere |
| 2 | prototip S1 pe mobil, un singur burger, cu „Ce are?" | Eduard pe telefon |
| 3 | S1 complet (3 burgeri, swipe, desktop) + S2 | B parțial |
| 4 | S3–S7 + dock, corecțiile din §1 | B |
| 5 | verificare: 360/390/1440, consolă fără erori, Lighthouse mobil, contrast, tastatură, reduced-motion, greutate | B final |

---

## 12. De confirmat cu SNAQ (blochează doar secțiunile lor)

- linkurile Glovo și Bolt · programul (local + livrare) · telefonul · oferta 3+1 și termenul · adresa (Wolt zice „virtual venue") · prețurile (luate de pe Wolt) · slogan-ul din bio · descrierile/ingredientele pe produs · acordul pentru postări IG ca dovadă socială.
