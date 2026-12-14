from co_common import *
with sync_playwright() as p:
    c = P(p, '390x844'); c.go()
    pg = c.pg
    print(pg.evaluate("[document.querySelector('.hero__cta').innerText, document.querySelector('.prod.is-active .prod__price').innerText]"))
    c.shot('smoke_0')
    pg.click('[data-add-active]'); pg.wait_for_timeout(1200); c.shot('smoke_1')
    print(pg.evaluate("document.querySelector('#tbar').innerText"))
    pg.click('[data-tava-open]'); pg.wait_for_timeout(1000); c.shot('smoke_2')
    print(c.errs)
    c.close()
