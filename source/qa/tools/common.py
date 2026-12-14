import json, time
from playwright.sync_api import sync_playwright
URL = 'http://localhost:8765/'
VPS = {'360x640': (360, 640, 3, True), '390x844': (390, 844, 3, True), '1440x900': (1440, 900, 1, False)}
SHOTS = '/home/claude/snaq_v5/qa/shots/'

class Page:
    def __init__(self, p, vp, reduced=False, throttle=None, video=None, saved_data=False):
        w, h, dpr, mob = VPS[vp] if isinstance(vp, str) else vp
        self.b = p.chromium.launch()
        kw = dict(viewport={'width': w, 'height': h}, device_scale_factor=dpr, has_touch=mob, is_mobile=mob,
                  reduced_motion='reduce' if reduced else 'no-preference')
        if video: kw.update(record_video_dir=video, record_video_size={'width': w, 'height': h})
        self.ctx = self.b.new_context(**kw)
        self.pg = self.ctx.new_page(); self.errs = []; self.reqs = []
        self.pg.on('pageerror', lambda e: self.errs.append('PAGEERROR ' + str(e)))
        self.pg.on('console', lambda m: self.errs.append(f'CONSOLE {m.type}: {m.text}') if m.type in ('error', 'warning') else None)
        self.pg.on('requestfailed', lambda r: self.errs.append('REQFAILED ' + r.url))
        self.pg.on('response', lambda r: self.reqs.append((r.url, r.status, int(r.headers.get('content-length', 0) or 0), time.time())) )
        self.cdp = None
        if throttle:
            self.cdp = self.ctx.new_cdp_session(self.pg); self.cdp.send('Emulation.setCPUThrottlingRate', {'rate': throttle})
        self.pg.add_init_script("""window.__lt=[];try{new PerformanceObserver(l=>{l.getEntries().forEach(e=>window.__lt.push([Math.round(e.startTime),Math.round(e.duration)]))}).observe({type:'longtask',buffered:true})}catch(e){}""")
    def go(self, wait=2600):
        self.pg.goto(URL, wait_until='load'); self.pg.wait_for_timeout(wait)
    def shot(self, name, full=False):
        self.pg.screenshot(path=SHOTS + name + '.png', full_page=full)
    def swipe(self, dx, y=None, steps=8):
        """swipe tactil real prin CDP (genereaza pointer events cu pointerType=touch)"""
        cdp = self.ctx.new_cdp_session(self.pg)
        vw = self.pg.viewport_size['width']; vh = self.pg.viewport_size['height']
        y = y or int(vh * 0.45); x0 = vw // 2 + (-dx // 2 if dx < 0 else -dx // 2) + (dx // 2 if dx > 0 else 0)
        x0 = vw // 2 - dx // 2; x1 = x0 + dx
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [{'x': x0, 'y': y}]})
        for i in range(1, steps + 1):
            cdp.send('Input.dispatchTouchEvent', {'type': 'touchMove', 'touchPoints': [{'x': x0 + (x1 - x0) * i / steps, 'y': y}]})
        cdp.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []})
        cdp.detach()
    def active(self): return self.pg.evaluate("document.getElementById('hero').dataset.active")
    def close(self): self.ctx.close(); self.b.close()
