// PRs One app shell cache. Data (Supabase) is never cached.
const CACHE = 'prs-one-v46';
const SHELL = ['./', 'index.html', 'manifest.json', 'prs-192.png', 'prs-512.png', 'prs-maskable-192.png', 'prs-maskable-512.png', 'apple-touch-icon.png', 'logo-full.png', 'icon-pvbg.png', 'icon-pvbg-gold.png', 'icon-joyful-home.png', 'icon-pv-schools.png', 'icon-prs-account.png', 'icon-staff.png', 'icon-head-office.png', 'icon-social-workers.png', 'icon-medical-camps.png', 'icon-higher-education.png', 'icon-nyss.png', 'icon-pv-family.png', 'icon-pmn.png', 'icon-finance.png', 'icon-tirupati-office.png', 'joyful-home-logo.webp', 'pv-schools-logo.webp'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL.map(u => new Request(u, {cache: 'reload'}))))); self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('prs-one-') && k !== CACHE).map(k => caches.delete(k))))); self.clients.claim(); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (u.origin !== location.origin || e.request.method !== 'GET') return;   // never touch API calls
  if (!u.pathname.startsWith(new URL('./', self.registration.scope).pathname)) return;   // PVBG's pages are PVBG's business
  e.respondWith(fetch(new Request(u.href, {cache: 'no-cache'})).then(r => { const copy = r.clone(); if (r.ok) caches.open(CACHE).then(c => c.put(u.href, copy)); return r; })
    .catch(() => caches.match(u.href).then(r => r || caches.match('index.html'))));
});
