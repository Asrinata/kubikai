'use strict';
// Klik PWA: arayüz çevrimdışı da açılır. Sayfa: önce ağ, yoksa önbellek. Sürümlü (?v=N) css/js/font/logo: önce önbellek
// (yeni sürüm = yeni adres). API (/api, sunucu adresi) hiç önbelleğe girmez.
const KUTU = 'klik-kabuk-4';      // önbellek yapısı değişirse artır: eskisi silinir
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  for (const ad of await caches.keys()) if (ad !== KUTU) await caches.delete(ad);
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== 'GET' || u.origin !== location.origin || u.pathname.includes('/api/')) return;
  if (r.mode === 'navigate') {
    e.respondWith((async () => {
      try {
        const cevap = await fetch(r);
        if (cevap.ok) (await caches.open(KUTU)).put(new URL('./', location.href).href, cevap.clone());   // tek kabuk: ana sayfa
        return cevap;
      } catch { return (await caches.match(new URL('./', location.href).href)) || Response.error(); }
    })());
    return;
  }
  // yalnız sürümlü dosyalar ve logo/font: sürümsüz bir js (sw.js) önbellekte takılı kalmasın
  if (/\.(css|js|png|svg|ttf|woff2?)$/.test(u.pathname) && (/[?&]v=\d/.test(u.search) || /\/(logo|font)\//.test(u.pathname))) {
    e.respondWith((async () => {
      const kutu = await caches.open(KUTU), eski = await kutu.match(r);
      if (eski) return eski;
      let cevap;
      try { cevap = await fetch(r); }
      catch { return (await kutu.match(r, {ignoreSearch: true})) || Response.error(); }   // ağ koptu: eski sürüm de olur
      if (cevap.ok) {
        for (const k of await kutu.keys()) { const ku = new URL(k.url); if (ku.pathname === u.pathname && ku.search !== u.search) kutu.delete(k); }   // aynı dosyanın eski sürümü
        kutu.put(r, cevap.clone());
      }
      return cevap;
    })());
  }
});
