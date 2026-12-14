# 01 · Proiectul și clientul

## Cine
- **Enso Studio** (ensostudio.ro): agenție de social media din București. Lucrează singur **Eduard**. Comunicare: română, informal, scurt, direct; vrea critică, nu aprobare.
- **SNAQ**: smashed burgers, **Strada Jiului 5, București**, Instagram **@snaq.ro**. Livrează pe Glovo, Wolt și Bolt. Pe 14.12.2026 era încă prospect (nesemnat), dar a răspuns pozitiv la demo.
- Folderul de lucru al lui Eduard pe Mac: `~/EnsoStudio/_lucru/snaq/2026-11-25_site-prezentare/` (acolo sunt și `fisa.md`, `plan-v5.md`, versiunile v2–v4 vechi și o copie a build-urilor în `site/v5_27nov/`).

## Feedback-ul clientului (14.12.2026, verbatim)
> „Poate fi o direcție bună dacă îl adaptăm puțin la stilul nostru. Mi se pare puțin cam încărcat cu prea multe scrisuri mari care îți distrag atenția. Ex.: cuvântul Smash din spatele burgerului. Îl văd oleacă mai minimalist, puțin mai elegant. Dar direcția îmi place și cred ca avem nevoie de așa ceva.
> Ideal este să integrăm prețurile noastre din locație cu posibilitatea de a da comandă cu pickup sau pt comenzi mai mari de 200 de lei facem noi livrarea sau integrare cu bolt drive, Glovo on demand și cred ca mai este unul, unde ne folosim de flota lor.
> Eu sunt mai mereu la locație, te aștept oricând să discutăm mai pe îndelete."

Cum l-am citit:
- **„Prea multe scrisuri mari"** = problemă de ierarhie, nu un element anume. SMASH nu s-a scos, s-a rafinat (filigran ton pe ton).
- **Stilul lor** = sobru. Bio-ul de Instagram (neconfirmat ca slogan oficial): „Fără povești. Crocant. Suculent. Făcut la noi."
- **Comenzi directe:** ridicare din locație; livrare proprie peste 200 lei; altfel curieri externi.
- **„Bolt Drive"** e închiriere de mașini. Serviciul de curierat se numește **Bolt Business Delivery**. „Mai e unul" = aproape sigur **Wolt Drive**. Al treilea e **Glovo On-Demand**. Detalii în `07-urmatorul-nivel.md`.

## Ce a cerut Eduard după feedback (în ordine)
1. Versiune pe alb (`/alb/`), apoi o variantă rafinată după feedback (`/v2/`).
2. Elementele de conversie rămân: ofertă Glovo, butoane Glovo/Wolt/Bolt, CTA-uri. Prima încercare de v2 le-a scos, Eduard a respins-o: „ai golit site-ul". Le-am readus.
3. „Spectacol" în design. Amânat: ideile sunt în `07-urmatorul-nivel.md`.
4. Tavă (coș) + checkout după best practice. Ridicarea trimite un mesaj către locație; livrarea cere datele omului.
5. PWA cu notificări + anunțarea lor ca atu. Promisiunea: „primești notificări cu ofertele valabile în locație". E o secțiune proprie, nu o notă de subsol.
6. Fără număr de telefon/WhatsApp pentru moment.
7. Rafinare „Cum se face un smash" și a telefonului cu notificări.
8. Ultimul mesaj al lui Eduard: „tot site-ul e plin de bug-uri". Bug-urile găsite de noi sunt reparate (vezi `05-qa.md`). Eduard a spus că mai trimite probleme, pe care nu le-am primit încă.

## Date: sursă și stare
| Informație | Valoare în site | Sursă | Stare |
|---|---|---|---|
| Adresa | Strada Jiului 5, București | Instagram | de confirmat (Wolt zice „virtual venue") |
| Prețuri meniu | ex. Classic 43, Double Bacon 52 lei | pagina Wolt, 25.11.2026 | **orientative**; clientul vrea prețurile din locație |
| Prețuri hero / tavă | 52 / 60 / 60 lei | Wolt, preț de listă | orientative |
| Ofertă Glovo | -20% la unele articole, -25% cu Glovo Prime | pagina Glovo, 25.11.2026 | fără dată de final; poate fi expirată |
| Prețuri Glovo | Double Bacon 41,80 / 52; Double El Chapo 48,20 / 60; Italian Beef Roll 52,20 / 65 lei | Glovo, 25.11.2026 | doar ca date; v2 arată prețul de listă, nu pe cel Glovo |
| Link Glovo | https://kaspi.glovoapp.com/ro/ro/bucharest/stores/snaq-buc | dat de Eduard | de verificat că se deschide |
| Link Wolt / Bolt | gol | — | de primit de la SNAQ |
| Ingrediente pe produs | din descrierile Wolt | Wolt, 25.11.2026 | de confirmat; Double Bacon are 1 carne, Double El Chapo are 2 |
| Prag livrare proprie | 200 lei | clientul | confirmat de client, neoperaționalizat (zonă, timp necunoscute) |
| Telefon / WhatsApp | nimic în site | — | decizie Eduard: fără număr până la lansare |
| Program | nicăieri în site | Wolt zice 11:00–22:30 | de confirmat |
| Logo | `source/src/site/src/img/logo.png`, 150 px | Instagram | prea mic pentru iconițe PWA; trebuie logo HD |

Fișierul cu toate datele: `source/build/products.v5.json` (`meta` + `products` + `menu`).

## De întrebat la SNAQ (lista deschisă)
Prețurile din locație; numărul de WhatsApp pentru comenzi; cum încasează (cash/card la ridicare/livrare); cine primește comenzile și pe ce (telefon, tabletă); zona și timpul pentru livrarea proprie; dacă au cont la Wolt Drive / Glovo On-Demand / Bolt Business Delivery; linkurile Wolt și Bolt; până când ține oferta Glovo; logo HD; poze/filmări reale (sau le facem noi); dacă vor și social media (pachet).

## Istoric scurt al versiunilor
| Versiune | Unde | Ce e |
|---|---|---|
| v2–v4 | doar pe Mac | prime demo-uri; v4 judecat „ieftin" |
| v5 închis | `/SNAQ/` | hero cu 3 promoții, motion GSAP, burger care se desface, video loop |
| v5 alb | `/SNAQ/alb/` | același, pe alb cald, fără video |
| **v2** | `/SNAQ/v2/` | **activ**: registru sobru, tavă + checkout WhatsApp, PWA, secțiunea Aplicația, widget „Cum se face un smash" |
