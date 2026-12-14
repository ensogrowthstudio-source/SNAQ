import glob, shutil, os
from co_common import *
D='/tmp/vid_co'; shutil.rmtree(D, ignore_errors=True)
with sync_playwright() as p:
    c = P(p, '390x844', video=D); pg = c.pg
    pg.route('**/wa.me/**', lambda r: r.fulfill(status=200, body='x'))
    c.go(2500)
    w = pg.wait_for_timeout
    pg.click('[data-add-active]'); w(1200); pg.click('[data-add-active]'); w(1400)
    pg.click('#tbar .tbar__open'); w(1200)
    pg.click('[data-ups-add="naked-fries"]'); w(1200)
    pg.click('#tava [data-next]'); w(1000)
    pg.click('[data-mode="pickup"]'); w(800)
    pg.click('#tava [data-next]'); w(1200)
    pg.fill('#f-name', 'Andrei'); w(300); pg.fill('#f-tel', '0722 123 456'); w(300); pg.click('[data-when="30"]'); w(900)
    pg.click('#tava [data-next]'); w(1800)
    with pg.context.expect_page() as np_: pg.click('#wa-send')
    np_.value.close(); w(1500)
    pg.click('[data-sent]'); w(4200)
    c.ctx.close(); c.b.close()
f = max(glob.glob(D + '/*.webm'), key=os.path.getsize); shutil.copy(f, '/home/claude/snaq_v5/qa/shots-checkout/flux_ridicare.webm'); print(os.path.getsize(f))
