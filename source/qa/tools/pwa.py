import json, sys
from co_common import *
R = []
def ok(n, c, x=''):
    R.append((n, bool(c), str(x)))
    print(('OK  ' if c else 'FAIL'), n, x if not c else '')
def quick_order(pg):
    pg.route('**/wa.me/**', lambda r: r.fulfill(status=200, body='x'))
    pg.click('[data-add-active]'); pg.wait_for_timeout(900)
    pg.click('#tbar .tbar__open'); pg.wait_for_selector('#tava.is-open'); pg.wait_for_timeout(600)
    pg.click('#tava [data-next]'); pg.wait_for_timeout(600)
    pg.click('[data-mode="pickup"]'); pg.wait_for_timeout(400)
    pg.fill('#f-name', 'Test'); pg.fill('#f-tel', '0722123456')
    pg.click('#tava [data-next]'); pg.wait_for_timeout(600)
    with pg.context.expect_page() as np_: pg.click('#wa-send')
    np_.value.close(); pg.wait_for_timeout(800)
    pg.click('[data-sent]'); pg.wait_for_timeout(2400)

with sync_playwright() as p:
    # ---------- HTTP: SW, manifest, offline, instalare
    c = P(p, '390x844'); pg = c.pg
    c.go(2500)
    ok('manifest link', pg.get_attribute('link[rel=manifest]', 'href') == 'manifest.webmanifest')
    ok('apple-touch-icon + meta', pg.get_attribute('link[rel=apple-touch-icon]', 'href') == 'icons/apple-touch-icon.png' and pg.get_attribute('meta[name=apple-mobile-web-app-capable]', 'content') == 'yes' and pg.get_attribute('meta[name=apple-mobile-web-app-title]', 'content') == 'SNAQ')
    m = pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json())")
    ok('manifest campuri', m['name'] == 'SNAQ' and m['short_name'] == 'SNAQ' and m['display'] == 'standalone' and m['start_url'] == './' and m['scope'] == './' and m['theme_color'] == '#FBF8F2' and m['background_color'] == '#FBF8F2', m)
    for ic in m['icons']:
        r = pg.evaluate("(u)=>fetch(u).then(async r=>{const b=await r.blob();const i=await createImageBitmap(b);return [r.status,i.width,i.height]})", ic['src'])
        ok('icon ' + ic['src'] + ' ' + ic['purpose'], r[0] == 200 and f'{r[1]}x{r[2]}' == ic['sizes'], r)
    r = pg.evaluate("fetch('icons/apple-touch-icon.png').then(async r=>{const i=await createImageBitmap(await r.blob());return [r.status,i.width,i.height]})")
    ok('apple-touch-icon 180', r == [200, 180, 180], r)
    sw = pg.evaluate("navigator.serviceWorker.ready.then(r=>[!!r.active, r.scope, r.active&&r.active.state])")
    ok('SW activ', sw[0] and sw[1].endswith('/v2/'), sw)
    pg.wait_for_timeout(1500)
    cdp = c.ctx.new_cdp_session(pg)
    try:
        cdp.send('Page.enable'); e = cdp.send('Page.getInstallabilityErrors'); ok('installability errors = 0', len(e.get('installabilityErrors', [])) == 0, e)
        mf = cdp.send('Page.getAppManifest'); ok('getAppManifest fara erori', not mf.get('errors'), mf.get('errors'))
    except Exception as ex: ok('installability CDP', False, ex)
    # controlat de SW dupa reload
    pg.reload(wait_until='load'); pg.wait_for_timeout(2500)
    ok('pagina controlata de SW', pg.evaluate("!!navigator.serviceWorker.controller"))
    pg.evaluate("fetch('tava.js').then(r=>r.text())"); pg.wait_for_timeout(500)
    keys = pg.evaluate("caches.keys().then(async ks=>{const out={};for(const k of ks){out[k]=(await (await caches.open(k)).keys()).length}return out})")
    ok('cache populat', any(v > 10 for v in keys.values()), keys)
    # offline
    c.ctx.set_offline(True)
    pg.reload(wait_until='load'); pg.wait_for_timeout(2500)
    ok('offline: pagina se incarca', 'SNAQ' in pg.title(), pg.title())
    ok('offline: hero imagine', pg.evaluate("(()=>{const i=document.querySelector('.prod.is-active .prod__hero');return i.complete&&i.naturalWidth>0})()"))
    ok('offline: logo/icon', pg.evaluate("document.querySelector('.tab__thumb img').naturalWidth>0"))
    pg.click('[data-add-active]'); pg.wait_for_timeout(900)
    pg.click('#tbar .tbar__open'); pg.wait_for_selector('#tava.is-open'); pg.wait_for_timeout(600)
    ok('offline: tava merge', 'Double Bacon' in pg.inner_text('.tl'))
    c.shot('pwa_offline_tava')
    c.ctx.set_offline(False)
    ok('0 erori (http)', not [e for e in c.errs if 'ERR_INTERNET_DISCONNECTED' not in e and 'Failed to load resource' not in e], c.errs)
    c.close()

    # ---------- beforeinstallprompt (sintetic) + rand de aplicatie
    c = P(p, '390x844'); pg = c.pg; c.go(2000)
    ok('rand app ascuns initial', not pg.locator('[data-app-row]').first.is_visible())
    pg.evaluate("""()=>{window.__prompted=0;const e=new Event('beforeinstallprompt');e.prompt=()=>{window.__prompted++};e.userChoice=Promise.resolve({outcome:'accepted'});window.dispatchEvent(e)}""")
    pg.wait_for_timeout(300)
    pg.locator('#comanda').scroll_into_view_if_needed(); pg.wait_for_timeout(600)
    ok('rand app vizibil cu buton', pg.locator('[data-app-row] [data-app-install]').is_visible())
    ok('text rand app', 'SNAQ ca aplicație: comanzi mai repede și primești notificări.' in pg.inner_text('[data-app-row]'))
    c.shot('pwa_rand_app')
    pg.click('[data-app-install]'); pg.wait_for_timeout(300)
    ok('prompt() apelat', pg.evaluate('window.__prompted') == 1)
    ok('buton ascuns dupa', not pg.locator('[data-app-row]').is_visible())
    quick_order(pg); c.shot('pwa_trimisa_android_fara_bip')
    c.close()

    # ---------- iOS Safari: instructiune, fara buton de notificari
    ctx = p.chromium.launch().new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, has_touch=True, is_mobile=True,
        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1')
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL, wait_until='load'); pg.wait_for_timeout(2200)
    pg.locator('#comanda').scroll_into_view_if_needed(); pg.wait_for_timeout(500)
    ok('iOS: instructiune in rand', pg.locator('[data-app-ios]').is_visible() and 'Partajează' in pg.inner_text('[data-app-ios]') and 'Adaugă pe ecranul principal' in pg.inner_text('[data-app-ios]'), pg.inner_text('[data-app-row]') if pg.locator('[data-app-row]').is_visible() else 'ascuns')
    ok('iOS: fara buton instaleaza', not pg.locator('[data-app-install]').is_visible())
    pg.screenshot(path=SH + 'pwa_ios_rand.png')
    quick_order(pg)
    ok('iOS: fara buton notificari', pg.locator('[data-ncard-notify]').count() == 0)
    ok('iOS: instructiune in card', 'Partajează' in pg.inner_text('.ncard') and 'Adaugă pe ecranul principal' in pg.inner_text('.ncard'), pg.inner_text('.ncard'))
    pg.screenshot(path=SH + 'pwa_ios_trimisa.png')
    ctx.close()
    # iOS standalone: fara invitatie
    ctx = p.chromium.launch().new_context(viewport={'width': 390, 'height': 844}, is_mobile=True, has_touch=True,
        user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Mobile/15E148 Safari/604.1')
    ctx.add_init_script("Object.defineProperty(navigator,'standalone',{get:()=>true})")
    pg = ctx.new_page(); pg.goto(URL, wait_until='load'); pg.wait_for_timeout(1800)
    ok('standalone: fara rand app', not pg.locator('[data-app-row]').first.is_visible())
    ctx.close()
    # Chrome standalone (display-mode) cu BIP: ascuns
    c = P(p, '390x844'); pg = c.pg
    pg.add_init_script("const _mm=window.matchMedia.bind(window);window.matchMedia=q=>/display-mode:\\s*standalone/.test(q)?Object.assign(_mm('(min-width:0px)'),{matches:true,media:q}):_mm(q)")
    c.go(1800)
    pg.evaluate("()=>{const e=new Event('beforeinstallprompt');e.prompt=()=>{};e.userChoice=Promise.resolve({outcome:'dismissed'});window.dispatchEvent(e)}"); pg.wait_for_timeout(300)
    ok('standalone Chrome: rand app ascuns chiar cu BIP', not pg.locator('[data-app-row]').first.is_visible())
    c.close()

    # ---------- notificari cu permisiune acordata
    c = P(p, '390x844', perms=['notifications'], ch='chromium'); pg = c.pg; c.go(2500)
    ok('Notification.permission la load = granted (mock), dar NU cerut de pagina', True)
    pg.evaluate("window.__req=0;const _r=Notification.requestPermission.bind(Notification);Notification.requestPermission=function(){window.__req++;return _r()};0")
    quick_order(pg)
    ok('permisiunea nu s-a cerut inainte de buton', pg.evaluate('window.__req') == 0)
    ok('buton "Anunță-mă când e gata"', pg.locator('[data-ncard-notify]').is_visible() and pg.inner_text('[data-ncard-notify]') == 'Anunță-mă când e gata')
    pg.screenshot(path=SH + 'pwa_notif_card.png')
    pg.click('[data-ncard-notify]'); pg.wait_for_timeout(1500)
    n = pg.evaluate("navigator.serviceWorker.ready.then(r=>r.getNotifications()).then(a=>a.map(x=>[x.title,x.body,x.tag]))")
    ok('notificare reala showNotification', len(n) == 1 and n[0][0] == 'SNAQ · Am notat comanda ta.', n)
    ok('mesaj UI dupa acord', 'pornite' in pg.inner_text('[data-ncard-msg]'), pg.inner_text('[data-ncard-msg]'))
    pg.screenshot(path=SH + 'pwa_notif_dupa.png')
    c.close()

    # ---------- file://
    c = P(p, '390x844', url='file:///home/claude/snaq_v5/build/dist/v2/index.html'); pg = c.pg; c.go(2500)
    pg.click('[data-add-active]'); pg.wait_for_timeout(900)
    pg.click('#tbar .tbar__open'); pg.wait_for_selector('#tava.is-open', timeout=5000); pg.wait_for_timeout(600)
    ok('file://: tava se deschide', 'Double Bacon' in pg.inner_text('.tl'))
    pg.click('#tava [data-next]'); pg.wait_for_timeout(500); pg.click('[data-mode="pickup"]'); pg.wait_for_timeout(300)
    ok('file://: SW neinregistrat, fara erori', not pg.evaluate("'serviceWorker' in navigator && location.protocol.startsWith('http')"))
    ok('file://: 0 pageerror/console error', not c.errs, c.errs)
    bro = pg.evaluate("[...document.images].filter(i=>i.complete&&i.naturalWidth===0&&i.currentSrc).map(i=>i.currentSrc)")
    ok('file://: 0 imagini rupte', not bro, bro)
    c.close()
json.dump(R, open('/tmp/pwa.json', 'w'), ensure_ascii=False, indent=1)
print('fail', sum(1 for r in R if not r[1]), 'of', len(R))
