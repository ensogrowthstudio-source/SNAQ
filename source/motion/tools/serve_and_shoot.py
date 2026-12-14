#!/usr/bin/env python3
"""Banc de capturi: porneste un server local pe /home/claude/snaq_v5 si face capturi deterministe (timeline GSAP in pauza).
   python3 motion/tools/serve_and_shoot.py [shots|video|all]"""
import sys, threading, http.server, socketserver, functools, os, json
from playwright.sync_api import sync_playwright
ROOT='/home/claude/snaq_v5'; SH=ROOT+'/motion/shots'; os.makedirs(SH,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
H=functools.partial(Q,directory=ROOT)
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(('127.0.0.1',8765),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
URL='http://127.0.0.1:8765/motion/demo.html'
mode=sys.argv[1] if len(sys.argv)>1 else 'all'
errs=[]
def hook(page):
    page.on('pageerror',lambda e:errs.append('pageerror: %s'%e))
    page.on('console',lambda m: errs.append('console.%s: %s'%(m.type,m.text)) if m.type in('error','warning') else None)
    page.on('requestfailed',lambda r:errs.append('requestfailed: '+r.url))
with sync_playwright() as p:
    b=p.chromium.launch()
    if mode in('shots','all'):
        ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        pg=ctx.new_page(); hook(pg)
        pg.goto(URL+'?manual=1'); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(300)
        pg.evaluate('__mark()')
        for ms in (1,150,300,450,600,800,1300):
            pg.evaluate('__seek(%d)'%ms); pg.wait_for_timeout(60); pg.screenshot(path=f'{SH}/intro_{ms:04d}.png')
        # change: tab 1
        pg.evaluate('__mark()'); pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(30)
        for ms in (1,120,250,380,520,700):
            pg.evaluate('__seek(%d)'%ms); pg.wait_for_timeout(60); pg.screenshot(path=f'{SH}/change_{ms:04d}.png')
        # explode
        pg.evaluate('__mark()'); pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(400)
        pg.evaluate('__mark()')
        for ms in (1,150,300,500,800,1400):
            pg.evaluate('__seek(%d)'%ms); pg.wait_for_timeout(60); pg.screenshot(path=f'{SH}/explode_{ms:04d}.png')
        pg.evaluate('__mark()'); pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(30)
        for ms in (1,250,500,700,900,1200):
            pg.evaluate('__seek(%d)'%ms); pg.wait_for_timeout(60); pg.screenshot(path=f'{SH}/close_{ms:04d}.png')
        ctx.close()
    if mode in('video','all'):
        ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True,
                          record_video_dir=SH+'/_vid',record_video_size={'width':390,'height':844})
        pg=ctx.new_page(); hook(pg)
        pg.goto(URL); pg.wait_for_function('window.__booted'); pg.wait_for_timeout(2200)
        pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1400)
        pg.click('.hero__tab[data-i="2"]'); pg.wait_for_timeout(500)
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(250)   # swipe rapid, intrerupe
        pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(1300)
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2600)
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800)
        pg.mouse.wheel(0,500); pg.wait_for_timeout(900); pg.mouse.wheel(0,-500); pg.wait_for_timeout(700)
        vp=pg.video.path(); ctx.close()
        os.replace(vp,SH+'/demo.webm')
        import shutil; shutil.rmtree(SH+'/_vid',ignore_errors=True)
    b.close()
print(json.dumps(errs,indent=1) if errs else 'ZERO erori/warnings')
