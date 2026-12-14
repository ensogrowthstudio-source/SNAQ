import sys, urllib.parse, json
from co_common import *
VPN = sys.argv[1] if len(sys.argv) > 1 else '390x844'
RED = '--reduced' in sys.argv
res = {'vp': VPN, 'checks': [], 'errs': []}
def ok(name, cond, extra=''):
    res['checks'].append((name, bool(cond), str(extra)))
    if not cond: print('FAIL', VPN, name, extra)

def decode(url):
    q = url.split('?text=', 1)[1]; return urllib.parse.unquote(q)

def run(flow):
    with sync_playwright() as p:
        c = P(p, VPN, reduced=RED); pg = c.pg
        pg.route('**/wa.me/**', lambda r: r.fulfill(status=200, body='<html>wa</html>', content_type='text/html'))
        c.go(); n = [0]
        def shot(label):
            n[0] += 1; c.shot(f'{VPN}_{flow}_{n[0]:02d}_{label}')
        def txt(sel): return pg.inner_text(sel)
        def hero_add(k=1):
            for _ in range(k): pg.click('[data-add-active]'); pg.wait_for_timeout(900)
        def open_tava():
            pg.click('#tbar .tbar__open'); pg.wait_for_selector('#tava.is-open'); pg.wait_for_timeout(700)
        def nxt():
            pg.click('#tava [data-next]'); pg.wait_for_timeout(750)
        def fill(k, v):
            pg.fill('#f-'+k, v)
        shot('hero')
        if flow == 'a':  # ridicare
            hero_add(2); shot('hero_dupa_adaugare')
            ok('bara 2 produse 104', 'Tava · 2 produse · 104 lei' in txt('#tbar .tbar__txt'), txt('#tbar .tbar__txt'))
            open_tava(); shot('tava')
            pg.click('[data-ups-add="naked-fries"]'); pg.wait_for_timeout(600); shot('tava_cartofi')
            ok('upsell dispare dupa cartofi', pg.locator('[data-ups]').count() == 0)
            ok('total 126', '126 lei' in txt('[data-total]'), txt('[data-total]'))
            nxt(); shot('cum_primesti')
            nxt(); ok('fara mod: mesaj', pg.locator('#how-msg').is_visible(), ''); shot('cum_fara_mod')
            pg.click('[data-mode="pickup"]'); pg.wait_for_timeout(500); shot('ridicare_form')
            nxt(); shot('ridicare_erori')
            ok('erori nume+tel', pg.locator('#e-name').is_visible() and pg.locator('#e-tel').is_visible())
            ok('mesaj telefon gol', 'Scrie un număr de telefon la care te putem suna.' == txt('#e-tel'), txt('#e-tel'))
            ok('focus pe primul camp gresit', pg.evaluate("document.activeElement.id") == 'f-name', pg.evaluate("document.activeElement.id"))
            ok('aria-invalid', pg.get_attribute('#f-name', 'aria-invalid') == 'true')
            ok('aria-describedby', pg.get_attribute('#f-tel', 'aria-describedby') == 'e-tel')
            fill('name', 'Andrei'); fill('tel', '0722 12'); pg.locator('#f-tel').blur(); pg.wait_for_timeout(200)
            ok('telefon gresit', 'nu pare corect' in txt('#e-tel'), txt('#e-tel')); shot('telefon_gresit')
            fill('tel', '+40 722 123 456'); pg.locator('#f-tel').blur(); pg.wait_for_timeout(200)
            ok('+40 acceptat', not pg.locator('#e-tel').is_visible())
            pg.click('[data-when="30"]')
            pg.click('[data-note]'); pg.fill('#f-note', 'Fără ceapă, te rog'); pg.wait_for_timeout(300); shot('ridicare_completat')
            nxt(); shot('trimite')
            prev = txt('.prev')
            exp = 'Comandă SNAQ — RIDICARE (în 30 de minute)\n2 × Double Bacon\n1 × Naked Fries\nTotal: 126 lei\nNume: Andrei · Tel: 0722 123 456\nMențiuni: Fără ceapă, te rog\nPlată: la ridicare'
            ok('previzualizare = mesaj', prev == exp, repr(prev))
            href = pg.get_attribute('#wa-send', 'href')
            ok('url fara numar', href.startswith('https://wa.me/?text='), href[:40])
            ok('mesaj decodat', decode(href) == exp)
            ok('demo numar', 'Demo: numărul locației se adaugă la lansare.' in txt('.demo'))
            ok('target/rel', pg.get_attribute('#wa-send', 'target') == '_blank' and 'noopener' in pg.get_attribute('#wa-send', 'rel'))
            ok('URL pagina curat', '?' not in pg.url and '#' not in pg.url, pg.url)
            # inapoi fara pierdere
            pg.click('.tava__back'); pg.wait_for_timeout(700)
            ok('inapoi: date pastrate', pg.input_value('#f-name') == 'Andrei' and '0722' in pg.input_value('#f-tel') and pg.input_value('#f-note') == 'Fără ceapă, te rog')
            ok('inapoi: chip 30', pg.get_attribute('[data-when="30"]', 'aria-checked') == 'true')
            nxt()
            with pg.context.expect_page() as np_:
                pg.click('#wa-send')
            popup = np_.value; ok('popup wa.me', 'wa.me' in popup.url or 'whatsapp.com' in popup.url, popup.url[:60]); popup.close()
            pg.wait_for_timeout(900); shot('confirmare')
            ok('text confirmare', 'Am deschis WhatsApp cu comanda ta.' in txt('.cf__t') and 'Apasă trimite acolo.' in txt('.cf__d'))
            pg.click('[data-sent]'); pg.wait_for_timeout(2600); shot('comanda_trimisa')
            ok('stare trimisa', 'Comandă trimisă' in txt('.done__t'))
            ok('tava goala dupa', pg.evaluate("localStorage.getItem('snaq.tava.v1')") is None)
            ok('ultima comanda salvata', json.loads(pg.evaluate("localStorage.getItem('snaq.last.v1')"))['total'] == 126)
            ok('contact tinut minte', json.loads(pg.evaluate("localStorage.getItem('snaq.contact.v1')"))['name'] == 'Andrei')
            pg.keyboard.press('Escape'); pg.wait_for_timeout(500)
            ok('bara ascunsa', not pg.locator('#tbar.is-shown').count())
            pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            ok('Comanda din nou vizibil', pg.locator('#reorder').is_visible(), txt('#reorder') if pg.locator('#reorder').is_visible() else '')
            pg.locator('#reorder').scroll_into_view_if_needed(); pg.wait_for_timeout(300)
            shot('comanda_din_nou'); 
            pg.click('[data-reorder]'); pg.wait_for_timeout(900)
            ok('reorder in tava', 'Tava · 3 produse · 126 lei' in txt('#tbar .tbar__txt'), txt('#tbar .tbar__txt'))
            pg.reload(wait_until='load'); pg.wait_for_timeout(1500)
            ok('persistenta tava dupa reload', 'Tava · 3 produse · 126 lei' in txt('#tbar .tbar__txt'))
            ok('reorder ascuns cand tava plina', not pg.locator('#reorder').is_visible())
            # stepper la 0 scoate produsul
            open_tava(); pg.click('.tl__row[data-id="naked-fries"] [data-d="-1"]'); pg.wait_for_timeout(500)
            ok('stepper 0 scoate', pg.locator('.tl__row[data-id="naked-fries"]').count() == 0)
            ok('upsell revine', pg.locator('[data-ups]').count() == 1)
            pg.click('.tl__row[data-id="double-bacon"] [data-d="-1"]'); pg.click('.tl__row[data-id="double-bacon"] [data-d="-1"]'); pg.wait_for_timeout(600)
            ok('tava goala stare', 'Tava e goală' in txt('.empty__t'), ''); shot('tava_goala')
            # contact prefill
        elif flow == 'b':  # livrare >= 200
            hero_add(2)
            pg.click('.hero__tab[data-i="1"]'); pg.wait_for_timeout(1500); hero_add(2); shot('hero_tab2')
            ok('CTA 60 lei', 'Adaugă în tavă · 60 lei' in txt('[data-add-active]'), txt('[data-add-active]'))
            ok('bara 4 produse 224', 'Tava · 4 produse · 224 lei' in txt('#tbar .tbar__txt'), txt('#tbar .tbar__txt'))
            open_tava(); shot('tava'); 
            ok('prag atins', 'Îți livrăm noi comanda.' in txt('.ship__t'), txt('.ship__t'))
            nxt(); pg.click('[data-mode="delivery"]'); pg.wait_for_timeout(600); shot('livrare_form')
            ok('form livrare', pg.locator('#f-addr').count() == 1 and pg.get_attribute('#f-addr', 'autocomplete') == 'street-address')
            ok('atribute tel', pg.get_attribute('#f-tel', 'type') == 'tel' and pg.get_attribute('#f-tel', 'inputmode') == 'tel' and pg.get_attribute('#f-tel', 'autocomplete') == 'tel')
            ok('autocomplete nume', pg.get_attribute('#f-name', 'autocomplete') == 'given-name')
            ok('font input >=16', pg.evaluate("parseFloat(getComputedStyle(document.querySelector('#f-name')).fontSize)") >= 16)
            ok('plata la livrare', 'Plătești la livrare.' in txt('.pay'))
            nxt(); ok('adresa eroare', pg.locator('#e-addr').is_visible()); shot('livrare_erori')
            fill('name', 'Ioana'); fill('tel', '0733456789'); fill('addr', 'Str. Exemplu 10, sector 4'); fill('addr2', 'Bl. 2, sc. A, et. 3, interfon 14')
            pg.uncheck('[data-remember]') if False else None
            pg.click('.chk'); pg.wait_for_timeout(200)
            nxt(); shot('trimite')
            exp = 'Comandă SNAQ — LIVRARE\n2 × Double Bacon\n2 × Double El Chapo\nTotal: 224 lei\nNume: Ioana · Tel: 0733 456 789\nAdresă: Str. Exemplu 10, sector 4, Bl. 2, sc. A, et. 3, interfon 14\nPlată: la livrare'
            ok('mesaj livrare', decode(pg.get_attribute('#wa-send', 'href')) == exp, repr(decode(pg.get_attribute('#wa-send', 'href'))))
            pg.route('**/wa.me/**', lambda r: r.fulfill(status=200, body='x'))
            with pg.context.expect_page() as np_: pg.click('#wa-send')
            np_.value.close(); pg.wait_for_timeout(900); pg.click('[data-sent]'); pg.wait_for_timeout(2600); shot('comanda_trimisa')
            ok('contact NU tinut minte (debifat)', pg.evaluate("localStorage.getItem('snaq.contact.v1')") is None)
        elif flow == 'c':  # livrare < 200 -> prag + platforme
            hero_add(1); open_tava(); shot('tava'); nxt()
            pg.click('[data-mode="delivery"]'); pg.wait_for_timeout(600); shot('prag')
            ok('text prag', 'Livrăm noi comenzile de peste 200 lei.' in txt('.gate') and 'Mai adaugi 148 lei' in txt('.gate'), txt('.gate'))
            ok('fara formular', pg.locator('#f-name').count() == 0)
            ok('platforme', pg.locator('.gate .plat').count() == 3)
            nxt(); ok('continua explica', 'Pentru livrare mai adaugi 148 lei' in txt('#how-msg'), txt('#how-msg')); shot('prag_continua')
            pg.click('.gate__add'); pg.wait_for_timeout(1200); shot('dupa_adauga_din_meniu')
            ok('modal inchis, tava ramane', pg.locator('#tava.is-open').count() == 0 and 'Tava · 1 produs' in txt('#tbar .tbar__txt'))
            ok('scroll la meniu', pg.evaluate("document.getElementById('meniu').getBoundingClientRect().top") < 200, pg.evaluate("document.getElementById('meniu').getBoundingClientRect().top"))
            # adauga din meniu pana la prag
            for _ in range(2):
                pg.click('#mlist-1 .mrow:nth-child(4) .madd__plus') if False else None
            pg.click('.mtab:nth-child(2)'); pg.wait_for_timeout(300)
            plus = pg.locator('#mlist-1 .madd[data-id="double-el-chapo"] .madd__plus'); plus.scroll_into_view_if_needed(); plus.click(); pg.wait_for_timeout(900)
            shot('meniu_stepper')
            ok('stepper in meniu', pg.locator('#mlist-1 .madd[data-id="double-el-chapo"] .stp').is_visible())
            pg.locator('#mlist-1 .madd[data-id="double-el-chapo"] [data-d="1"]').click(); pg.wait_for_timeout(300)
            pg.locator('#mlist-1 .madd[data-id="double-el-chapo"] [data-d="1"]').click(); pg.wait_for_timeout(800)
            ok('bara 4... 52+180=232', 'Tava · 4 produse · 232 lei' in txt('#tbar .tbar__txt'), txt('#tbar .tbar__txt'))
            open_tava(); nxt(); ok('mod pastrat delivery', pg.get_attribute('[data-mode="delivery"]', 'aria-checked') == 'true'); ok('formular acum', pg.locator('#f-addr').count() == 1); shot('livrare_dupa_prag')
        res['errs'] = c.errs
        ok('0 pageerror/console error', not c.errs, c.errs)
        # fara cereri catre alt server decat localhost/wa.me
        ext = [u for u in c.urls if not u.startswith('http://localhost') and not u.startswith('data:') and not u.startswith('blob:')]
        ok('nicio cerere externa in afara de wa.me', all('wa.me' in u for u in ext), ext)
        c.close()
for f in (sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 'abc'):
    run(f)
json.dump(res, open(f'/tmp/flow_{VPN}.json', 'w'), ensure_ascii=False, indent=1)
print(VPN, 'checks', len(res['checks']), 'fail', sum(1 for c in res['checks'] if not c[1]))
