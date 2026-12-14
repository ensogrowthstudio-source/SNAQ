import json, sys
from co_common import *
JS = r"""
() => {
  const out = {small: [], contrast: [], overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth};
  const vis = e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none' && !e.closest('[hidden],[inert]') && +cs.opacity > 0.05; };
  const scope = document.querySelector('#tava.is-open') || document.querySelector('#order.is-open') || document.body;
  const sel = 'a[href],button,input:not([type=hidden]),textarea,[role=radio],[role=tab]';
  scope.querySelectorAll(sel).forEach(e => {
    if (!vis(e)) return; const r = e.getBoundingClientRect();
    if (e.type === 'checkbox') { const l = e.closest('label').getBoundingClientRect(); if (l.height >= 44) return; }
    if (e.classList.contains('skip')) return;
    if (r.top > innerHeight + 4000) return;
    if (r.width < 43.5 || r.height < 43.5) out.small.push([e.tagName, (e.className || '').toString().slice(0, 30), (e.innerText || e.getAttribute('aria-label') || '').slice(0, 24), Math.round(r.width), Math.round(r.height)]);
  });
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4) }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]) };
  const parse = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null; const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1] };
  const bgOf = e => { let c = [251, 248, 242]; const chain = []; for (let n = e; n; n = n.parentElement) chain.push(n);
    for (const n of chain.reverse()) { const p = parse(getComputedStyle(n).backgroundColor); if (p && p[3] > 0) { const a = p[3]; c = [0, 1, 2].map(i => p[i] * a + c[i] * (1 - a)) } } return c };
  const w = document.createTreeWalker(scope, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (w.nextNode()) { const t = w.currentNode; if (!t.nodeValue.trim()) continue; const e = t.parentElement; if (seen.has(e) || !vis(e)) continue; seen.add(e);
    if (e.closest('.hero__word,.sr,.sr-only,.asm,script,style')) continue;
    if (e.closest('.hero') && e.closest('.prod__visual')) continue;
    const cs = getComputedStyle(e); const fg = parse(cs.color); const bg = bgOf(e); if (!fg) continue;
    const a = fg[3]; const f2 = [0, 1, 2].map(i => fg[i] * a + bg[i] * (1 - a));
    const L1 = lum(f2), L2 = lum(bg); const cr = (Math.max(L1, L2) + .05) / (Math.min(L1, L2) + .05);
    const size = parseFloat(cs.fontSize), bold = +cs.fontWeight >= 700; const large = size >= 24 || (size >= 18.66 && bold);
    if (cr < (large ? 3 : 4.5)) out.contrast.push([t.nodeValue.trim().slice(0, 30), cr.toFixed(2), cs.color, size]);
  }
  return out;
}
"""
VPN = sys.argv[1]
R = {'vp': VPN, 'states': {}}
def chk(pg, name):
    r = pg.evaluate(JS); R['states'][name] = r
    bad = r['overflow'] > 0 or r['small'] or r['contrast']
    print(('FAIL ' if bad else 'ok   ') + VPN, name, 'overflow', r['overflow'], 'small', r['small'][:6], 'contrast', r['contrast'][:6])
with sync_playwright() as p:
    c = P(p, VPN); pg = c.pg
    pg.route('**/wa.me/**', lambda r: r.fulfill(status=200, body='x'))
    c.go(2800)
    chk(pg, 'hero')
    pg.click('[data-add-active]'); pg.wait_for_timeout(1000); chk(pg, 'hero+bara')
    # meniu
    pg.locator('#meniu').scroll_into_view_if_needed(); pg.wait_for_timeout(500); chk(pg, 'meniu')
    pg.locator('#comanda').scroll_into_view_if_needed(); pg.wait_for_timeout(700); chk(pg, 'comanda')
    pg.evaluate("window.scrollTo(0,document.documentElement.scrollHeight)"); pg.wait_for_timeout(500)
    R['states']['sfarsit'] = {'overflow': pg.evaluate("document.documentElement.scrollWidth-document.documentElement.clientWidth")}
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(400)
    # sheet platforme prin chip
    pg.click('.prod.is-active .badge-btn'); pg.wait_for_timeout(700); chk(pg, 'platforme'); c.shot(f'{VPN}_x_platforme')
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    # tava: tastatura
    pg.focus('#tbar .tbar__open'); pg.keyboard.press('Enter'); pg.wait_for_selector('#tava.is-open'); pg.wait_for_timeout(700)
    chk(pg, 'tava')
    inside = True
    for i in range(14):
        pg.keyboard.press('Tab'); inside &= pg.evaluate("document.querySelector('#tava').contains(document.activeElement)")
    for i in range(14):
        pg.keyboard.press('Shift+Tab'); inside &= pg.evaluate("document.querySelector('#tava').contains(document.activeElement)")
    print('focus trap', inside); R['trap'] = inside
    pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
    back = pg.evaluate("document.activeElement.className"); print('focus revine pe', back); R['focus_back'] = back
    R['esc_inchide'] = pg.locator('#tava.is-open').count() == 0
    R['tava_ramane'] = 'Tava · 1 produs' in pg.inner_text('#tbar .tbar__txt')
    print('esc inchide', R['esc_inchide'], 'tava ramane', R['tava_ramane'])
    # tava cu tastatura: pasul 2 + radio cu sageti
    pg.click('#tbar .tbar__open'); pg.wait_for_selector('#tava.is-open'); pg.wait_for_timeout(600)
    pg.focus('#tava [data-next]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(700)
    pg.focus('.omode[data-mode="pickup"]'); pg.keyboard.press('Space'); pg.wait_for_timeout(400)
    pg.focus('.omode[data-mode="pickup"]'); pg.keyboard.press('ArrowDown'); pg.wait_for_timeout(400)
    R['radio_sageti'] = pg.get_attribute('.omode[data-mode="delivery"]', 'aria-checked') == 'true'; print('radio sageti', R['radio_sageti'])
    pg.keyboard.press('ArrowUp'); pg.wait_for_timeout(400)
    chk(pg, 'cum_primesti_pickup')
    pg.fill('#f-name', 'Ana'); pg.fill('#f-tel', '0744111222')
    pg.focus('#tava [data-next]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(700); chk(pg, 'trimite')
    with pg.context.expect_page() as np_: pg.focus('#wa-send'); pg.keyboard.press('Enter')
    np_.value.close(); pg.wait_for_timeout(900); chk(pg, 'confirmare')
    pg.focus('[data-sent]'); pg.keyboard.press('Enter'); pg.wait_for_timeout(2600); chk(pg, 'trimisa')
    R['errs'] = c.errs; print('errs', c.errs)
    c.close()
json.dump(R, open(f'/tmp/a11y_{VPN}.json', 'w'), ensure_ascii=False, indent=1)
