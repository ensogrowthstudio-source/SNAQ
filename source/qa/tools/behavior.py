"""Teste de comportament: swipe, sageti, tab-uri, explode x2, swipe rapid x6, sheet, reduced-motion. Zero pageerror/console error."""
import json, sys
from common import *
CLEAN = """()=>{const h=document.getElementById('hero');const out={};
 const act=[...h.querySelectorAll('.prod.is-active')];out.active=act.length;
 out.leaving=h.querySelectorAll('.is-leaving,.is-entering').length;
 out.exploded=h.querySelectorAll('.is-exploded').length;
 out.dirty=[];h.querySelectorAll('.prod').forEach(p=>{
   const v=p.querySelector('.prod__visual');const s=(v.getAttribute('style')||'');
   if(/transform|opacity|rotate|scale|translate/.test(s)) out.dirty.push(p.dataset.i+':visual:'+s);
   const ps=(p.getAttribute('style')||''); if(/opacity|transform|display/.test(ps)) out.dirty.push(p.dataset.i+':prod:'+ps);
   const L=p.querySelector('.prod__layers');const cs=getComputedStyle(L);
   if(!p.classList.contains('is-exploded')&&(cs.visibility==='visible'&&+cs.opacity>0)) out.dirty.push(p.dataset.i+':layers visible');
   const hi=p.querySelector('.prod__hero');if(p.classList.contains('is-active')&&!p.classList.contains('is-exploded')&&+getComputedStyle(hi).opacity<0.99) out.dirty.push(p.dataset.i+':hero opacity '+getComputedStyle(hi).opacity);
   p.querySelectorAll('.prod__info > *').forEach(e=>{ if(p.classList.contains('is-active')&&(+getComputedStyle(e).opacity<0.99)) out.dirty.push(p.dataset.i+':info '+e.className+' '+getComputedStyle(e).opacity)});
 });
 const w=document.querySelector('.hero__word span');out.word=(w.getAttribute('style')||'');
 out.activeIdx=h.dataset.active;out.tabSel=[...h.querySelectorAll('.hero__tab')].map(t=>t.getAttribute('aria-selected')).join(',');
 return out}"""
res = {}
def check(P, name, expect_idx=None):
    c = P.pg.evaluate(CLEAN)
    ok = c['active'] == 1 and c['leaving'] == 0 and not c['dirty'] and c['word'] == '' or False
    if expect_idx is not None: ok = ok and str(c['activeIdx']) == str(expect_idx)
    res[name] = {'ok': bool(ok), **c}
    print(('OK  ' if ok else 'FAIL'), name, '' if ok else c)
with sync_playwright() as p:
    P = Page(p, '390x844'); P.go(2800); pg = P.pg
    # swipe tactil
    P.swipe(-170); pg.wait_for_timeout(1500); check(P, 'swipe stanga ->1', 1)
    P.swipe(-170); pg.wait_for_timeout(1500); check(P, 'swipe stanga ->2', 2)
    P.swipe(170); pg.wait_for_timeout(1500); check(P, 'swipe dreapta ->1', 1)
    P.swipe(-20); pg.wait_for_timeout(600); check(P, 'swipe scurt (sub prag) ramane 1', 1)
    # sageti tastatura
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1500); check(P, 'sageata dreapta ->2', 2)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1500); check(P, 'sageata dreapta wrap ->0', 0)
    pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(1500); check(P, 'sageata stanga wrap ->2', 2)
    # tab-uri (click + roving tabindex)
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1500); check(P, 'tab click ->1', 1)
    pg.focus('.hero__tab[aria-selected="true"]'); pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1500); check(P, 'tab ArrowRight ->2', 2)
    res['tab focus dupa sageata'] = pg.evaluate("document.activeElement.dataset.i")
    pg.keyboard.press('Home'); pg.wait_for_timeout(1500); check(P, 'tab Home ->0', 0)
    # explode/close de 2 ori la rand
    for r in (1, 2):
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2300)
        st = pg.evaluate("[document.querySelectorAll('.is-exploded').length, getComputedStyle(document.querySelector('.prod.is-active .prod__layers')).visibility, document.querySelector('.prod.is-active .prod__explode').getAttribute('aria-pressed')]")
        print('explode deschis', r, st); res[f'explode deschis {r}'] = st
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2000); check(P, f'explode inchis {r}', 0)
    # explode apoi Esc
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800); pg.keyboard.press('Escape'); pg.wait_for_timeout(1800); check(P, 'explode + Esc', 0)
    # explode apoi swipe (se inchide singur)
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800); P.swipe(-170); pg.wait_for_timeout(1800); check(P, 'explode + swipe ->1', 1)
    # swipe rapid x6
    for k in range(6):
        P.swipe(-170 if k % 2 == 0 else 170, steps=3); pg.wait_for_timeout(70)
    pg.wait_for_timeout(2200); check(P, 'swipe rapid x6')
    # explode imediat dupa schimbare
    pg.click('.hero__tab[data-i="2"]'); pg.wait_for_timeout(120); pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2300)
    res['explode imediat'] = pg.evaluate("[document.querySelectorAll('.is-exploded').length,document.querySelector('.prod.is-active').dataset.i]")
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2000); check(P, 'explode imediat apoi inchis', 2)
    # sheet comanda: de 2 ori, Esc, focus revine
    for r in (1, 2):
        pg.focus('.hero__cta'); pg.click('.hero__cta'); pg.wait_for_timeout(600)
        info = pg.evaluate("({open:document.getElementById('order').classList.contains('is-open'),hidden:document.getElementById('order').hidden,focusInside:document.getElementById('order').contains(document.activeElement),inertMain:document.querySelector('.hero').hasAttribute('inert')})")
        pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab'); pg.keyboard.press('Tab')
        trap = pg.evaluate("document.getElementById('order').contains(document.activeElement)")
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        back = pg.evaluate("({cls:document.activeElement.className,closed:document.getElementById('order').hidden})")
        ok = info['open'] and info['focusInside'] and trap and back['closed'] and 'hero__cta' in back['cls']
        res[f'sheet {r}'] = {'ok': ok, **info, 'trap': trap, **back}
        print('OK  ' if ok else 'FAIL', f'sheet {r}', info, trap, back)
    # sheet: X + backdrop, link Wolt/Bolt nu navigheaza
    pg.click('.hero__cta'); pg.wait_for_timeout(500)
    u0 = pg.url; pg.click('#order .plat[data-platform="wolt"]'); pg.wait_for_timeout(300)
    res['wolt nu navigheaza'] = (pg.url == u0 and len(pg.context.pages) == 1)
    pg.click('#order .x'); pg.wait_for_timeout(500)
    res['glovo href'] = pg.evaluate("document.querySelector('#order .plat[data-platform=glovo]').href")
    res['wolt/bolt href gol'] = pg.evaluate("[...document.querySelectorAll('.plat[data-platform=wolt],.plat[data-platform=bolt]')].every(a=>a.getAttribute('href')==='')")
    # imagini hidratate: toate cele 3 heroes dupa intro
    res['heroes incarcate'] = pg.evaluate("[...document.querySelectorAll('.prod__hero')].map(i=>i.currentSrc.split('/').pop()+':'+i.naturalWidth)")
    res['errs_390'] = P.errs; print('errs', P.errs); P.close()

    # reduced motion
    P = Page(p, '390x844', reduced=True); P.go(1500); pg = P.pg
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(600); check(P, 'RM tab ->1', 1)
    pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(600); check(P, 'RM sageata ->2', 2)
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(900)
    res['RM explode'] = pg.evaluate("({ex:document.querySelectorAll('.is-exploded').length,lay:getComputedStyle(document.querySelector('.prod.is-active .prod__layers')).visibility,labels:[...document.querySelectorAll('.prod.is-active .prod__labels li')].filter(l=>getComputedStyle(l).opacity==='1').length,video:!!document.querySelector('.prod__loop[src]')})")
    print('RM explode', res['RM explode']); P.shot('390x844_07_reduced_explode')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(700); check(P, 'RM explode inchis', 2)
    pg.click('.hero__cta'); pg.wait_for_timeout(400); pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
    res['RM sheet ok'] = pg.evaluate("document.getElementById('order').hidden")
    res['errs_RM'] = P.errs; print('errs RM', P.errs); P.close()
json.dump(res, open('/home/claude/snaq_v5/qa/behavior_report.json', 'w'), indent=1, ensure_ascii=False, default=str)
fails = [k for k, v in res.items() if isinstance(v, dict) and v.get('ok') is False]
print('FAILS:', fails)
