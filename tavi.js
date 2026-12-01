'use strict';
// Remi arayüzü: beyaz kenar çubuğu + menü, ortada büyük logo ve yazı kutusu, altında şablon galerisi;
// Slaytlar (```slides JSON -> slayt destesi) ve 3D Make (```model3d JSON -> tavi3d.js). app.js'in üstüne kurulur.
(() => {
  const kok = document.documentElement;
  if (kok.dataset.brand === 'kubik') return;          // eski Kübik arayüzü dokunulmadan kalır
  kok.classList.add('tavi');
  const $ = s => document.querySelector(s);
  const el = (etiket, sinif, yazi) => { const n = document.createElement(etiket); if (sinif) n.className = sinif; if (yazi != null) n.textContent = yazi; return n; };
  const ikon = yol => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${yol}</svg>`;
  const IKON = {
    yeni: ikon('<circle cx="12" cy="12" r="9"/><path d="M12 8v8M8 12h8"/>'),
    slayt: ikon('<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4"/>'),
    kup: ikon('<path d="M12 3 20 7.5v9L12 21l-8-4.5v-9z"/><path d="M12 12 20 7.5M12 12v9M12 12 4 7.5"/>'),
    video: ikon('<rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3"/>'),
    ara: ikon('<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>'),
    kod: ikon('<path d="m8 8-4 4 4 4M16 8l4 4-4 4M13.5 5l-3 14"/>'),
    kapat: ikon('<path d="M6 6l12 12M18 6 6 18"/>'),
  };

  /* --------------------------------------------------------- araç seçimi */
  const ARAC = {
    slides: {ad: 'Slaytlar', ikon: IKON.slayt, ipucu: 'Fikrini çarpıcı slaytlara dönüştür…'},
    model3d: {ad: '3D Make', ikon: IKON.kup, ipucu: '3D yazıcıda basılacak bir şey tarif et…'},
    video: {ad: 'Video', ikon: IKON.video, ipucu: 'Videosunu görmek istediğin sahneyi anlat…'},
  };
  let arac = '';
  window.taviTool = () => arac;
  const cip = el('span', 'tv-cip'); cip.hidden = true;
  function aracSec(a) {
    arac = ARAC[a] ? a : '';
    cip.hidden = !arac;
    if (arac) {
      cip.innerHTML = ARAC[arac].ikon + '<b></b><button type="button" aria-label="Aracı kaldır">' + IKON.kapat + '</button>';
      cip.querySelector('b').textContent = ARAC[arac].ad;
      cip.querySelector('button').onclick = () => aracSec('');
    }
    const kutu = $('#prompt');
    if (kutu) kutu.placeholder = arac ? ARAC[arac].ipucu : 'Remi’ye bir şey sor…';
    document.querySelectorAll('.tv-nav [data-arac]').forEach(b => b.classList.toggle('secili', b.dataset.arac === arac));
  }

  /* --------------------------------------------------------- kenar çubuğu */
  const nav = el('nav', 'tv-nav');
  const MENU = [
    {arac: 'slides', ad: 'Slaytlar', ikon: IKON.slayt},
    {arac: 'model3d', ad: '3D Make', ikon: IKON.kup, rozet: 'Yeni'},
    {arac: 'video', ad: 'Video', ikon: IKON.video, rozet: 'Yeni'},
    {is: 'arastirma', ad: 'Derin Araştırma', ikon: IKON.ara},
    {is: 'kod', ad: 'Code', ikon: IKON.kod},
  ];
  MENU.forEach(m => {
    const b = el('button', 'tv-nav-oge'); b.type = 'button';
    b.innerHTML = m.ikon + '<span></span>' + (m.rozet ? '<em></em>' : '');
    b.querySelector('span').textContent = m.ad;
    if (m.rozet) b.querySelector('em').textContent = m.rozet;
    if (m.arac) b.dataset.arac = m.arac;
    b.onclick = () => {
      if (m.is === 'kod') return document.querySelector('[data-mode=code]')?.click();
      yeniSohbet();
      if (m.arac) { aracSec(m.arac); galeriSekme(m.arac); }
      if (m.is === 'arastirma') { aracSec(''); arastirmaAc(); galeriSekme('arastirma'); }
      $('#prompt')?.focus();
      document.querySelector('.sidebar')?.classList.remove('open');
    };
    nav.append(b);
  });
  const yeni = $('#newChat');
  if (yeni) {
    yeni.innerHTML = IKON.yeni + '<span data-i18n="new_chat">Yeni sohbet</span><kbd>Ctrl K</kbd>';
    yeni.after(nav);
  }
  function yeniSohbet() { if (typeof job !== 'undefined' && job) return; if (typeof current !== 'undefined' && current) yeni?.click(); }
  function arastirmaAc() {
    const s = $('#searchEffort'); if (!s) return;
    const derin = [...s.options].find(o => o.value === 'deepsearch' && !o.disabled);
    s.value = derin ? 'deepsearch' : 'deep'; s.dispatchEvent(new Event('change'));
  }
  addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); aracSec(''); yeni?.click(); }
  });

  /* --------------------------------------------------------- ana sayfa */
  function ana() {
    const w = $('#messages .welcome'); if (!w) return;
    const kod = typeof mode !== 'undefined' && mode === 'code';
    w.replaceChildren();
    const logo = el('div', 'tv-logo'); logo.append(el('span', '', 'rem'), el('span', 'tv-i', 'ı'));
    if (kod) logo.append(el('sup', '', 'CODE'));
    w.append(logo);
  }
  if (typeof window.welcome === 'function') {
    const eski = window.welcome;
    window.welcome = function () { eski.apply(this, arguments); ana(); bosMu(); };
  }
  const bosMu = () => document.body.classList.toggle('tv-bos', !!$('#messages .welcome'));
  const mesajlar = $('#messages');
  if (mesajlar) new MutationObserver(bosMu).observe(mesajlar, {childList: true});
  ana(); bosMu();

  /* --------------------------------------------------------- şablon galerisi */
  const GALERI = {
    onerilen: {ad: 'Önerilen', kartlar: [
      {b: 'Bir fikri projeye dönüştür', a: 'İlk adımdan birlikte başlayalım', p: 'Bir fikri projeye dönüştürmek için nereden başlamalıyım?'},
      {b: 'Haftalık plan', a: 'Dağınık işleri sıraya koy', p: 'Bu haftaki işlerimi önceliklerine göre gün gün planla: '},
      {b: 'Bir konuyu öğren', a: 'Zor kısımları basitleştir', p: 'Bana yeni bir konuyu basit örneklerle anlat: '},
      {b: 'Metnimi düzelt', a: 'Daha net ve doğal yaz', p: 'Yazdığım metni daha net ve doğal hâle getir:\n'},
    ]},
    slides: {ad: 'Slaytlar', arac: 'slides', kartlar: [
      {b: 'Sade Beyaz', tema: 'beyaz', p: 'Sade beyaz temayla 8 slaytlık bir sunum hazırla: '},
      {b: 'Gece', tema: 'gece', p: 'Gece temasıyla (koyu) 8 slaytlık bir sunum hazırla: '},
      {b: 'Pastel', tema: 'pastel', p: 'Pastel temayla 8 slaytlık bir sunum hazırla: '},
      {b: 'Kağıt', tema: 'kagit', p: 'Kağıt temasıyla 8 slaytlık bir sunum hazırla: '},
    ]},
    video: {ad: 'Video', arac: 'video', kartlar: [
      {b: 'Doğa', a: 'Gün batımında dalgalar', p: 'Gün batımında kayalara vuran dalgaların kısa videosunu üret.'},
      {b: 'Hayvan', a: 'Kelebek kovalayan kedi', p: 'Bahçede kelebek kovalayan yavru bir kedinin kısa videosunu üret.'},
      {b: 'Şehir', a: 'Yağmurlu gece sokağı', p: 'Neon ışıklı, yağmurlu bir gece sokağında yavaş kamera hareketiyle kısa bir video üret.'},
      {b: 'Ürün', a: 'Dönen bir kahve fincanı', p: 'Beyaz zeminde yavaşça dönen bir kahve fincanının kısa ürün videosunu üret.'},
    ]},
    arastirma: {ad: 'Araştırma', is: 'arastirma', kartlar: [
      {b: 'Güncel durum raporu', a: 'Kaynaklı, maddeli özet', p: 'Bu konunun güncel durumunu kaynaklarıyla araştır ve özetle: '},
      {b: 'Karşılaştırma', a: 'Artı / eksi tablosu', p: 'Şu seçenekleri araştırıp artı ve eksileriyle karşılaştır: '},
      {b: 'Nasıl yapılır', a: 'Adım adım, kaynaklı', p: 'Şunun nasıl yapıldığını araştırıp adım adım anlat: '},
    ]},
  };
  const galeri = el('section', 'tv-galeri');
  const sekmeler = el('div', 'tv-sekmeler'), kartlar = el('div', 'tv-kartlar');
  galeri.append(sekmeler, kartlar);
  Object.entries(GALERI).forEach(([anahtar, g]) => {
    const b = el('button', 'tv-sekme', g.ad); b.type = 'button'; b.dataset.sekme = anahtar;
    b.onclick = () => galeriSekme(anahtar); sekmeler.append(b);
  });
  function galeriSekme(anahtar) {
    const g = GALERI[anahtar] || GALERI.onerilen;
    sekmeler.querySelectorAll('.tv-sekme').forEach(b => b.classList.toggle('secili', b.dataset.sekme === (GALERI[anahtar] ? anahtar : 'onerilen')));
    kartlar.replaceChildren();
    kartlar.dataset.tur = anahtar;
    g.kartlar.forEach(k => {
      const kart = el('button', 'tv-kart'); kart.type = 'button';
      if (k.tema) { const on = el('div', 'tv-on tema-' + k.tema); on.append(el('b', '', k.b), el('i'), el('i')); kart.append(on); }
      kart.append(el('strong', '', k.b));
      if (k.a) kart.append(el('small', '', k.a));
      kart.onclick = () => {
        aracSec(g.arac || '');
        if (g.is === 'arastirma') arastirmaAc();
        const kutu = $('#prompt'); kutu.value = k.p; kutu.focus(); kutu.setSelectionRange(kutu.value.length, kutu.value.length);
        kutu.dispatchEvent(new Event('input'));
      };
      kartlar.append(kart);
    });
  }
  const form = $('#chatForm');
  if (form) {
    form.after(galeri);
    form.querySelector('.composer-topline')?.prepend(cip);
  }
  galeriSekme('onerilen');
  aracSec('');

  /* --------------------------------------------------------- 3D */
  const hazir3d = f => window.tavi3d ? f(window.tavi3d) : addEventListener('tavi3d-hazir', () => f(window.tavi3d), {once: true});

  function json(kod) {
    try { return JSON.parse(kod); } catch { /* küçük modeller sondaki virgülü unutmuyor ama fazla koyuyor */ }
    try { return JSON.parse(kod.replace(/,\s*([}\]])/g, '$1')); } catch { return null; }
  }

  function model(veri) {
    if (!veri || !Array.isArray(veri.parts) || !veri.parts.length) return null;
    const kutu = el('div', 'tv-model'), alan = el('div', 'tv-3d'), alt = el('div', 'tv-alt');
    const bilgi = el('span', 'tv-bilgi', (veri.name || '3D model') + ' · ' + Math.min(veri.parts.length, 60) + ' parça');
    const don = el('button', 'tv-dugme', 'Döndürmeyi durdur'), stl = el('button', 'tv-dugme koyu', 'STL indir');
    don.type = stl.type = 'button';
    alt.append(bilgi, el('span', 'tv-bosluk'), don, stl);
    kutu.append(alan, alt);
    let sahne = null, donuyor = true;
    hazir3d(t => {
      requestAnimationFrame(() => {
        try { sahne = t.goster(alan, veri); bilgi.textContent += ' · ' + sahne.olcu.join(' × ') + ' mm'; }
        catch { alan.textContent = '3D görünüm açılamadı (tarayıcı WebGL desteklemiyor olabilir).'; }
      });
    });
    alan.addEventListener('tavi3d-durdu', () => { donuyor = false; don.textContent = 'Döndür'; });
    don.onclick = () => { donuyor = !donuyor; sahne?.donder(donuyor); don.textContent = donuyor ? 'Döndürmeyi durdur' : 'Döndür'; };
    stl.onclick = () => sahne?.stl(veri.name);
    return kutu;
  }

  /* --------------------------------------------------------- yapay zekâ 3D (```uret3d -> Pi'de Z-Image + TripoSR) */
  const ADIM_AD = {sirada: 'Sırada bekliyor', bellek_bekleniyor: 'Sunucuda bellek boşalması bekleniyor', gorsel: 'Görsel çiziliyor (1/2)',
    video: 'Video kareleri üretiliyor',
    yukleniyor: '3D modeli hazırlanıyor (2/2)', arka_plan: 'Arka plan ayıklanıyor (2/2)', model: '3D şekil çıkarılıyor (2/2)',
    mesh: 'Yüzey oluşturuluyor (2/2)', kaydet: 'Kaydediliyor', sogutma: 'Pi soğuyor, sonra devam edecek'};
  const sakla = {
    al: k => { try { return localStorage.getItem(k); } catch { return null; } },
    yaz: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* gizli sekme */ } },
  };
  async function api3d(yol, secenek = {}) {
    const r = await kubikTransport.fetch('/api/uret3d' + yol, {...secenek,
      headers: {'X-Kubik-Request': '1', ...(secenek.body ? {'Content-Type': 'application/json'} : {})}});
    if (!r.ok) { let m = ''; try { m = (await r.json()).detail; } catch { /* düz metin */ } throw new Error(m || 'HTTP ' + r.status); }
    return r;
  }
  function uretKarti(veri, tur = '3d') {
    const istem = String(veri?.prompt || '').trim().slice(0, 400);
    if (!istem) return null;
    const video = tur === 'video', ad = video ? 'Video' : '3D';
    const kutu = el('div', 'tv-model tv-uret'), alan = el('div', 'tv-3d'), alt = el('div', 'tv-alt');
    const bilgi = el('span', 'tv-bilgi', `Yapay zekâ ${ad} · ` + istem);
    const iptal = el('button', 'tv-dugme', 'İptal'), dugme = el('button', 'tv-dugme koyu', `${ad} üret`);
    iptal.type = dugme.type = 'button'; iptal.hidden = true;
    const durum = el('div', 'tv-uret-durum');
    durum.append(el('b', '', video ? 'Kısa video (~1 sn, sessiz)' : 'Gerçekçi 3D model'),
      el('span', '', video ? 'Sunucuda uzun sürebilir (yaklaşık bir saat). Sayfayı kapatsan da devam eder.'
        : 'Önce görsel çizilir, sonra 3D’ye çevrilir. Sunucuda yaklaşık 10–20 dakika sürer; sayfayı kapatsan da devam eder.'));
    alan.append(durum); alt.append(bilgi, el('span', 'tv-bosluk'), iptal, dugme); kutu.append(alan, alt);
    const anahtar = `remi.uret.${tur}.` + istem;
    let kimlik = sakla.al(anahtar), sahne = null, saat = null;
    const kurulu = typeof siteStatus !== 'undefined' && siteStatus ? siteStatus[video ? 'video_ready' : 'uret3d_ready'] : undefined;
    if (kurulu === false && !kimlik) {
      dugme.disabled = true; durum.lastChild.textContent = `Yapay zekâ ${ad} üretimi bu sunucuda henüz kurulu değil.`;
    }
    const yazDurum = (b, a) => { durum.firstChild.textContent = b; durum.lastChild.textContent = a || ''; };
    async function bitir() {
      try {
        iptal.hidden = true;
        if (video) {
          const url = URL.createObjectURL(await (await api3d(`/${kimlik}/video.webm`)).blob());
          const v = Object.assign(document.createElement('video'), {src: url, controls: true, loop: true, muted: true, autoplay: true, playsInline: true});
          v.className = 'tv-video'; alan.replaceChildren(v);
          dugme.textContent = 'İndir'; dugme.disabled = false;
          dugme.onclick = () => { const a = Object.assign(document.createElement('a'), {href: url, download: 'remi-video.webm'}); document.body.append(a); a.click(); a.remove(); };
          return;
        }
        const tampon = await (await api3d(`/${kimlik}/model.glb`)).arrayBuffer();
        alan.replaceChildren();
        await new Promise(r => hazir3d(() => r()));
        sahne = await window.tavi3d.gosterGlb(alan, tampon);
        bilgi.textContent += ' · ' + sahne.olcu.join(' × ') + ' mm';
        dugme.textContent = 'STL indir'; dugme.disabled = false; dugme.onclick = () => sahne.stl(istem.slice(0, 40));
      } catch (e) { yazDurum(`${ad} açılamadı`, e.message); }
    }
    async function izle() {
      clearTimeout(saat);
      let d;
      try { d = await (await api3d('/' + kimlik)).json(); }
      catch (e) { if (/404/.test(e.message) || /bulunamadı/.test(e.message)) { sakla.yaz(anahtar, null); kimlik = null; dugme.disabled = false; dugme.textContent = `${ad} üret`; yazDurum('Gerçekçi 3D model', 'Önceki üretim artık sunucuda yok (7 gün sonra silinir).'); return; }
        saat = setTimeout(izle, 15000); return; }
      if (d.durum === 'bitti') return bitir();
      if (d.durum === 'hata' || d.durum === 'iptal') {
        sakla.yaz(anahtar, null); kimlik = null; iptal.hidden = true; dugme.disabled = false; dugme.textContent = 'Tekrar dene';
        return yazDurum(d.durum === 'iptal' ? 'İptal edildi' : 'Üretilemedi', d.hata);
      }
      dugme.disabled = true; dugme.textContent = 'Üretiliyor…'; iptal.hidden = false;
      const dk = Math.floor(d.gecen / 60), sn = d.gecen % 60;
      yazDurum(ADIM_AD[d.adim] || d.adim, d.sira ? `Kuyrukta ${d.sira}. sıradasın.` : d.gecen ? `Geçen süre ${dk} dk ${sn} sn` : '');
      if (d.gorsel && !alan.querySelector('img')) {
        try { const img = new Image(); img.alt = 'Üretilen görsel'; img.className = 'tv-uret-on';
          img.src = URL.createObjectURL(await (await api3d(`/${kimlik}/gorsel.png`)).blob()); alan.prepend(img); } catch { /* sonra tekrar */ }
      }
      saat = setTimeout(izle, 5000);
    }
    dugme.onclick = async () => {
      dugme.disabled = true;
      try {
        const d = await (await api3d('', {method: 'POST', body: JSON.stringify({istem, tur})})).json();
        kimlik = d.id; sakla.yaz(anahtar, kimlik); izle();
      } catch (e) { dugme.disabled = false; yazDurum('Başlatılamadı', e.message); }
    };
    iptal.onclick = async () => { if (!kimlik) return; try { await api3d(`/${kimlik}/iptal`, {method: 'POST'}); } catch { /* yine de yenile */ } izle(); };
    if (kimlik) izle();
    return kutu;
  }

  /* --------------------------------------------------------- slaytlar */
  const TEMALAR = ['beyaz', 'gece', 'pastel', 'kagit'];
  function slaytNode(s, i, toplam) {
    const n = el('div', 'tv-slayt' + (i === 0 ? ' kapak' : ''));
    n.append(el('h2', '', String(s?.title || '')));
    const maddeler = (Array.isArray(s?.bullets) ? s.bullets : []).slice(0, 7).map(String).filter(Boolean);
    if (maddeler.length) {
      if (i === 0) n.append(el('p', '', maddeler.join(' · ')));
      else { const ul = el('ul'); maddeler.forEach(m => ul.append(el('li', '', m))); n.append(ul); }
    }
    n.append(el('span', 'tv-no', `${i + 1} / ${toplam}`));
    return n;
  }
  function deste(veri) {
    const liste = Array.isArray(veri?.slides) ? veri.slides.slice(0, 30) : [];
    if (!liste.length) return null;
    const tema = TEMALAR.includes(veri.theme) ? veri.theme : 'beyaz';
    const kutu = el('div', 'tv-deste tema-' + tema), sahne = el('div', 'tv-sahne'), alt = el('div', 'tv-alt'), seritler = el('div', 'tv-serit');
    const geri = el('button', 'tv-dugme', '‹'), ileri = el('button', 'tv-dugme', '›'), sayac = el('span', 'tv-bilgi');
    const sunum = el('button', 'tv-dugme', 'Sunum'), pdf = el('button', 'tv-dugme koyu', 'PDF');
    [geri, ileri, sunum, pdf].forEach(b => { b.type = 'button'; });
    geri.setAttribute('aria-label', 'Önceki slayt'); ileri.setAttribute('aria-label', 'Sonraki slayt');
    alt.append(geri, sayac, ileri, el('span', 'tv-bosluk'), sunum, pdf);
    let i = 0;
    const goster = n => {
      i = Math.max(0, Math.min(liste.length - 1, n));
      sahne.replaceChildren(slaytNode(liste[i], i, liste.length));
      sayac.textContent = `${veri.title ? veri.title + ' · ' : ''}${i + 1} / ${liste.length}`;
      seritler.querySelectorAll('button').forEach((b, j) => b.classList.toggle('secili', j === i));
      const not = liste[i]?.note; sahne.title = not ? 'Not: ' + not : '';
    };
    liste.forEach((s, j) => {
      const b = el('button', 'tv-kucuk'); b.type = 'button'; b.append(slaytNode(s, j, liste.length));
      b.setAttribute('aria-label', `Slayt ${j + 1}`); b.onclick = () => goster(j); seritler.append(b);
    });
    geri.onclick = () => goster(i - 1); ileri.onclick = () => goster(i + 1);
    sahne.tabIndex = 0;
    sahne.addEventListener('keydown', e => {
      if (['ArrowRight', 'PageDown', ' '].includes(e.key)) { e.preventDefault(); goster(i + 1); }
      if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); goster(i - 1); }
    });
    sahne.onclick = () => { if (document.fullscreenElement === sahne) goster(i + 1); };
    sunum.onclick = () => { sahne.requestFullscreen?.().then(() => sahne.focus()).catch(() => {}); };
    pdf.onclick = () => yazdir(liste, tema);
    kutu.append(sahne, alt, seritler);
    goster(0);
    return kutu;
  }
  function yazdir(liste, tema) {
    const baski = el('div', 'tv-baski tema-' + tema);
    liste.forEach((s, j) => baski.append(slaytNode(s, j, liste.length)));
    document.body.append(baski); document.body.classList.add('tv-yazdir');
    const bitir = () => { baski.remove(); document.body.classList.remove('tv-yazdir'); };
    addEventListener('afterprint', bitir, {once: true});
    setTimeout(() => print(), 50);
  }

  // app.js addMessage bu kancayı çağırır; null dönerse normal kod bloğu çizilir
  window.taviCiz = (dil, kod) => {
    if (dil === 'slides') return deste(json(kod));
    if (dil === 'model3d') return model(json(kod));
    if (dil === 'uret3d') return uretKarti(json(kod), '3d');
    if (dil === 'video') return uretKarti(json(kod), 'video');
    return null;
  };
})();
