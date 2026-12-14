import sys, json
from common import *
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(viewport={'width':412,'height':823},device_scale_factor=2.625,has_touch=True,is_mobile=True)
    pg = ctx.new_page(); cdp = ctx.new_cdp_session(pg)
    cdp.send('Emulation.setCPUThrottlingRate',{'rate':4})
    cdp.send('Network.enable'); cdp.send('Network.emulateNetworkConditions',{'offline':False,'latency':150,'downloadThroughput':1.6*1024*1024/8*0.9,'uploadThroughput':750*1024/8,'connectionType':'cellular4g'})
    pg.add_init_script("""window.__ev=[];const t=(n)=>window.__ev.push([n,Math.round(performance.now())]);
      new MutationObserver(()=>{if(!document.documentElement.classList.contains('mx-pre')&&!window.__pre){window.__pre=1;t('mx-pre removed')}}).observe(document,{attributes:true,subtree:true,attributeFilter:['class']});
      document.addEventListener('DOMContentLoaded',()=>t('DCL'));addEventListener('load',()=>t('load'));
      document.addEventListener('snaq:intro-done',()=>t('intro-done'));
      new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__ev.push(['LCP '+(e.element?e.element.tagName+'.'+(e.element.className||''):'?'),Math.round(e.startTime)+' size='+e.size+' url='+(e.url||'').split('/').pop()]))).observe({type:'largest-contentful-paint',buffered:true});
      new PerformanceObserver(l=>l.getEntries().forEach(e=>window.__ev.push([e.name,Math.round(e.startTime)]))).observe({type:'paint',buffered:true});""")
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(5000)
    for e in pg.evaluate('window.__ev'): print(e)
    print('long tasks', pg.evaluate('window.__lt'))
    b.close()
