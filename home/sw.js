// PV Girls Home app shell cache. Data (Supabase) is never cached.
const CACHE = 'pv-girls-home-v58';
const SHELL = ['./', 'index.html', 'manifest.json', 'icon-192.png', 'icon-512.png', 'maskable-192.png', 'maskable-512.png', 'apple-touch-icon.png', 'logo.webp'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'}))))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => (k.startsWith('pv-girls-home-') || k.startsWith('joyful-home-')) && k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || e.request.method !== 'GET') return;   // never touch API calls
  if (!u.pathname.startsWith(new URL('./', self.registration.scope).pathname)) return;
  e.respondWith(fetch(new Request(u.href, {cache: 'no-cache'})).then(r => { const copy = r.clone(); if (r.ok) caches.open(CACHE).then(c => c.put(u.href, copy)); return r; })
    .catch(() => caches.match(u.href).then(r => r || caches.match('index.html'))));
});

// notifications (Prem 10 Dec): show what sec-push sends; a tap opens (or brings back) the app
self.addEventListener('push', e => {
  let d = {}; try { d = e.data ? e.data.json() : {}; } catch (x) { d = {body: e.data ? e.data.text() : ''}; }
  e.waitUntil(self.registration.showNotification(d.title || 'PV Schools', {body: d.body || '', icon: 'icon-192.png', badge: 'icon-192.png', tag: d.tag || 'todo', renotify: true, data: {url: d.url || './'}}));
});
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const url = new URL((e.notification.data && e.notification.data.url) || './', self.registration.scope).href;
  e.waitUntil(clients.matchAll({type: 'window', includeUncontrolled: true}).then(L => {
    const c = L.find(x => x.url.startsWith(self.registration.scope));
    return c ? c.focus() : clients.openWindow(url);
  }));
});
