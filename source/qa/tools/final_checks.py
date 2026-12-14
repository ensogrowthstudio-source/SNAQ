import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import common
from common import *
VPS['440x956']=(440,956,2,True); VPS['360x640']=(360,640,2,True); VPS['390x844']=(390,844,2,True)
out={}
with sync_playwright() as p:
    for vp in ['360x640','390x844','440x956','1440x900']:
        P=Page(p,vp); P.go(3200); pg=P.pg; r={}
        r['overflowX']=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        r['hdrBg']=pg.evaluate("getComputedStyle(document.getElementById('top')).backgroundColor")
        r['fit']=pg.evaluate("""()=>{const i=document.querySelector('.prod.is-active .prod__info').getBoundingClientRect();
          const infoH=parseFloat(getComputedStyle(document.querySelector('.prod__visual')).getPropertyValue('--info-h'))||0;
          const root=parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--info-h'));
          const v=document.querySelector('.prod.is-active .prod__hero').getBoundingClientRect();
          const cta=document.querySelector('.hero__cta').getBoundingClientRect(), dl=document.querySelector('.hero__deliv').getBoundingClientRect();
          const tabs=[...document.querySelectorAll('.hero__tab')].map(t=>{const b=t.getBoundingClientRect();return [Math.round(b.left),Math.round(b.width),Math.round(b.height)]});
          return {infoHeight:Math.round(i.height),infoVar:root,infoTop:Math.round(i.top),burgerImgBottom:Math.round(v.bottom),ctaBottom:Math.round(cta.bottom),delivBottom:Math.round(dl.bottom),vh:innerHeight,tabs,h1Left:Math.round(document.querySelector('.hero__h1').getBoundingClientRect().left),pad:getComputedStyle(document.querySelector('.hero__intro')).paddingLeft}}""")
        # tinte tactile
        r['small_targets']=pg.evaluate("""()=>[...document.querySelectorAll('a,button')].filter(e=>e.offsetParent&&!e.closest('[inert]')&&!e.closest('[hidden]')).map(e=>{const b=e.getBoundingClientRect();return [e.className||e.tagName,Math.round(b.width),Math.round(b.height)]}).filter(x=>x[2]<44&&!/skip/.test(x[0]))""")
        if vp!='1440x900':
            pg.click('#burger'); pg.wait_for_timeout(500)
            r['nav']=pg.evaluate("""()=>{const a=document.activeElement;const l=[...document.querySelectorAll('.menu-panel__links a')].map(x=>Math.round(x.getBoundingClientRect().height));const f=document.querySelector('.menu-panel__foot').getBoundingClientRect();const lk=document.querySelector('.menu-panel__links').getBoundingClientRect();return {focus:a.className||a.tagName,linkH:l,gapLinksFoot:Math.round(f.top-lk.bottom),panelScroll:document.querySelector('.menu-panel__panel').scrollHeight-document.querySelector('.menu-panel__panel').clientHeight}}""")
            for _ in range(14): pg.keyboard.press('Tab')
            r['nav_trap']=pg.evaluate("!!document.activeElement.closest('#menu-panel')")
            pg.keyboard.press('Escape'); pg.wait_for_timeout(400)
            r['nav_focus_back']=pg.evaluate("document.activeElement.id")
            # promo card -> hero
            pg.evaluate("window.scrollTo(0,1500)"); pg.wait_for_timeout(500)
            pg.click('#burger'); pg.wait_for_timeout(400); pg.click('.promo-card'); pg.wait_for_timeout(1500)
            r['promo_closes_and_goes_hero']=pg.evaluate("[document.getElementById('menu-panel').hidden, Math.round(scrollY)]")
        pg.evaluate("document.getElementById('meniu').scrollIntoView({behavior:'instant'})"); pg.wait_for_timeout(800)
        r['mtab_first_left_vs_title']=pg.evaluate("[Math.round(document.querySelector('.mtab').getBoundingClientRect().left),Math.round(document.querySelector('#meniu-h').getBoundingClientRect().left)]")
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
        # header solid peste text la scroll
        pg.evaluate("window.scrollTo(0,document.querySelector('.steps__note').getBoundingClientRect().top+scrollY-20)"); pg.wait_for_timeout(600)
        r['hdr_alpha']=pg.evaluate("getComputedStyle(document.getElementById('top')).backgroundColor")
        r['errs']=P.errs; out[vp]=r; P.close()
    # nudge o singura data + file://
    P=Page(p,'390x844'); P.pg.goto('file:///home/claude/snaq_v5/build/dist/index.html',wait_until='load'); P.pg.wait_for_timeout(3000)
    out['file_url']={'errs':P.errs,'tab_thumb_loaded':P.pg.evaluate("[...document.querySelectorAll('.tab__thumb img')].map(i=>i.complete&&i.naturalWidth>0)")}
    P.close()
print(json.dumps(out,indent=1,ensure_ascii=False))
json.dump(out,open('/home/claude/snaq_v5/qa/final_checks.json','w'),indent=1,ensure_ascii=False)
