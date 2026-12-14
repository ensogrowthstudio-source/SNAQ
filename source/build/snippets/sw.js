/* SNAQ v2 · service worker. Fără server de push: doar cache (offline după prima vizită) + notificări locale (showNotification din pagină).
   HTML și JS: network-first (cu fallback pe cache); imagini/fonturi/media: cache-first. Versiunea se schimbă la fiecare build. */
const VERSION = '__VERSION__';
const CACHE = 'snaq-v2-' + VERSION;
const CORE = ['./', 'index.html', 'tava.js', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png',
  '../img/double-bacon/thumb-128.webp', '../img/double-el-chapo/thumb-128.webp', '../img/italian-beef-roll/thumb-128.webp',
  '../img/double-bacon/hero-600.webp', '../img/double-bacon/hero-1000.webp', '../img/double-bacon/hero-600.avif', '../img/double-bacon/hero-1000.avif',
  '../img/double-el-chapo/hero-600.webp', '../img/double-el-chapo/hero-1000.webp', '../img/double-el-chapo/hero-600.avif', '../img/double-el-chapo/hero-1000.avif',
  '../img/italian-beef-roll/hero-600.webp', '../img/italian-beef-roll/hero-1000.webp', '../img/italian-beef-roll/hero-600.avif', '../img/italian-beef-roll/hero-1000.avif',
  '../img/press.webp', '../img/assemble.webp', '../img/local.webp'];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then((c) => Promise.all(CORE.map((u) => c.add(new Request(u, { cache: 'reload' })).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(caches.keys().then((ks) => Promise.all(ks.filter((k) => k.startsWith('snaq-v2-') && k !== CACHE).map((k) => caches.delete(k)))).then(() => self.clients.claim()));
});

function networkFirst(req) {
  return new Promise((resolve) => {
    let done = false;
    const fromCache = () => caches.match(req, { ignoreSearch: true }).then((r) => r || (req.mode === 'navigate' ? caches.match('index.html') || caches.match('./') : undefined));
    const t = setTimeout(() => { if (!done) fromCache().then((r) => { if (r && !done) { done = true; resolve(r) } }) }, 4000);
    fetch(req).then((res) => {
      clearTimeout(t); done = true;
      if (res && res.ok) { const cp = res.clone(); caches.open(CACHE).then((c) => c.put(req, cp)) }
      resolve(res);
    }).catch(() => { clearTimeout(t); fromCache().then((r) => { done = true; resolve(r || Response.error()) }) });
  });
}
function cacheFirst(req) {
  return caches.match(req).then((hit) => hit || fetch(req).then((res) => {
    if (res && res.ok && res.type === 'basic') { const cp = res.clone(); caches.open(CACHE).then((c) => c.put(req, cp)) }
    return res;
  }));
}
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);
  if (u.origin !== location.origin) return;               /* wa.me, Glovo etc.: nu le atingem */
  if (req.headers.has('range')) return;                    /* media cu Range: direct din rețea */
  const isDoc = req.mode === 'navigate' || req.destination === 'document';
  const isAsset = /\.(avif|webp|png|jpe?g|svg|woff2?|mp4|ico)$/i.test(u.pathname);
  if (isAsset) e.respondWith(cacheFirst(req));
  else if (isDoc || /\.(js|webmanifest|json)$/i.test(u.pathname)) e.respondWith(networkFirst(req));
});

self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const url = (e.notification.data && e.notification.data.url) || './';
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then((cs) => {
    for (const c of cs) { if ('focus' in c) return c.focus(); }
    return self.clients.openWindow(url);
  }));
});
