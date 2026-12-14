# 04 · GitHub și deploy

## Unde e
- Repo: **https://github.com/ensogrowthstudio-source/SNAQ** (contul `ensogrowthstudio-source`, al lui Eduard). **Public.** Dacă trebuie făcut privat: Settings → Danger Zone → Change visibility. GitHub Pages pe repo privat cere plan plătit; verifică înainte.
- Ramuri:
  - `enso/2026-11-26-snaq-v5`: ramura de lucru și **ramura implicită** a repo-ului. Conține `CLAUDE.md`, `docs/`, `source/`, `dist/`, `netlify.toml`.
  - `gh-pages`: **ce e live.** Conține doar build-ul (`index.html`, `alb/`, `v2/`, `img/`, `media/`) + `.nojekyll`.
- GitHub Pages servește `gh-pages` din rădăcină: https://ensogrowthstudio-source.github.io/SNAQ/
  - v2: `/SNAQ/v2/` · închis: `/SNAQ/` · alb: `/SNAQ/alb/`
  - Toate căile din pagini sunt relative (site-ul stă pe subcalea `/SNAQ/`). Nu introduce căi absolute (`/img/...`).
- Netlify: `netlify.toml` publică `dist/` (fără build, cu cache lung pe `img/` și `media/`). **Nu e legat la nimic acum.** Doar Eduard se loghează în Netlify.

## Cum publici (doar când cere Eduard)
```bash
# 1. build + verificare (vezi 05-qa.md)
python3 source/build/build_v5.py
sha256sum source/build/dist/index.html source/build/dist/alb/index.html   # trebuie neschimbate dacă ai lucrat doar pe v2

# 2. ramura de lucru: sursa + oglinda dist/
rm -rf dist && cp -r source/build/dist dist
git add -A && git commit -m "v2: <ce s-a schimbat>" && git push origin enso/2026-11-26-snaq-v5

# 3. live: ramura gh-pages
git worktree add ../snaq-pages gh-pages          # o singură dată
cp -r source/build/dist/. ../snaq-pages/         # păstrează .nojekyll
cd ../snaq-pages && git add -A && git commit -m "Deploy: <ce>" && git push origin gh-pages
```
Dacă ai șters fișiere din build, șterge-le și din `../snaq-pages` (de exemplu cu `rm -rf v2 && cp -r ../SNAQ/source/build/dist/v2 v2`).

## Verificare după publicare (GitHub Pages întârzie ~1 minut)
```bash
sleep 70
curl -s -o /dev/null -w "%{http_code}\n" https://ensogrowthstudio-source.github.io/SNAQ/v2/
curl -s https://ensogrowthstudio-source.github.io/SNAQ/v2/ | grep -c "<un text nou din schimbare>"
```
Apoi deschide pagina live în Playwright la 390×844 și verifică 0 `pageerror` și 0 răspunsuri ≥ 400.

**Cache:** v2 are service worker. Cine a deschis deja site-ul sau l-a instalat primește versiunea nouă abia la a doua încărcare. Spune-i lui Eduard: „refresh; dacă e instalat, închide și redeschide aplicația".

## Mac-ul lui Eduard
`~/EnsoStudio/_lucru/snaq/2026-11-25_site-prezentare/site/` are copii vechi (`v5/`, `v5_final/`, `v5_27nov/`) și sursele v2–v4. Sursa de adevăr pentru cod e **acest repo**, nu Mac-ul.
