# 07 · Următorul nivel

Ordinea propusă. Fiecare punct are o condiție: ce trebuie să existe înainte.

## 0. Întâi: bug-urile lui Eduard
Eduard a spus că mai trimite probleme. Ele au prioritate față de tot ce urmează. Fiecare se reproduce cu `walk.py` sau manual, se repară în `snippets/` sau `build_v2()`, apoi se verifică pe 4 ecrane.

## 1. „Spectacol" în design (cerut de Eduard, amânat la final)
Direcția aprobată în principiu („e bună ideea, dar hai s-o păstrăm la final"): curat ca acum, dar cu momente mari. Spectacolul vine din mâncare și din mișcare, nu din litere mari (clientul nu vrea scris mare).
1. **Burgerul ca scenă:** mult mai mare, ieșit din marginile ecranului, lumină caldă în spate, umbră serioasă, abur. În jurul lui plutesc bucăți reale din el (murături, ceapă, bacon, din `motion/layers/`), cu parallax la mișcarea telefonului sau a mouse-ului.
2. **Culoare per produs:** la schimbare, fundalul trece într-o nuanță a produsului (unt-cheddar la Double Bacon, portocaliul sosului la El Chapo, verde pesto la Roll). Burgerul vechi iese rotindu-se, cel nou cade și se așază.
3. **Un moment de cinema:** o bandă închisă, lată cât ecranul, cu loop-urile video existente (`build/media/`).

Limite: doar cu imaginile existente (fără generări noi fără aprobare); `prefers-reduced-motion` = static. Riscul cunoscut: LCP.

## 2. Comenzi reale (când SNAQ dă datele)
- **WhatsApp:** completează `meta.order.whatsapp_number` (format `407XXXXXXXX`). Rândul „Demo: numărul locației se adaugă la lansare." dispare singur.
- **Prețurile din locație:** înlocuiesc prețurile Wolt din `products.v5.json`. Scoate nota „Prețuri orientative" când sunt confirmate.
- **Plata:** acum mesajul spune „Plată: la ridicare/livrare". Online cu cardul cere un procesator de plăți (Netopia, Stripe etc.) pe firma lor și un backend.
- **Primirea comenzilor:** WhatsApp e suficient la început. Pasul următor: un backend mic (de ex. funcții serverless + bază de date) cu panou pentru bucătărie.

## 3. Curieri externi (faza 2; depinde de contractele SNAQ)
Verificat pe 14.12.2026:
- **Wolt Drive:** livrare de pe site-ul propriu cu curierii Wolt. Are **API**, plug-in-uri de la parteneri și o aplicație web din browser. Singurul cu integrare documentată public. https://explore.wolt.com/cs/lva/wolt-drive
- **Glovo On-Demand:** lansat în 2022, livrează cu flota Glovo comenzile din canalele proprii (site, telefon, aplicație). Nu am găsit documentație publică de API; se discută prin account manager.
- **Bolt Business Delivery** (clientul a zis „Bolt Drive", care e de fapt închiriere de mașini): interfață web, livrări introduse manual sau din CSV, estimare de preț, curier la ora aleasă. API public negăsit.
Concluzie: integrarea directă în checkout e realistă doar cu Wolt Drive. La Glovo și Bolt, comanda se transmite manual sau prin ce acces tehnic le dau ei.

## 4. Notificări reale (vândute ca atu: „primești ofertele din locație")
Partea de oferte e cea mai ușor de făcut real, pentru că nu depinde de sistemul de comenzi.
- Un serviciu de push (de ex. OneSignal; **verifică limitele planului gratuit înainte de a promite**) + integrarea lui în `v2.js` și `sw.js` (workerul serviciului de push are, de regulă, fișierul lui).
- Cineva de la SNAQ (sau Enso, ca serviciu lunar) scrie oferta într-un panou și o trimite tuturor abonaților.
- iOS: merge doar din aplicația instalată pe ecranul principal (iOS 16.4+), cu permisiune cerută la o atingere. Android: direct.
- „Comanda e gata" cere în plus legătura cu sistemul de comenzi (punctul 2).
- După integrare: `meta.order.push_backend: true`, iar UI-ul poate promite starea comenzii.

## 5. Conținut real
Poze și filmări SNAQ (vezi `06-imagini.md`), logo HD, textele confirmate (slogan, program, adresă), linkurile Wolt și Bolt.

## 6. Tehnic
- Repo-ul e public; de făcut privat dacă Eduard vrea (atenție la GitHub Pages pe privat).
- Domeniu propriu (de ex. snaq.ro, dacă e al lor) + Netlify sau GitHub Pages cu domeniu. Doar Eduard umblă la DNS și conturi.
- Minificare JS/CSS (câștig mic, ~6 KB gzip).
- Ținte de 38 px din hero (vezi `05-qa.md`).
- La lansarea finală: scoate linkurile „Vezi varianta pe…" și paginile vechi (închis, alb), dacă nu mai sunt necesare.
