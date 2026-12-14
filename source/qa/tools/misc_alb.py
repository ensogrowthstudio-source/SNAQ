"""file:// (ambele pagini) + reduced-motion (alb): imagini rupte, erori, etichete, link-ul de prezentare, video absent pe alb."""
from playwright.sync_api import sync_playwright
OUT='/home/claude/snaq_v5/qa/shots-alb/'
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,path in (('alb','alb/index.html'),('inchis','index.html')):
        ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True); pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append('PAGEERROR '+str(e))); pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type in('error','warning') else None); pg.on('requestfailed',lambda r:errs.append('REQFAILED '+r.url))
        pg.goto('file:///home/claude/snaq_v5/build/dist/'+path); pg.wait_for_timeout(3200)
        broken=pg.evaluate("[...document.images].filter(i=>i.currentSrc&&!i.currentSrc.startsWith('data:')&&i.complete&&i.naturalWidth===0).length")
        hero=pg.evaluate("(()=>{const i=document.querySelector('.prod.is-active .prod__hero');return [i.currentSrc.split('/').slice(-3).join('/'),i.naturalWidth]})()")
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2400)
        vis=pg.evaluate("[...document.querySelectorAll('.prod.is-active .prod__labels li')].filter(l=>getComputedStyle(l).opacity==1).length")
        pg.screenshot(path=f'{OUT}{name}_file_390_cearare.png')
        print(name,'file://',dict(errs=errs,broken_imgs=broken,hero=hero,labels_visible=vis,link=pg.evaluate("document.querySelector('[data-variant-link]').href"),videos=pg.evaluate("document.querySelectorAll('video').length"),pause_btns=pg.evaluate("document.querySelectorAll('.prod__pause').length")))
        ctx.close()
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True,reduced_motion='reduce'); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda m:errs.append(m.text) if m.type in('error','warning') else None)
    pg.goto('http://localhost:8765/alb/index.html'); pg.wait_for_timeout(1500)
    pg.screenshot(path=OUT+'alb_390x844_08_reduced_hero.png')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(900); pg.screenshot(path=OUT+'alb_390x844_08_reduced_cearare.png')
    vis=pg.evaluate("[...document.querySelectorAll('.prod.is-active .prod__labels li')].filter(l=>getComputedStyle(l).opacity==1).length")
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(500)
    hop=pg.evaluate("getComputedStyle(document.querySelector('.prod.is-active .prod__hero')).opacity")
    pg.click('.pg[data-step="1"] >> visible=true'); pg.wait_for_timeout(500); pg.screenshot(path=OUT+'alb_390x844_08_reduced_next.png')
    print('reduced',dict(labels_visible=vis,hero_opacity_after_close=hop,active_after_next=pg.evaluate("document.getElementById('hero').dataset.active"),errs=errs))
    ctx.close(); b.close()
