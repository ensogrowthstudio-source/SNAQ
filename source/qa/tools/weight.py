"""Greutatea primei zone (pana la snaq:intro-done, fara video) pe 390x844 DPR3 si 1440x900, si totalul dupa o sesiune."""
import json, time
from common import *
res = {}
with sync_playwright() as p:
    for vp in ('390x844', '1440x900'):
        P = Page(p, vp); pg = P.pg; cdp = P.ctx.new_cdp_session(pg); cdp.send('Network.enable')
        ev = {}; fin = []
        cdp.on('Network.responseReceived', lambda e: ev.__setitem__(e['requestId'], (e['response']['url'], e['type'])))
        cdp.on('Network.loadingFinished', lambda e: fin.append((time.time(), e['requestId'], e['encodedDataLength'])))
        marks = {}
        pg.expose_function('pymark', lambda n: marks.__setitem__(n, time.time()))
        pg.add_init_script("document.addEventListener('snaq:intro-done',()=>window.pymark('intro'))")
        pg.goto(URL, wait_until='load'); pg.wait_for_timeout(3500)
        def sumto(t):
            rows = [(ev[r][0].split('/')[-1] or 'index.html', n) for (ts, r, n) in fin if ts <= t and r in ev and not ev[r][0].startswith('data:')]
            return rows, sum(n for _, n in rows)
        rows, tot = sumto(marks["intro"])
        res[vp] = {'prima_zona_bytes': tot, 'fisiere': rows}
        # total dupa sesiune completa: toate produsele, explode, scroll pana jos
        for i in (1, 2):
            pg.click(f'.hero__tab[data-i="{i}"]'); pg.wait_for_timeout(1600); pg.click(f'.prod[data-i="{i}"] .prod__explode'); pg.wait_for_timeout(1800); pg.click(f'.prod[data-i="{i}"] .prod__explode'); pg.wait_for_timeout(1500)
        pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1500); pg.click('.prod[data-i="0"] .prod__explode'); pg.wait_for_timeout(1500)
        pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(1500)
        for y in range(0, 6000, 800):
            pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(200)
        pg.wait_for_timeout(1000)
        allrows, alltot = sumto(time.time() + 1)
        res[vp]['total_sesiune_bytes'] = alltot; res[vp]['total_fisiere'] = allrows
        res[vp]['errs'] = P.errs
        P.close()
json.dump(res, open('/home/claude/snaq_v5/qa/weight.json', 'w'), indent=1)
for vp, r in res.items():
    print(vp, 'prima zona', round(r['prima_zona_bytes'] / 1024), 'KB:', r['fisiere'], '| total sesiune', round(r['total_sesiune_bytes'] / 1024), 'KB', r['errs'])
