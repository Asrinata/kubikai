'use strict';
// Ana ekrana eklenebilir Klik: service worker kaydı + bağlantı yokken üstte uyarı.
(() => {
  if ('serviceWorker' in navigator && location.protocol !== 'file:') {
    // Pi'de dosyalar /static/ altında ama sw kökten sunulur (kapsam tüm site olsun); GitHub Pages'te her şey aynı klasörde
    const kok = document.querySelector('script[src^="/static/"]') ? '/sw.js' : 'sw.js';
    addEventListener('load', () => navigator.serviceWorker.register(kok).catch(() => {}));
  }
  const bant = Object.assign(document.createElement('div'), {className: 'notice cevrimdisi', hidden: true});
  bant.setAttribute('role', 'status');
  let sunucuYok = false;
  // internet var ama sunucu (Pi/tünel) kapalıysa da göster: 30 sn'de bir /api/status yoklanır, ponytail: sabit aralık
  async function yokla() {
    try { sunucuYok = (await kubikTransport.fetch('/api/status', {cache: 'no-store'})).status >= 500; }   // tünel kapalı: 502/530
    catch (e) { sunucuYok = e instanceof TypeError; }                                             // ağ hatası (Pi adresi yoksa değil)
    yaz();
  }
  const yaz = () => {
    bant.textContent = document.documentElement.lang === 'en' ? 'No connection · the server cannot be reached. Your chats will come back when you are online.'
      : 'Bağlantı yok · sunucuya ulaşılamıyor. İnternet gelince sohbetlerin geri gelir.';
    bant.hidden = navigator.onLine && !sunucuYok;
  };
  addEventListener('online', yaz); addEventListener('offline', yaz);
  addEventListener('DOMContentLoaded', () => { document.body.prepend(bant); yaz(); if (window.kubikTransport) { yokla(); setInterval(yokla, 30000); } });
})();
