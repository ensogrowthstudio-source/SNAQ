import json, time, os
from playwright.sync_api import sync_playwright
URL = 'http://localhost:8801/v2/'
SH = '/home/claude/snaq_v5/qa/shots-checkout/'
VPS = {'360x640': (360, 640, 3, True), '390x844': (390, 844, 3, True), '440x956': (440, 956, 2, True), '1440x900': (1440, 900, 1, False)}
class P:
    def __init__(self, p, vp, reduced=False, video=None, perms=None, url=URL, ch=None):
        w, h, dpr, mob = VPS[vp]
        self.b = p.chromium.launch(channel=ch) if ch else p.chromium.launch()
        kw = dict(viewport={'width': w, 'height': h}, device_scale_factor=dpr, has_touch=mob, is_mobile=mob,
                  reduced_motion='reduce' if reduced else 'no-preference', service_workers='allow')
        if video: kw.update(record_video_dir=video, record_video_size={'width': w, 'height': h})
        self.ctx = self.b.new_context(**kw)
        if perms: self.ctx.grant_permissions(perms, origin='http://localhost:8801')
        self.pg = self.ctx.new_page(); self.errs = []; self.urls = []
        self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
        self.pg.on('console', lambda m: self.errs.append(f'CONSOLE {m.type}: {m.text}') if m.type in ('error',) else None)
        self.pg.on('requestfailed', lambda r: self.errs.append('REQFAILED ' + r.url))
        self.pg.on('request', lambda r: self.urls.append(r.url))
        self.url = url
    def go(self, wait=2800):
        self.pg.goto(self.url, wait_until='load'); self.pg.wait_for_timeout(wait)
    def shot(self, name):
        self.pg.screenshot(path=SH + name + '.png')
    def close(self): self.ctx.close(); self.b.close()
