import json, sys
from playwright.sync_api import sync_playwright
VPS={'360x640':(360,640,2,True),'390x844':(390,844,2,True),'440x956':(440,956,2,True),'1440x900':(1440,900,1,False)}
URL=sys.argv[1] if len(sys.argv)>1 else 'http://localhost:8765/v2/index.html'
JS_CONTRAST="""()=>{
function lum(c){c=c.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
function parse(s){const m=s.match(/rgba?\\(([^)]+)\\)/);if(!m)return null;const p=m[1].split(',').map(x=>parseFloat(x));return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1}}
function bgOf(el){let layers=[];while(el){const c=parse(getComputedStyle(el).backgroundColor);if(c&&c.a>0){layers.push(c);if(c.a>=1)break}el=el.parentElement}
 let base={r:251,g:248,b:242};for(let i=layers.length-1;i>=0;i--){const l=layers[i];base={r:l.r*l.a+base.r*(1-l.a),g:l.g*l.a+base.g*(1-l.a),b:l.b*l.a+base.b*(1-l.a)}}return base}
const out=[];const seen=new Set();
const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
while(n=w.nextNode()){const t=n.textContent.trim();if(!t)continue;const el=n.parentElement;if(!el||el.closest('script,style,.sr,[aria-hidden="true"],.hero__word'))continue;
 const cs=getComputedStyle(el);if(cs.visibility==='hidden'||cs.display==='none')continue;const r=el.getBoundingClientRect();if(!r.width)continue;
 const fg=parse(cs.color);if(!fg)continue;const bg=bgOf(el);
 const mix={r:fg.r*fg.a+bg.r*(1-fg.a),g:fg.g*fg.a+bg.g*(1-fg.a),b:fg.b*fg.a+bg.b*(1-fg.a)};
 const L1=lum([mix.r,mix.g,mix.b]),L2=lum([bg.r,bg.g,bg.b]);const ratio=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
 const fs=parseFloat(cs.fontSize),bold=parseInt(cs.fontWeight)>=700;const large=fs>=24||(fs>=18.66&&bold);
 const key=el.className+cs.color+JSON.stringify(bg);if(seen.has(key))continue;seen.add(key);
 out.push({t:t.slice(0,30),ratio:+ratio.toFixed(2),need:large?3:4.5,cls:String(el.className).slice(0,30)})}
return out.filter(o=>o.ratio<o.need)}"""
JS_TAP="""()=>{const bad=[];document.querySelectorAll('a[href],button,[role=radio],[role=tab]').forEach(e=>{
 const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden'||e.closest('[hidden],[inert]'))return;
 const r=e.getBoundingClientRect();if(!r.width||!r.height)return;if(e.closest('.skip'))return;
 if(r.width<43.5||r.height<43.5)bad.push((e.className||e.tagName)+' '+Math.round(r.width)+'x'+Math.round(r.height)+' '+(e.textContent||'').trim().slice(0,20))});return bad}"""
res={}
with sync_playwright() as p:
    b=p.chromium.launch()
    for vp,(w,h,d,m) in VPS.items():
        r={}
        ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=m,is_mobile=m); pg=ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('console',lambda x:errs.append(x.text) if x.type in('error','warning') else None)
        pg.add_init_script("window.__cls=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)window.__cls+=e.value})).observe({type:'layout-shift',buffered:true})")
        pg.goto(URL,wait_until='load'); pg.wait_for_timeout(3200)
        r['overflow']=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        r['cls_load']=pg.evaluate("window.__cls")
        r['tap_hero']=pg.evaluate(JS_TAP)
        r['contrast_hero']=pg.evaluate(JS_CONTRAST)
        # schimbari: sageata, chip, tastatura -> CLS
        c0=pg.evaluate("window.__cls")
        pg.click('.prod.is-active .pg[data-step="1"]'); pg.wait_for_timeout(1800); a1=pg.evaluate("document.getElementById('hero').dataset.active")
        pg.click('.hero__tab[data-i="2"]'); pg.wait_for_timeout(1800); a2=pg.evaluate("document.getElementById('hero').dataset.active")
        pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(1800); a3=pg.evaluate("document.getElementById('hero').dataset.active")
        pg.click('.prod.is-active .pg[data-step="-1"]'); pg.wait_for_timeout(1800); a4=pg.evaluate("document.getElementById('hero').dataset.active")
        r['nav_seq']=[a1,a2,a3,a4]  # asteptat 1,2,1,0
        if m:
            cdp=ctx.new_cdp_session(pg); x0=w//2+85; y=int(h*.45)
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y}]})
            for i in range(1,9): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0-170*i/8,'y':y}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); pg.wait_for_timeout(1800)
            r['swipe']=pg.evaluate("document.getElementById('hero').dataset.active")  # 0->1
        r['cls_changes']=round(pg.evaluate("window.__cls")-c0,4)
        # sheet: stare
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
        pg.click('.hero__cta'); pg.wait_for_timeout(600)
        r['tap_sheet']=pg.evaluate(JS_TAP); r['contrast_sheet']=pg.evaluate(JS_CONTRAST)
        pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(200)
        pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(100)
        pg.click('#order [data-omode-go]'); pg.wait_for_timeout(200)
        r['sheet_after']={'checked':pg.evaluate("[...document.querySelectorAll('#order .omode')].map(x=>x.getAttribute('aria-checked'))"),'msg':pg.evaluate("document.querySelector('#order .omode__msg').textContent"),'url':pg.url}
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500); pg.click('.hero__cta'); pg.wait_for_timeout(600)
        r['sheet_reopen']={'checked':pg.evaluate("[...document.querySelectorAll('#order .omode')].map(x=>x.getAttribute('aria-checked'))"),'msg':pg.evaluate("document.querySelector('#order .omode__msg').textContent")}
        pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        # sectiuni + footer + nav panel
        pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(1000)
        r['tap_page']=pg.evaluate(JS_TAP); r['contrast_page']=pg.evaluate(JS_CONTRAST)
        for sid in ('cum','meniu','local','comanda'):
            pg.evaluate(f"document.getElementById('{sid}').scrollIntoView({{behavior:'instant'}})"); pg.wait_for_timeout(900)
            r['contrast_page']+=pg.evaluate(JS_CONTRAST); r['tap_page']+=pg.evaluate(JS_TAP)
        if m:
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400); pg.click('#burger'); pg.wait_for_timeout(600)
            r['tap_nav']=pg.evaluate(JS_TAP); r['contrast_nav']=pg.evaluate(JS_CONTRAST)
        r['overflow_end']=pg.evaluate("document.documentElement.scrollWidth-innerWidth")
        r['errors']=errs; ctx.close()
        # reduced motion
        ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=d,has_touch=m,is_mobile=m,reduced_motion='reduce'); pg=ctx.new_page(); e2=[]
        pg.on('pageerror',lambda e:e2.append(str(e))); pg.on('console',lambda x:e2.append(x.text) if x.type in('error','warning') else None)
        pg.goto(URL,wait_until='load'); pg.wait_for_timeout(1500)
        pg.click('.prod.is-active .pg[data-step="1"]'); pg.wait_for_timeout(600)
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(600)
        vis=pg.evaluate("[...document.querySelectorAll('.prod.is-active .prod__labels li')].filter(l=>{const s=getComputedStyle(l);return s.visibility!=='hidden'&&parseFloat(s.opacity)>.9}).length")
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(600)
        r['rm']={'active':pg.evaluate("document.getElementById('hero').dataset.active"),'labels_visible':vis,'hero_opacity':pg.evaluate("getComputedStyle(document.querySelector('.prod.is-active .prod__hero')).opacity"),'errors':e2}
        ctx.close(); res[vp]=r
    b.close()
json.dump(res,open('/home/claude/snaq_v5/qa/shots-v2/_checks.json','w'),indent=1,ensure_ascii=False)
for vp,r in res.items():
    print(vp,{k:v for k,v in r.items() if k in('overflow','overflow_end','cls_load','cls_changes','nav_seq','swipe','errors','rm')})
    for k in r:
        if k.startswith(('tap_','contrast_')) and r[k]: print('  ',k,r[k][:6])
    print('   sheet',r['sheet_after'],r['sheet_reopen'])
