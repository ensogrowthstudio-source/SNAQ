import sys
from playwright.sync_api import sync_playwright
vp=sys.argv[1] if len(sys.argv)>1 else '390x844'
out=sys.argv[2] if len(sys.argv)>2 else '/tmp/q'
VPS={'360x640':(360,640,2,True),'390x844':(390,844,2,True),'440x956':(440,956,2,True),'1440x900':(1440,900,1,False)}
w,h,d,m=VPS[vp]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=m,is_mobile=m)
    pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda x:errs.append(x.text) if x.type in('error','warning') else None)
    pg.goto('http://localhost:8765/v2/index.html',wait_until='load'); pg.wait_for_timeout(3200)
    pg.screenshot(path=out+'_hero.png')
    print(errs, pg.evaluate("[document.querySelector('.prod.is-active .prod__info').getBoundingClientRect().height, document.documentElement.scrollWidth, innerWidth]"))
    b.close()
