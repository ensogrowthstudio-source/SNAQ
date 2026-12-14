#!/usr/bin/env python3
"""Capturi suplimentare: variante SMASH, desktop, reduced-motion, fara straturi, interrupt rapid. -> shots/var_*.png"""
import threading, http.server, socketserver, functools, os, json
from playwright.sync_api import sync_playwright
ROOT='/home/claude/snaq_v5'; SH=ROOT+'/motion/shots'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',8767),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start()
U='http://127.0.0.1:8767/motion/demo.html'; errs=[]
def hook(pg):
    pg.on('pageerror',lambda e:errs.append('pageerror: %s'%e))
    pg.on('console',lambda m: errs.append('console.%s: %s'%(m.type,m.text)) if m.type in('error','warning') else None)
with sync_playwright() as p:
    b=p.chromium.launch()
    mob=dict(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
    for v in ('', 'solid','outline'):
        c=b.new_context(**mob); pg=c.new_page(); hook(pg)
        pg.goto(U+('?word='+v if v else '')); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(2200)
        pg.screenshot(path=f'{SH}/var_word_{v or "hibrid"}.png'); c.close()
    # desktop
    c=b.new_context(viewport={'width':1440,'height':900}); pg=c.new_page(); hook(pg)
    pg.goto(U); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(2200); pg.screenshot(path=f'{SH}/var_desktop_hero.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2400); pg.screenshot(path=f'{SH}/var_desktop_explode.png')
    pg.mouse.wheel(0,450); pg.wait_for_timeout(900); pg.screenshot(path=f'{SH}/var_desktop_scroll.png'); c.close()
    # 360x640
    c=b.new_context(viewport={'width':360,'height':640},device_scale_factor=2,is_mobile=True,has_touch=True); pg=c.new_page(); hook(pg)
    pg.goto(U); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(2200); pg.screenshot(path=f'{SH}/var_360_hero.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2400); pg.screenshot(path=f'{SH}/var_360_explode.png'); c.close()
    # beef roll (json fetch, 3 etichete / 7 straturi)
    c=b.new_context(**mob); pg=c.new_page(); hook(pg)
    pg.goto(U); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(1800)
    pg.click('.hero__tab[data-i="2"]'); pg.wait_for_timeout(1500)
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2400); pg.screenshot(path=f'{SH}/var_beefroll_explode.png'); c.close()
    # fara straturi: doar etichete
    c=b.new_context(**mob); pg=c.new_page(); hook(pg)
    pg.goto(U+'?nolayers=1'); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(1800)
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1500)
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800); pg.screenshot(path=f'{SH}/var_nolayers_explode.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1200)
    st=pg.evaluate("getComputedStyle(document.querySelector('.prod.is-active .prod__hero')).opacity"); print('nolayers close hero opacity',st); c.close()
    # reduced motion
    c=b.new_context(**mob, reduced_motion='reduce'); pg=c.new_page(); hook(pg)
    pg.goto(U); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(300); pg.screenshot(path=f'{SH}/var_reduced_hero.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(300); pg.screenshot(path=f'{SH}/var_reduced_explode.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(100)
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(75); pg.screenshot(path=f'{SH}/var_reduced_change_mid.png'); c.close()
    # interrupt rapid: 5 schimbari la 90 ms, apoi verific stare curata
    c=b.new_context(**mob); pg=c.new_page(); hook(pg)
    pg.goto(U); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(2200)
    for i in (1,2,1,0,2,1):
        pg.click(f'.hero__tab[data-i="{i}"]'); pg.wait_for_timeout(90)
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(250)
    pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1800)
    rep=pg.evaluate('''()=>{const out={};document.querySelectorAll('.prod').forEach(p=>{const v=p.querySelector('.prod__visual');
      out[p.dataset.i]={active:p.classList.contains('is-active'),cls:p.className,vis:v.getAttribute('style'),layersVis:getComputedStyle(p.querySelector('.prod__layers')).visibility,
      heroOp:getComputedStyle(p.querySelector('.prod__hero')).opacity,
      info:[...p.querySelector('.prod__info').children].map(e=>e.getAttribute('style')||'')}});
      out.word=document.querySelector('.hero__word span').getAttribute('style');return out}''')
    print(json.dumps(rep,indent=1)); pg.screenshot(path=f'{SH}/var_interrupt_end.png'); c.close()
    b.close()
print(json.dumps(errs,indent=1) if errs else 'ZERO erori/warnings')
