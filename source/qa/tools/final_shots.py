"""Capturi finale: hero, swipe pe fiecare produs, Ce are?, panou navigare, meniu, sectiuni, footer. 4 viewport-uri + reduced-motion."""
import sys, json, os
sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *
common.SHOTS = '/home/claude/snaq_v5/qa/shots-final/'
VPS['440x956'] = (440, 956, 2, True)
for k in ('360x640', '390x844'): VPS[k] = (VPS[k][0], VPS[k][1], 2, True)
res = {}
with sync_playwright() as p:
    for vp in ['360x640', '390x844', '440x956', '1440x900']:
        mob = VPS[vp][3]; P = Page(p, vp); P.go(3200); pg = P.pg
        P.shot(f'{vp}_01_hero')
        for i in (1, 2):
            if mob: P.swipe(-170)
            else: pg.keyboard.press('ArrowRight')
            pg.wait_for_timeout(1800); P.shot(f'{vp}_02_swipe_p{i}')
        pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1600)
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2400); P.shot(f'{vp}_03_cearare')
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1400)
        if mob:
            pg.click('#burger'); pg.wait_for_timeout(700); P.shot(f'{vp}_04_nav')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        pg.click('.hero__cta'); pg.wait_for_timeout(700); P.shot(f'{vp}_05_sheet'); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        for sid in ('cum', 'meniu', 'local', 'comanda'):
            pg.evaluate(f"document.getElementById('{sid}').scrollIntoView({{behavior:'instant',block:'start'}})"); pg.wait_for_timeout(1100)
            P.shot(f'{vp}_06_{sid}')
        pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(900); P.shot(f'{vp}_07_footer')
        res[vp] = P.errs; P.close()
    # reduced motion
    P = Page(p, '390x844', reduced=True); P.go(1500); pg = P.pg
    P.shot('390x844_08_reduced_hero')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(800); P.shot('390x844_08_reduced_cearare')
    pg.click('.prod.is-active .prod__explode'); pg.click('.pg[data-step="1"] >> visible=true'); pg.wait_for_timeout(500); P.shot('390x844_08_reduced_next')
    res['reduced'] = P.errs; P.close()
print(json.dumps(res))
