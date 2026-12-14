"""Verificare etichete Ce are? in cutia vizualului: masoara fiecare eticheta vs tab-uri/info/viewport, pe 3 produse x ambele teme x viewport-uri."""
import sys, json
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765'; PAGES={'inchis':'/','alb':'/alb/index.html'}
VPS={'360x640':(360,640,3,True),'375x667':(375,667,2,True),'390x844':(390,844,3,True),'440x956':(440,956,3,True),'1440x900':(1440,900,1,False)}
JS="""()=>{const a=document.querySelector('.prod.is-active');const tabs=[...document.querySelectorAll('.hero__tab')].map(t=>t.getBoundingClientRect());
const tb=Math.max(...tabs.map(r=>r.bottom));const info=a.querySelector('.prod__info').getBoundingClientRect();
const ul=a.querySelector('.prod__labels');const L=[...a.querySelectorAll('.prod__labels li')].map(li=>{const r=li.getBoundingClientRect();return {t:li.textContent.trim(),top:r.top,bottom:r.bottom,left:r.left,right:r.right,fs:getComputedStyle(li).fontSize,op:+getComputedStyle(li).opacity}});
let ov=0;for(let i=1;i<L.length;i++) if(L[i].top<L[i-1].bottom-0.5) ov++;
const vw=document.documentElement.clientWidth;
return {tight:ul.classList.contains('mx-tight'),tabsBottom:tb,infoTop:info.top,first:L[0].top,last:L[L.length-1].bottom,
 aboveTabs:L.filter(l=>l.top<tb-0.5).length,belowInfo:L.filter(l=>l.bottom>info.top+0.5).length,overlapEach:ov,
 outRight:L.filter(l=>l.right>vw+0.5).length,vis:L.filter(l=>l.op>0.9).length,n:L.length,fs:L[0].fs}}"""
out={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,path in PAGES.items():
        for vp,(w,h,d,m) in VPS.items():
            ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=m,is_mobile=m)
            pg=ctx.new_page(); pg.goto(BASE+path,wait_until='load'); pg.wait_for_timeout(3200)
            for k in (0,1,2):
                pg.click(f'.hero__tab[data-i="{k}"]'); pg.wait_for_timeout(1500)
                pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2600)
                r=pg.evaluate(JS); out[f'{name}_{vp}_p{k}']=r
                if len(sys.argv)>1: pg.screenshot(path=f'/home/claude/snaq_v5/qa/shots-qa/lab_{name}_{vp}_p{k}.png')
                pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1300)
            ctx.close()
    b.close()
bad=0
for k,r in out.items():
    flag = r['aboveTabs'] or r['belowInfo'] or r['overlapEach'] or r['outRight'] or r['vis']!=r['n']
    bad+=bool(flag)
    print(('BAD ' if flag else 'ok  ')+k, {x:r[x] for x in ('tight','fs','aboveTabs','belowInfo','overlapEach','outRight','vis','n')}, round(r['first']-r['tabsBottom']), round(r['infoTop']-r['last']))
print('bad',bad)
