import sys
from playwright.sync_api import sync_playwright
W,H,DPR=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3]); pre=sys.argv[4]; times=[float(x) for x in sys.argv[5].split(',')]
with sync_playwright() as p:
    b=p.chromium.launch(); ctx=b.new_context(viewport={'width':W,'height':H},device_scale_factor=DPR,has_touch=W<900,is_mobile=W<900)
    pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e))); pg.on('console',lambda m:errs.append('CON '+m.type+' '+m.text) if m.type in('error','warning') else None)
    pg.goto('http://localhost:8765/',wait_until='load'); t0=0
    for t in times:
        pg.wait_for_timeout(int((t-t0)*1000)); t0=t; pg.screenshot(path=f'{pre}_{t:.1f}.png')
    print(errs); b.close()
