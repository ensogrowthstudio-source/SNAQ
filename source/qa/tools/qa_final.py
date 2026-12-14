"""QA final SNAQ v5: flux real pe ambele pagini x 5 viewport-uri. usage: qa_final.py [page] [vp]  -> qa/qa_final.json + shots-qa/"""
import sys, json, os
from playwright.sync_api import sync_playwright
BASE='http://localhost:8765'; PAGES={'inchis':'/','alb':'/alb/index.html'}
VPS={'360x640':(360,640,3,True),'375x667':(375,667,2,True),'390x844':(390,844,3,True),'440x956':(440,956,3,True),'1440x900':(1440,900,1,False)}
OUT='/home/claude/snaq_v5/qa/shots-qa/'
pages=[a for a in sys.argv[1:] if a in PAGES] or list(PAGES); vps=[a for a in sys.argv[1:] if a in VPS] or list(VPS)
RM = os.environ.get('RM')=='1'
CLS_INIT="""window.__cls=0;window.__clsList=[];try{new PerformanceObserver(l=>{for(const e of l.getEntries()){if(!e.hadRecentInput){window.__cls+=e.value;window.__clsList.push([Math.round(e.startTime),+e.value.toFixed(4)])}}}).observe({type:'layout-shift',buffered:true})}catch(e){}"""
def swipe(ctx,pg,dx,steps=6):
    cdp=ctx.new_cdp_session(pg); vw=pg.viewport_size['width']; vh=pg.viewport_size['height']; y=int(vh*.42); x0=vw//2-dx//2
    cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y}]})
    for i in range(1,steps+1): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+dx*i/steps,'y':y}]})
    cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]}); cdp.detach()

STATE_JS="""()=>{const h=document.getElementById('hero');const act=[...document.querySelectorAll('.prod.is-active')].map(e=>e.dataset.i);
const sel=[...document.querySelectorAll('.hero__tab')].map(t=>t.getAttribute('aria-selected')==='true'?t.dataset.i:null).filter(x=>x!==null);
const ex=[...document.querySelectorAll('.prod.is-exploded')].map(e=>e.dataset.i);
const a=document.querySelector('.prod.is-active');const hero=a&&a.querySelector('.prod__hero');
const labs=a?[...a.querySelectorAll('.prod__labels li')].map(l=>+getComputedStyle(l).opacity):[];
const inert=[...document.querySelectorAll('.prod')].map(e=>e.hasAttribute('inert')?1:0).join('');
return {data:h.dataset.active,act,sel,ex,heroOp:hero?+getComputedStyle(hero).opacity:null,heroTf:hero?getComputedStyle(hero).transform:null,vis:a?getComputedStyle(a.querySelector('.prod__visual')).transform:null,
 labsVisible:labs.filter(o=>o>.9).length,labs:labs.length,inert,pressed:a?a.querySelector('.prod__explode').getAttribute('aria-pressed'):null,
 pager:a?a.querySelector('.pg__n').textContent.trim():null,name:a?a.querySelector('.prod__name').textContent.trim():null}}"""

TARGETS_JS="""()=>{const out=[];const vw=innerWidth,vh=innerHeight;
for(const e of document.querySelectorAll('a[href],button,[role=tab],input,select,[tabindex]')){
 if(e.closest('[inert]')||e.closest('[hidden]'))continue; const cs=getComputedStyle(e); if(cs.visibility==='hidden'||cs.display==='none'||+cs.opacity===0||cs.pointerEvents==='none')continue;
 if(e.classList.contains('skip'))continue;
 const r=e.getBoundingClientRect(); if(r.width===0||r.height===0)continue; if(r.bottom<0||r.top>vh||r.right<0||r.left>vw)continue;
 // zona de atingere efectiva: cutia elementului, extinsa de ::before/::after absolute
 let w=r.width,h=r.height;
 for(const ps of ['::before','::after']){const c=getComputedStyle(e,ps); if(c.content!=='none'&&c.position==='absolute'){const iw=parseFloat(c.width),ih=parseFloat(c.height); if(iw>w)w=iw; if(ih>h)h=ih; const ins=['top','bottom','left','right'].map(k=>c[k]); const t=parseFloat(c.top),b=parseFloat(c.bottom),l=parseFloat(c.left),rr=parseFloat(c.right); if(!isNaN(t)&&!isNaN(b)&&c.height==='auto'){h=Math.max(h,r.height-t-b)} if(!isNaN(l)&&!isNaN(rr)&&c.width==='auto'){w=Math.max(w,r.width-l-rr)}}}
 if(w<44||h<44)out.push({t:(e.getAttribute('aria-label')||e.textContent||e.className).trim().slice(0,30),cls:e.className.toString().slice(0,30),w:Math.round(w),h:Math.round(h),rw:Math.round(r.width),rh:Math.round(r.height),inline:cs.display==='inline'});}
return out}"""

OVER_JS="""()=>{const de=document.documentElement;const res={sw:de.scrollWidth,cw:de.clientWidth,bsw:document.body.scrollWidth};
const wide=[];for(const e of document.querySelectorAll('body *')){if(e.closest('svg')&&e.tagName!=='svg')continue;const r=e.getBoundingClientRect();if(r.width===0)continue;const cs=getComputedStyle(e);if(cs.position==='fixed')continue;
 if(r.right>de.clientWidth+1||r.left<-1){ // ignora cele taiate intentionat de un parinte cu overflow
  let p=e.parentElement,clipped=false;while(p&&p!==document.body){const o=getComputedStyle(p);if(o.overflowX!=='visible'){clipped=true;break}p=p.parentElement}
  if(!clipped)wide.push((e.className||e.tagName).toString().slice(0,40)+' '+Math.round(r.left)+'..'+Math.round(r.right))}}
res.wide=wide.slice(0,8);return res}"""

CLIP_JS="""()=>{const bad=[];for(const e of document.querySelectorAll('main *,header *,footer *,.dock *,.menu-panel *,.order-sheet *')){
 if(e.closest('[hidden]')||e.closest('svg'))continue;const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')continue;
 if(!e.childNodes.length||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))continue;
 const r=e.getBoundingClientRect();if(!r.width)continue;
 const ovx=cs.overflowX!=='visible',ovy=cs.overflowY!=='visible';
 if((ovx&&e.scrollWidth>e.clientWidth+1)||(ovy&&e.scrollHeight>e.clientHeight+1)) bad.push('overflow '+e.className+' '+e.textContent.trim().slice(0,24)+` sw${e.scrollWidth}/${e.clientWidth} sh${e.scrollHeight}/${e.clientHeight}`);
 // diacritice: line-height < 1.05 * font-size pe text cu diacritice, in container cu overflow ascuns
 const lh=parseFloat(cs.lineHeight),fs=parseFloat(cs.fontSize);
 if(!isNaN(lh)&&lh<fs*1.0&&/[ĂÂÎȘȚăâîșț]/.test(e.textContent)){let p=e,hid=false;while(p&&p!==document.body){const o=getComputedStyle(p);if(o.overflowY!=='visible'){hid=true;break}p=p.parentElement}if(hid)bad.push('lh<1 in overflow '+e.className+' '+e.textContent.trim().slice(0,20))}
}return bad.slice(0,10)}"""

IMG_JS="""()=>{const bad=[];for(const i of document.querySelectorAll('img')){if(i.closest('[hidden]'))continue;if(i.complete&&i.naturalWidth===0&&(i.currentSrc||i.src))bad.push(i.currentSrc||i.src);}
const lazy=[...document.querySelectorAll('img')].filter(i=>!i.complete).length;return {bad,pending:lazy,total:document.images.length}}"""

def tgt(pg,label,R):
    r=pg.evaluate(TARGETS_JS)
    r=[x for x in r if not x['inline']]   # link-uri inline in text nu se numara (WCAG 2.5.8 exceptie)
    if r: R['targets'].append({label:r})

def run(b,name,vp):
    w,h,dpr,mob=VPS[vp]
    ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=mob,is_mobile=mob,reduced_motion='reduce' if RM else 'no-preference')
    pg=ctx.new_page(); errs=[]
    pg.add_init_script(CLS_INIT)
    pg.on('pageerror',lambda e:errs.append('PAGEERROR '+str(e)))
    pg.on('console',lambda m:errs.append(f'CONSOLE {m.type}: {m.text}') if m.type in('error','warning') else None)
    pg.on('requestfailed',lambda r:errs.append('REQFAILED '+r.url))
    pg.on('response',lambda r:errs.append(f'HTTP {r.status} {r.url}') if r.status>=400 else None)
    R={'page':name,'vp':vp,'rm':RM,'notes':[],'targets':[],'cls':{},'overlap':[],'state':{}}
    tag=('rm_' if RM else '')+f'{name}_{vp}_'
    S=lambda n,full=False:pg.screenshot(path=f'{OUT}{tag}{n}.png',full_page=full)
    pg.goto(BASE+PAGES[name],wait_until='load'); pg.wait_for_timeout(3500)
    R['cls']['load']=pg.evaluate('window.__cls')
    S('01_hero')
    R['overflow']={'hero':pg.evaluate(OVER_JS)}
    tgt(pg,'hero',R)
    R['clip_hero']=pg.evaluate(CLIP_JS)
    # hero vs bara de sus: text peste burger
    R['overlap'].append(('hero',pg.evaluate("""()=>{const hb=document.getElementById('burger').getBoundingClientRect();const o=[];
      for(const s of ['.hero__eyebrow','.hero__h1','.top__logo','.top__nav']){const e=document.querySelector(s);if(!e)continue;const r=e.getBoundingClientRect();if(!r.width)continue;
       const t=document.querySelector('.top').getBoundingClientRect(); if(s.startsWith('.hero')&&r.top<t.bottom-1)o.push(s+' sub bara '+Math.round(r.top)+'<'+Math.round(t.bottom));
       if(hb.width&&r.right>hb.left&&r.left<hb.right&&r.bottom>hb.top&&r.top<hb.bottom&&s!=='.top__logo')o.push(s+' peste burger')}
      // elemente info vs cta/dock
      const cta=document.querySelector('.hero__cta').getBoundingClientRect(),inf=document.querySelector('.prod.is-active .prod__info').getBoundingClientRect();
      if(inf.bottom>cta.top+1)o.push('info peste CTA '+Math.round(inf.bottom)+'>'+Math.round(cta.top));
      return o}""")))
    # fara scroll orizontal? in plus: hero incape in viewport (CTA + deliv)
    R['hero_fits']=pg.evaluate("()=>{const d=document.querySelector('.hero__deliv').getBoundingClientRect();return {delivBottom:Math.round(d.bottom),vh:innerHeight}}")

    # ---- schimbari de produs + CLS ----
    def cls_step(label,fn,wait=1800):
        a=pg.evaluate('window.__cls'); fn(); pg.wait_for_timeout(wait); b2=pg.evaluate('window.__cls'); R['cls'][label]=round(b2-a,5); st=pg.evaluate(STATE_JS); R['state'][label]=st; return st
    # chip
    cls_step('chip_1',lambda:pg.click('.hero__tab[data-i="1"]')); S('02_chip_p1')
    cls_step('chip_2',lambda:pg.click('.hero__tab[data-i="2"]')); S('02_chip_p2')
    cls_step('chip_0',lambda:pg.click('.hero__tab[data-i="0"]'))
    # sageti
    cls_step('arrow_next',lambda:pg.click('.prod.is-active [data-step="1"]'))
    cls_step('arrow_next2',lambda:pg.click('.prod.is-active [data-step="1"]'))
    cls_step('arrow_next_wrap',lambda:pg.click('.prod.is-active [data-step="1"]'))
    cls_step('arrow_prev',lambda:pg.click('.prod.is-active [data-step="-1"]'))
    cls_step('key_right',lambda:pg.keyboard.press('ArrowRight'))
    pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1500)
    if mob:
        cls_step('swipe_left',lambda:swipe(ctx,pg,-170)); S('02_swipe_p1')
        cls_step('swipe_left2',lambda:swipe(ctx,pg,-170))
        cls_step('swipe_right',lambda:swipe(ctx,pg,170))
    R['cls']['switch_max']=max(v for k,v in R['cls'].items() if k not in('load','switch_max'))
    pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1600)

    # ---- Ce are? pe fiecare produs ----
    LAB=open('/home/claude/snaq_v5/qa/tools/qa_labels.py').read().split('JS="""')[1].split('"""')[0]
    R['labels']={}
    for k in (0,1,2):
        pg.click(f'.hero__tab[data-i="{k}"]'); pg.wait_for_timeout(1500)
        a=pg.evaluate('window.__cls')
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2600)
        R['cls'][f'explode_open_p{k}']=round(pg.evaluate('window.__cls')-a,5)
        R['labels'][f'p{k}']=pg.evaluate(LAB)
        R['state'][f'explode_p{k}']=pg.evaluate(STATE_JS)
        if k==0 or True: tgt(pg,f'explode_p{k}',R)
        S(f'03_cearare_p{k}')
        # tab-uri raman clicabile cat timp e deschis? Esc nu inchide (doar sheet) - inchidem cu butonul
        a=pg.evaluate('window.__cls')
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1500)
        R['cls'][f'explode_close_p{k}']=round(pg.evaluate('window.__cls')-a,5)
        st=pg.evaluate(STATE_JS); R['state'][f'closed_p{k}']=st
    # ---- swipe/click rapid x6 + explode ----
    pg.evaluate("window.scrollTo(0,0)"); pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1500)
    for i in range(6):
        if mob: swipe(ctx,pg,-170 if i%3!=2 else 170,steps=4); pg.wait_for_timeout(120)
        else: pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(120)
    R['rapid_scrollY']=pg.evaluate('scrollY')
    pg.wait_for_timeout(1800); R['state']['rapid6_settled']=pg.evaluate(STATE_JS); S('04_rapid')
    pg.click('.prod.is-active .prod__explode',timeout=4000); pg.wait_for_timeout(500); pg.click('.prod.is-active .prod__explode',timeout=4000)  # explode + close in <1s
    pg.wait_for_timeout(2500); st=pg.evaluate(STATE_JS); R['state']['rapid6_explode_close']=st
    R['rapid_scrollY_after']=pg.evaluate('scrollY')
    pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2600); R['state']['rapid_then_open']=pg.evaluate(STATE_JS); R['labels']['rapid_open']=pg.evaluate(LAB); S('04_rapid_open')
    # schimbare produs cu explode deschis (chip)
    other=(int(st['data'])+1)%3
    pg.click(f'.hero__tab[data-i="{other}"]'); pg.wait_for_timeout(2200); R['state']['change_while_open']=pg.evaluate(STATE_JS); S('04_change_while_open')
    if R['state']['change_while_open']['pressed']=='true':
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1500)
    # 3 taps rapide pe Ce are? (paritate: ramane deschis)
    for i in range(3): pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(90)
    pg.wait_for_timeout(2800); R['state']['tap3']=pg.evaluate(STATE_JS)
    if R['state']['tap3']['pressed']=='true': pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(1800)
    R['state']['after_tap3_closed']=pg.evaluate(STATE_JS)
    pg.click('.hero__tab[data-i="0"]'); pg.wait_for_timeout(1600)

    # ---- Comanda acum -> sheet -> Esc / X / scrim ----
    sh={}
    pg.click('.hero__cta'); pg.wait_for_timeout(700); S('05_sheet')
    sh['open']=pg.evaluate("()=>{const o=document.getElementById('order');return {hidden:o.hidden,focus:document.activeElement.className||document.activeElement.tagName,bodyLock:getComputedStyle(document.body).overflow}}")
    tgt(pg,'sheet',R)
    sh['overflow']=pg.evaluate(OVER_JS)['sw']-pg.evaluate(OVER_JS)['cw']
    pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
    sh['esc']=pg.evaluate("()=>({hidden:document.getElementById('order').hidden,focus:document.activeElement.className||document.activeElement.tagName})")
    pg.click('.hero__cta'); pg.wait_for_timeout(600); pg.click('#order .x'); pg.wait_for_timeout(600)
    sh['x']=pg.evaluate("()=>document.getElementById('order').hidden")
    pg.click('.hero__cta'); pg.wait_for_timeout(600)
    pr=pg.evaluate("()=>{const p=document.querySelector('.order-sheet__panel').getBoundingClientRect();return {top:p.top,vh:innerHeight}}")
    pg.mouse.click(w//2,max(5,int(pr['top']/2))); pg.wait_for_timeout(600)
    sh['scrim']=pg.evaluate("()=>document.getElementById('order').hidden")
    # linkuri platforme in sheet: Wolt/Bolt href gol
    sh['plat']=pg.evaluate("()=>[...document.querySelectorAll('#order .plat')].map(a=>[a.dataset.platform,a.getAttribute('href')])")
    npages=len(ctx.pages); pg.click('.hero__cta'); pg.wait_for_timeout(500)
    for plat in ('wolt','bolt'):
        pg.click(f'#order .plat[data-platform="{plat}"]'); pg.wait_for_timeout(500)
    sh['pages_after_wolt_bolt_click']=len(ctx.pages)-npages; sh['url_after']=pg.url
    for q in ctx.pages[1:]: q.close()
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    R['sheet']=sh

    # ---- navigare ----
    nav={}
    links=[('#hero','promo-card'),('#cum',0),('#meniu',1),('#local',2),('#comanda',3)]
    if mob:
        for href,_ in links:
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400)
            pg.click('#burger'); pg.wait_for_timeout(800)
            if href=='#hero' : pg.evaluate("window.scrollTo(0,0)")
            if href=='#hero':
                # mai intai coboara, ca sa vezi ca revine
                pass
            if href=='#hero':
                pg.click('#menu-panel .x'); pg.wait_for_timeout(600); pg.evaluate("window.scrollTo(0,1800)"); pg.wait_for_timeout(500); pg.click('#burger'); pg.wait_for_timeout(800)
            if href=='#cum' : S('06_nav_open')
            if href=='#cum': tgt(pg,'navpanel',R); nav['panel_overflow']=pg.evaluate(OVER_JS)['sw']-pg.evaluate(OVER_JS)['cw']; nav['panel_clip']=pg.evaluate(CLIP_JS)
            sel=f'#menu-panel a[href="{href}"]'
            pg.click(sel); pg.wait_for_timeout(1500)
            nav[href]=pg.evaluate("""(h)=>{const t=document.querySelector(h);const r=t.getBoundingClientRect();const top=document.querySelector('.top').getBoundingClientRect().bottom;
              const mp=document.getElementById('menu-panel');return {panelHidden:mp.hidden,secTop:Math.round(r.top),barBottom:Math.round(top),scrollY:Math.round(scrollY),burgerExpanded:document.getElementById('burger').getAttribute('aria-expanded'),focus:document.activeElement.id||document.activeElement.tagName,bodyOv:getComputedStyle(document.body).overflow}}""",href)
            if href=='#comanda': S('06_nav_to_comanda')
        # Esc inchide panoul; focus revine pe burger
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400); pg.click('#burger'); pg.wait_for_timeout(700); pg.keyboard.press('Escape'); pg.wait_for_timeout(600)
        nav['esc']=pg.evaluate("()=>({hidden:document.getElementById('menu-panel').hidden,focus:document.activeElement.id||document.activeElement.tagName})")
        # scrim
        pg.click('#burger'); pg.wait_for_timeout(700); pg.mouse.click(8,h-8); pg.wait_for_timeout(600); nav['scrim_hidden']=pg.evaluate("()=>document.getElementById('menu-panel').hidden")
        if not nav['scrim_hidden']: pg.click('#menu-panel .x'); pg.wait_for_timeout(500)
    else:
        for href in ('#hero','#meniu','#cum','#local'):
            pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(300)
            pg.click(f'.top__nav a[href="{href}"]'); pg.wait_for_timeout(1500)
            nav[href]=pg.evaluate("""(h)=>{const t=document.querySelector(h);const r=t.getBoundingClientRect();return {secTop:Math.round(r.top),barBottom:Math.round(document.querySelector('.top').getBoundingClientRect().bottom),scrollY:Math.round(scrollY)}}""",href)
    R['nav']=nav

    # ---- scroll prin toata pagina ----
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
    H=pg.evaluate("document.documentElement.scrollHeight"); y=0; sc=[]; i=0
    R['scroll']={'height':H,'dock_overlap':[],'overflow_pts':[]}
    while y<H:
        pg.evaluate(f"window.scrollTo(0,{y})"); pg.wait_for_timeout(500)
        d=pg.evaluate("""()=>{const dk=document.getElementById('dock');const r=dk.getBoundingClientRect();const vis=!dk.hasAttribute('inert')&&getComputedStyle(dk).visibility!=='hidden'&&+getComputedStyle(dk).opacity>0.1&&r.top<innerHeight;
          let hit=[];if(vis){for(const e of document.querySelectorAll('main p,main h2,main a,main button,main li,.foot p,.foot a')){if(e.closest('.dock')||e.closest('[hidden]'))continue;const q=e.getBoundingClientRect();if(!q.width)continue;if(q.bottom>r.top&&q.top<r.bottom&&q.right>r.left&&q.left<r.right&&e.matches('a,button,.btn')&&q.top<r.top){hit.push('inter '+(e.className||e.tagName).toString().slice(0,20))}}}
          return {dockVisible:vis,dockTop:Math.round(r.top),hit,sw:document.documentElement.scrollWidth-document.documentElement.clientWidth}}""")
        if d['hit']: R['scroll']['dock_overlap'].append((y,d['hit']))
        if d['sw']>0: R['scroll']['overflow_pts'].append((y,d['sw']))
        if i in (2,4,6,8): pass
        i+=1; y+=int(h*.85)
    for sid in ('cum','meniu','local','comanda'):
        pg.evaluate(f"document.getElementById('{sid}').scrollIntoView({{behavior:'instant',block:'start'}})"); pg.wait_for_timeout(1000); S(f'07_{sid}'); tgt(pg,'sec_'+sid,R)
    # tab-uri meniu: clic pe fiecare
    mt=[]
    for k in range(7):
        pg.evaluate("document.getElementById('meniu').scrollIntoView({behavior:'instant',block:'start'})")
        pg.click(f'#mtab-{k}'); pg.wait_for_timeout(250)
        mt.append(pg.evaluate("(k)=>({sel:document.getElementById('mtab-'+k).getAttribute('aria-selected'),shown:!document.getElementById('mlist-'+k).hidden,sw:document.documentElement.scrollWidth-document.documentElement.clientWidth})",k))
    R['menu_tabs']=mt
    pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(900); S('08_footer'); tgt(pg,'footer',R)
    R['footer']=pg.evaluate("""()=>{const dk=document.getElementById('dock');const f=document.querySelector('.foot__alt');const r=f.getBoundingClientRect();const d=dk.getBoundingClientRect();
      const dv=!dk.hasAttribute('inert')&&+getComputedStyle(dk).opacity>0.1&&d.top<innerHeight;const last=[...document.querySelectorAll('.foot p,.foot a')].map(e=>e.getBoundingClientRect().bottom);
      return {altBottom:Math.round(r.bottom),vh:innerHeight,dockVisible:dv,dockTop:Math.round(d.top),lastBottom:Math.round(Math.max(...last)),sw:document.documentElement.scrollWidth-document.documentElement.clientWidth,altH:Math.round(r.height)}}""")
    R['overflow']['bottom']=pg.evaluate(OVER_JS)
    R['clip_all']=pg.evaluate(CLIP_JS)
    R['imgs']=pg.evaluate(IMG_JS)
    # linkul spre cealalta varianta
    alt=pg.get_attribute('.foot__alt','href'); R['alt_href']=alt
    pg.click('.foot__alt'); pg.wait_for_timeout(1500); R['alt_url']=pg.url
    R['alt_title']=pg.title(); R['alt_other_hero']=pg.evaluate("()=>!!document.querySelector('.hero__tab')")
    # focus: tastatura vs atingere
    pg.goto(BASE+PAGES[name],wait_until='load'); pg.wait_for_timeout(2500)
    pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(900)
    R['focus_after_click']=pg.evaluate("()=>({fv:document.activeElement.matches(':focus-visible'),ol:getComputedStyle(document.activeElement).outlineStyle+' '+getComputedStyle(document.activeElement).outlineWidth})")
    pg.keyboard.press('Tab'); pg.wait_for_timeout(300)
    R['focus_after_tab']=pg.evaluate("()=>({el:(document.activeElement.className||document.activeElement.tagName).toString().slice(0,30),fv:document.activeElement.matches(':focus-visible'),ol:getComputedStyle(document.activeElement).outlineStyle+' '+getComputedStyle(document.activeElement).outlineWidth,bs:getComputedStyle(document.activeElement).boxShadow.slice(0,50)})")
    S('09_focus_kbd')
    R['errors']=errs
    ctx.close(); return R

res=[]
with sync_playwright() as p:
    b=p.chromium.launch()
    for name in pages:
        for vp in vps:
            try: res.append(run(b,name,vp))
            except Exception as e: res.append({'page':name,'vp':vp,'FATAL':str(e)[:400]}); print('FATAL',name,vp,str(e)[:300])
            print('done',name,vp,flush=True)
    b.close()
fn='/home/claude/snaq_v5/qa/qa_final'+('_rm' if RM else '')+('_'+'_'.join(sys.argv[1:]) if len(sys.argv)>1 else '')+'.json'
json.dump(res,open(fn,'w'),indent=1,ensure_ascii=False); print(fn)
