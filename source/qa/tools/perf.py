"""CPU 4x + inregistrare video 390x844: intro + 2 schimbari + explode. Long tasks + intervale rAF + octeti pe faza."""
import json, glob, os, shutil, time
from common import *
VDIR = '/tmp/a4/vid'; shutil.rmtree(VDIR, ignore_errors=True)
out = {}
with sync_playwright() as p:
    P = Page(p, (390, 844, 1, True), throttle=4, video=VDIR); pg = P.pg
    pg.add_init_script("""window.__fr=[];(function f(t){ if(window.__last) window.__fr.push([Math.round(t),+(t-window.__last).toFixed(1)]); window.__last=t; requestAnimationFrame(f)})(0);requestAnimationFrame(function f(t){ if(window.__last2!==undefined) window.__fr.push([Math.round(t),+(t-window.__last2).toFixed(1)]); window.__last2=t; requestAnimationFrame(f)})""")
    # simplu: un singur bucle rAF
    pg.add_init_script("window.__fr=[];window.__last2=undefined;")
    t0 = time.time(); pg.goto(URL, wait_until='load'); pg.wait_for_timeout(3000)
    mark = {}
    def phase(name):
        mark[name] = pg.evaluate("performance.now()")
    phase('intro_end')
    out['bytes_pana_la_intro_end'] = sum(r[2] for r in P.reqs if not r[0].startswith('data:'))
    out['req_pana_la_intro_end'] = [(r[0].split('/')[-1], r[2]) for r in P.reqs if not r[0].startswith('data:')]
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1500); phase('change1')
    P.swipe(-170); pg.wait_for_timeout(1500); phase('change2')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2200); phase('explode')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800); phase('close')
    pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(2500); phase('change3 + video')
    lt = pg.evaluate("window.__lt"); fr = pg.evaluate("window.__fr")
    out['long_tasks'] = lt; out['marks_ms'] = {k: round(v) for k, v in mark.items()}
    ivs = [x[1] for x in fr]
    if ivs:
        import statistics
        ivs_s = sorted(ivs)
        out['frames'] = {'n': len(ivs), 'median_ms': statistics.median(ivs), 'p95_ms': ivs_s[int(len(ivs_s) * .95)], 'max_ms': max(ivs), 'gt33': sum(1 for v in ivs if v > 33.4), 'gt50': sum(1 for v in ivs if v > 50), 'gt100': sum(1 for v in ivs if v > 100)}
    out['errs'] = P.errs
    out['bytes_total_sesiune'] = sum(r[2] for r in P.reqs if not r[0].startswith('data:'))
    P.ctx.close()
    vids = glob.glob(VDIR + '/*.webm'); shutil.copy(vids[0], '/home/claude/snaq_v5/qa/demo_390.webm') if vids else None
    P.b.close()
json.dump(out, open('/home/claude/snaq_v5/qa/perf_cpu4x.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k not in ('req_pana_la_intro_end',)}, indent=1)); print(out['req_pana_la_intro_end'])
