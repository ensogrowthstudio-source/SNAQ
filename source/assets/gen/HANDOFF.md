# HANDOFF A1 (imagini), assets/gen

Imagini concept generate, se înlocuiesc cu foto SNAQ.

## Fișiere OK
| slug | hero.png (4:5, 1856x2304) | exploded.png (2:3, 1696x2528) | loop.mp4 (3:4, 834x1112, 5 s) |
|---|---|---|---|
| double-bacon | ok | ok, 8 straturi | ok |
| double-el-chapo | ok | ok, 9 benzi (cașcavalul se atinge de carne, cheddar+carne = o bandă) | ok |
| italian-beef-roll | ok | ok, 9 straturi, goluri curate | ok, cu rezerve |

## Tăierea exploded-urilor (benzi goale pe rânduri de pixeli)
- double-bacon, 8 benzi, goluri la 2528 px înălțime: 40, 20, 28, 21, 7, 21, 34. Cea mai strâmtă tăietură e bacon/cheddar (7 px). Golurile nu sunt egale, A2 trebuie să taie pe mijlocul fiecărui gol, nu la intervale fixe.
- double-el-chapo, 9 benzi: 49, 39, 13, 12, 18, 28, 28, 40. Ordine sus-jos: chiflă, sos, castraveți, ceapă prăjită, ceapă caramelizată, ceapă crudă, cheddar+carne, cheddar+carne, chiflă bază. Pentru etichete: 2 cărni, cele două felii de cheddar rămân lipite de carne.
- italian-beef-roll, 9 benzi: 66, 58, 41, 44, 43, 41, 46, 61. Ordine: lipie sus, sosuri (pesto + trufe), parmezan, rucola, roșii + roșii confiate, 2 chiftele, cartofi, iceberg, lipie jos.
- Benzile exacte (rânduri) se recalculează cu un prag simplu: rând gol = mai puțin de 1% pixeli diferiți de fundal cu >60 de diferență (suma RGB).

## Ce a picat / rezerve
- double-el-chapo/exploded_rej1.png: doar 5 benzi, sos lipit de chiflă, carnea și cașcavalul lipite. Respins.
- double-el-chapo, a doua încercare la exploded: status nsfw (fals pozitiv). Reformulat neutru, a trecut.
- double-bacon/loop_rej1.mp4: cheddar curgând sub chiflă la final. Respins, păstrat.
- italian-beef-roll/loop.mp4: push-in de aproximativ 25-30% (cerut: foarte lent), produsul începe să iasă din cadru pe lateral în ultimele 1-2 s. Folosiți primele ~3 s sau reduceți din CSS. Nu s-a mai reîncercat.
- Toate loop-urile au push-in mai mare decât cerut (10-30%) și nu sunt bucle perfecte (ultimul cadru diferă de primul). Pentru buclă, folosiți ping-pong sau fade în CSS (doar transform și opacity).
- Fundal hero: colțurile au aproximativ RGB (17,12,7), nu exact #0D0B09 (13,11,9). La roll apare o reflexie slabă pe jos.
- double-bacon/hero: ceapa e caramelizată + cubulețe crude (copiate din referință), nu doar prăjită crocantă. Double El Chapo: referința avea salată, am cerut explicit fără.
- jobs_wait afișează numele modelului ca `nano_banana_2` deși am cerut `nano_banana_pro` în toate apelurile. Nu am putut verifica din partea mea care a rulat efectiv. A fost tot 0 credite.

## Joburi și cost
- 12 joburi de generare: 8 imagini (din care 1 respins pe calitate, 1 nsfw fără rezultat) și 4 video (1 respins).
- 3 upload-uri de referință (media_upload + media_confirm), fără cost.
- Estimările `estimate_image_cost` și `estimate_video_cost` au dat 0 credite, toate generările cu `use_unlim: true`. `balance` la final: 0 credite, plan ultra (neschimbat).
- Fără upscale, remove_background, 1080p sau alte modele plătite. Nu s-a publicat nimic, nu s-au atins alte foldere.
- Unlim-ul gratuit expiră pe 2026-11-28T16:20:54Z.

## De confirmat
- Datele produselor vin din Wolt (25.11.2026), prețurile se confirmă cu SNAQ.
- Toate imaginile sunt concept AI, nu foto reale ale produselor SNAQ.
