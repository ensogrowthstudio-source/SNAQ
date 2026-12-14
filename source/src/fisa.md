# Fișa · SNAQ · site de prezentare (demo înainte de semnare)
Stare: CIORNĂ · Folosire: planificare · 25.11.2026
Prospect, fără folder de client. Surse: bio Instagram (screenshot Eduard), pagina Wolt (citită 25.11.2026), Eduard. Ce nu e confirmat e la „De confirmat" (rubrica 11).

## Reguli de lucru pe demo (în loc de website.md, care nu există încă)
- Codul: `_lucru/snaq/2026-11-25_site-prezentare/site/`, repo local, ramura `enso/2026-11-25-demo`. Nu există ramură publicată.
- Nu se publică nimic pe snaq.ro. Preview-ul îl pornește Eduard.
- Nu se atinge: domeniul snaq.ro, DNS-ul, conturile clientului.
- Meniul și prețurile stau într-un fișier de date separat, marcat „demo, de confirmat".
- Site-ul are: prezentare, meniu, linkuri către Glovo, Wolt și Bolt (spus de Eduard).

## 0. Antet
| Câmp | Valoare |
|---|---|
| Client · tip · platforme | SNAQ · site de prezentare, o pagină cu secțiuni · mobil întâi |
| Obiectiv · acțiune țintită | omul ajunge la comandă: un tap pe Glovo, Wolt sau Bolt |
| De unde vine omul | bio-ul Instagram (link snaq.ro, acum nefuncțional), căutare, recomandare |
| Omul care intră | cineva din București cu poftă de burger, pe telefon, care vrea să comande acum |
| Referința | fără (de ales la machete, din `1. Enso brain/referinte/`) |
| Ipoteza | un site care duce la comandă în două tap-uri, cu poze reale din bucătărie, bate linkul actual din bio, care nu se deschide |

## 1. Prima zonă (360×640 și 1440×900)
Din: structura-pagina §2 · regula: titlul spune ce e și unde; un buton principal vizibil fără derulare.
- Titlu: „Smashed burgers în București" (ce e + unde). Sub el, sloganul din bio: „Fără povești. Crocant. Suculent. Făcut la noi." (de confirmat, rubrica 11).
- Imagine: o poză reală cu burgerul sau cu smash-ul pe grătar (din `footage/`, de primit).
- Buton principal: „Comandă acum". Deschide alegerea: Glovo, Wolt, Bolt.
- Secundar, mai slab: „Vezi meniul".
- Testul de 5 secunde pe captura 360×640 se rulează la verificare.

## 2. Secțiunile
Din: structura-pagina §3 · regula: ordinea implicită, titluri care spun conținutul.
| # | Secțiune | Conținut |
|---|---|---|
| 1 | Prima zonă | de mai sus |
| 2 | Cum facem un smash burger | 3 poze reale din bucătărie (smash pe grătar, asamblare, sosuri), fiecare cu o legendă care descrie doar ce se vede |
| 3 | Meniul | categoriile din Wolt: Smashed Burgers, Double Smashed Burgers, Smashed Rolls, Loaded Fries, Salate, Sosuri, Băuturi nealcoolice. Produs fără poză = doar în listă |
| 4 | Comandă | un rând: „Comandă pe Glovo, Wolt sau Bolt", cele trei linkuri. Programul de livrare doar după confirmare |
| 5 | Contact | telefon (`tel:`), Instagram, adresă și program după confirmare |
| 6 | Subsol | datele firmei, linkuri legale (de verificat), telefon și program încă o dată |
Fără recenzii (nu avem nicio sursă verificabilă) și fără întrebări frecvente (nu avem întrebări reale).

## 3. Mesaj
Smashed burgers făcuți la tine în bucătărie, comandați în două tap-uri pe platforma pe care o folosești deja. Dovada: pozele din bucătărie (reale, de primit) și linkurile spre cele trei platforme.

## 4. Text (propus; fiecare rând trece prin Poarta A)
| Id | Text | Unde | Sursa |
|---|---|---|---|
| T1 | Smashed burgers în București | titlu prima zonă | bio: „Smashed burgers", București din adresa din bio |
| T2 | Fără povești. Crocant. Suculent. Făcut la noi. | sub titlu | bio Instagram, de confirmat |
| T3 | Comandă acum | buton principal | — |
| T4 | Vezi meniul | buton secundar | — |
| T5 | Cum facem un smash burger | titlu secțiunea 2 | — |
| T6 | Meniul | titlu secțiunea 3 | — |
| T7 | Comandă pe Glovo, Wolt sau Bolt | secțiunea 4 | Eduard |
Title și meta description: scrise după ce se confirmă adresa și programul.

## 5. Tipografie
Din: tipografie.md + structura-pagina · regula: fonturile din `brand.md`; fără Inter, Roboto, Open Sans, Lato, Space Grotesk, Poppins ca text din oficiu.
Brandul nu e scris. Culori măsurate din screenshot (aproximative, ±8 pe canal; exact din fișierul de logo): galben logo ≈ #F8B018, alb, aproape negru ≈ #081010. Fonturile: de aflat dacă SNAQ are font de brand; altfel 2 candidate, verificate pentru ș și ț pe randare înainte de Poarta B. Nu fixez acum.

## 6. Încărcare
Din: incarcare-cognitiva.md · regula: câte lucruri noi pe ecran odată.
Prima zonă: titlu, un rând, o imagine, un buton principal. Butonul secundar e mai slab. Cele trei platforme apar doar după tap pe „Comandă acum", nu toate trei în prima zonă.

## 7. Imagine
Din: structura-pagina §6 · regula: doar poze reale din `footage/`; nimic generat care pretinde a fi produsul.
Unele imagini din grid-ul Instagram arată randate (poster cu mașină și neon, burger cu pahar de gin). Nu le folosesc ca poze de produs până nu confirmi că sunt fotografiate. Din reels (smash, asamblare, mănuși) pot lua cadre, dar am nevoie de fișierele originale, nu de screenshot-uri. WebP, `width` și `height`, text alternativ.

## 10. CTA
Din: decizie.md · regula: un singur CTA principal, repetat identic.
„Comandă acum" în prima zonă, după meniu și la contact. Mereu aceeași acțiune: alegerea Glovo, Wolt, Bolt.

## 11. Verificări de client
- Slogan „Fără povești. Crocant. Suculent. Făcut la noi." · sursa: bio Instagram · bifat: nu
- Prețuri de pe Wolt (ex. Classic 43 lei, Double Classic 56 lei) · sursa: Wolt, nu lista clientului · bifat: nu; intră în demo ca date de lucru
- Telefon +40 784 584 119 · sursa: Wolt · bifat: nu
De confirmat cu clientul (contact încă necunoscut): adresa (Instagram: Strada Jiului 5; Wolt: „virtual venue"), programul local, programul de livrare pe Glovo și Bolt (Wolt: 11:00–22:30), prețurile din local față de aplicații, dacă bere și alcool apar pe site, oferta „3+1 cadou" și loyalty card-ul (apar pe Instagram, nu pe Wolt), datele firmei, linkurile exacte Glovo și Bolt.
