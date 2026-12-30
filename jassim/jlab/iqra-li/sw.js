// يخلي الموقع يفتح بسرعة وبدون نت. ملفات القراءة من الذاكرة، والصفحة من النت أول
const V = 'jlab-help-2';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(k => Promise.all(k.filter(x => x.startsWith('jlab-help-') && x !== V).map(x => caches.delete(x)))).then(() => clients.claim())));
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const net = () => fetch(e.request).then(r => { if (r.ok && !r.redirected && r.type === 'basic') { const c = r.clone(); e.waitUntil(caches.open(V).then(x => x.put(e.request, c))); } return r; });
  const old = () => caches.match(e.request, { ignoreSearch: true });
  e.respondWith(/\/(lib|img)\//.test(u.pathname) ? old().then(r => r || net()) : net().catch(() => old().then(r => r || Response.error())));
});
