import sys, asyncio, os
from playwright.sync_api import sync_playwright
W,H,DPR=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); out=sys.argv[4]
with sync_playwright() as p:
    b=p.chromium.launch()
    ctx=b.new_context(viewport={'width':W,'height':H},device_scale_factor=DPR,has_touch=W<900,is_mobile=W<900)
    pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e))); pg.on('console',lambda m:errs.append('CON '+m.type+' '+m.text) if m.type in('error','warning') else None)
    pg.on('requestfailed',lambda r:errs.append('REQFAIL '+r.url))
    pg.goto('http://localhost:8765/',wait_until='load'); pg.wait_for_timeout(2500)
    pg.screenshot(path=out)
    print(errs)
    b.close()
