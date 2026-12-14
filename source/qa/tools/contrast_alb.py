"""Contrast crawl pe pagina alba: pentru fiecare nod text vizibil, culoarea textului vs fundalul efectiv (primul strat opac in sus pe arbore,
alfa compus). Scrie JSON; raportul din qa/ALB.md se face din el."""
import json, sys
from playwright.sync_api import sync_playwright
JS = r"""
() => {
  const parse = c => { const m = c.match(/rgba?\(([^)]+)\)/); if(!m) return [0,0,0,0]; const p = m[1].split(',').map(parseFloat); return [p[0],p[1],p[2], p.length>3?p[3]:1]; };
  const over = (f,b) => { const a=f[3]; return [f[0]*a+b[0]*(1-a), f[1]*a+b[1]*(1-a), f[2]*a+b[2]*(1-a), 1]; };
  const lum = c => { const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)}; return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2]); };
  const ratio = (a,b) => { let x=lum(a),y=lum(b); if(x<y)[x,y]=[y,x]; return (x+.05)/(y+.05); };
  const bgOf = el => { const layers=[]; for(let n=el;n&&n.nodeType===1;n=n.parentElement){ const cs=getComputedStyle(n); const c=parse(cs.backgroundColor); if(c[3]>0) layers.push(c); if(cs.backgroundImage!=='none' && !/gradient/.test(cs.backgroundImage)) return null; if(c[3]===1) break; } let b=[251,248,242,1]; for(let i=layers.length-1;i>=0;i--) b=over(layers[i],b); return b; };
  const out=[]; const seen=new Set();
  const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
  let t; while(t=w.nextNode()){
    const s=t.nodeValue.trim(); if(!s) continue; const el=t.parentElement; if(!el) continue;
    const cs=getComputedStyle(el); if(cs.visibility==='hidden'||cs.display==='none'||el.closest('[hidden],.sr,[inert]')) continue;
    if(el.closest('.hero__word,script,style')) continue;
    const r=el.getBoundingClientRect(); if(r.width<2||r.height<2) continue;
    const fg0=parse(cs.color); const bg=bgOf(el); if(!bg) continue; const fg=over(fg0,bg);
    const size=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700; const large=size>=24||(size>=18.66&&bold);
    const key=(el.className||el.tagName)+'|'+cs.color+'|'+bg.join(',')+'|'+size; if(seen.has(key)) continue; seen.add(key);
    out.push({sel:(el.className&&typeof el.className==='string'?'.'+el.className.split(' ')[0]:el.tagName.toLowerCase()), text:s.slice(0,28), fg:cs.color, bg:'rgb('+bg.slice(0,3).map(Math.round)+')', size, large, ratio:+ratio(fg,bg).toFixed(2), need:large?3:4.5});
  }
  return out;
}
"""
res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, (w, h, m) in {'390': (390, 844, True), '1440': (1440, 900, False)}.items():
        ctx = b.new_context(viewport={'width': w, 'height': h}, has_touch=m, is_mobile=m); pg = ctx.new_page()
        pg.goto('http://localhost:8765/alb/index.html'); pg.wait_for_timeout(3000)
        rows = []
        def grab(tag): rows.extend([dict(r, state=tag) for r in pg.evaluate(JS)])
        grab('hero')
        pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(2200); grab('ce-are'); pg.click('.prod.is-active .prod__explode'); pg.wait_for_timeout(800)
        for sid in ('cum', 'meniu', 'local', 'comanda'):
            pg.evaluate(f"document.getElementById('{sid}').scrollIntoView({{behavior:'instant',block:'start'}})"); pg.wait_for_timeout(900); grab(sid)
        pg.evaluate("window.scrollTo(0,document.body.scrollHeight)"); pg.wait_for_timeout(500); grab('footer')
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(500)
        pg.click('.hero__cta'); pg.wait_for_timeout(600); grab('sheet'); pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
        if m:
            pg.click('#burger'); pg.wait_for_timeout(600); grab('nav'); pg.keyboard.press('Escape')
        res[name] = rows; ctx.close()
    b.close()
json.dump(res, open('/home/claude/snaq_v5/qa/contrast_alb.json', 'w'), indent=1)
bad = [(k, r) for k, rows in res.items() for r in rows if r['ratio'] < r['need']]
print('total', sum(len(v) for v in res.values()), 'sub prag', len(bad))
for k, r in bad: print(k, r['state'], r['sel'], repr(r['text']), r['fg'], r['bg'], r['ratio'], 'need', r['need'])
