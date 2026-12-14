"""file:// : pagina se deschide, 0 erori, 0 imagini rupte, linkul spre cealalta varianta merge in ambele sensuri"""
import json
from playwright.sync_api import sync_playwright
D='file:///home/claude/snaq_v5/build/dist/'
out={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp,(w,h,d,m) in {'390x844':(390,844,3,True),'1440x900':(1440,900,1,False)}.items():
        ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=m,is_mobile=m); pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda x:errs.append(x.type+': '+x.text) if x.type in('error','warning') else None); pg.on('requestfailed',lambda r:errs.append('REQFAILED '+r.url))
        r={}
        pg.goto(D+'index.html',wait_until='load'); pg.wait_for_timeout(3200)
        pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(800)
        r['inchis_imgs_bad']=pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&(i.currentSrc||i.src)).map(i=>i.currentSrc)")
        pg.click('.foot__alt'); pg.wait_for_timeout(2500); r['to_alb']=pg.url; r['alb_has_hero']=pg.evaluate("!!document.querySelector('.hero__tab')")
        r['alb_theme']=pg.evaluate("getComputedStyle(document.body).backgroundColor")
        pg.wait_for_timeout(1000); pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(800)
        r['alb_imgs_bad']=pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&(i.currentSrc||i.src)).map(i=>i.currentSrc)")
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
        pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1500); pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2600)
        r['alb_labels_visible']=pg.evaluate("[...document.querySelectorAll('.prod.is-active .prod__labels li')].filter(l=>+getComputedStyle(l).opacity>.9).length")
        pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(800)
        pg.click('.foot__alt'); pg.wait_for_timeout(2500); r['back_to_inchis']=pg.url; r['inchis_bg']=pg.evaluate("getComputedStyle(document.body).backgroundColor")
        r['errors']=errs; out[vp]=r; ctx.close()
    b.close()
print(json.dumps(out,indent=1)); json.dump(out,open('/home/claude/snaq_v5/qa/qa_file.json','w'),indent=1)
