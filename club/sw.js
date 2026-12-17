/* /club/ nu mai folosește service worker (pagina e acum una singură). Cel vechi se dezînregistrează singur. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => { e.waitUntil(self.registration.unregister()); });
