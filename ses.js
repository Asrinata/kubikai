'use strict';
// Klik Voice: gönder düğmesinin altında mikrofon (sesli mod) ve hoparlör (cevapları sesli oku).
// Ses tarayıcıda 16 kHz mono WAV'a çevrilip /api/ses/stt'ye gider (whisper + tık algılama); cevap /api/ses/tts (Piper) ile okunur.
(() => {
  const $ = s => document.querySelector(s);
  const send = $('#send'), form = $('#chatForm');
  if (!send || !form) return;
  const METIN = {
    tr: {mod: 'Klik Voice', oku: 'Cevapları sesli oku', dinliyor: 'Dinliyorum…', ipucu: 'Bitirince logoya dokun', yaziyor: 'Yazıya döküyorum…',
         dusunuyor: 'Klik düşünüyor…', konusuyor: 'Konuşuyor · susturmak için dokun', duymadi: 'Bir şey duyamadım, tekrar dinliyorum.',
         izin: 'Mikrofon izni gerekiyor.', kapat: 'Kapat', mesgul: 'Önce devam eden yanıt bitsin.',
         gonder: 'Bitir ve gönder', sustur: 'Sustur', tekrar: 'Tekrar dinle', bitir: 'Sesli modu kapat', erkek: 'Erkek', kadin: 'Kadın', sesSec: 'Klik’in sesi', olay: 'Ses algılama', olayIp: 'Tık, alkış, kapı gibi sesleri de yazıya ekler'},
    en: {mod: 'Klik Voice', oku: 'Read replies aloud', dinliyor: 'Listening…', ipucu: 'Tap the logo when you finish', yaziyor: 'Transcribing…',
         dusunuyor: 'Klik is thinking…', konusuyor: 'Speaking · tap to stop', duymadi: 'I heard nothing, listening again.',
         izin: 'Microphone permission is needed.', kapat: 'Close', mesgul: 'Wait for the current reply to finish.',
         gonder: 'Finish and send', sustur: 'Stop speaking', tekrar: 'Listen again', bitir: 'Close voice mode', erkek: 'Male', kadin: 'Female', sesSec: 'Klik’s voice', olay: 'Sound detection', olayIp: 'Also writes sounds like clicks, claps and doors'}};
  const en = () => document.documentElement.lang === 'en';
  const tx = k => METIN[en() ? 'en' : 'tr'][k];
  const sakla = (k, v) => { try { v === undefined ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* gizli sekme */ } };
  const oku = k => { try { return localStorage.getItem(k); } catch { return null; } };
  const el = (tag, cls, attrs = {}) => Object.assign(document.createElement(tag), {className: cls}, attrs);

  // --- düğmeler: gönderin altında ---
  const yigin = el('div', 'gonder-yigin'), araclar = el('div', 'ses-araclar');
  const modDugme = el('button', 'ses-dugme', {id: 'sesMod', type: 'button'});
  const okuDugme = el('button', 'ses-dugme', {id: 'sesOku', type: 'button'});
  send.before(yigin); yigin.append(send, araclar); araclar.append(modDugme, okuDugme);
  okuDugme.setAttribute('aria-pressed', oku('klik.sesOku') === '1');
  function etiketle() {
    modDugme.title = modDugme.ariaLabel = tx('mod'); okuDugme.title = okuDugme.ariaLabel = tx('oku');
  }
  etiketle(); new MutationObserver(etiketle).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  okuDugme.onclick = () => {
    const acik = okuDugme.getAttribute('aria-pressed') !== 'true';
    okuDugme.setAttribute('aria-pressed', acik); sakla('klik.sesOku', acik ? '1' : undefined);
    if (!acik) sustur();
  };

  // --- sesli mod katmanı ---
  const kat = el('div', 'klik-voice', {hidden: true}); kat.setAttribute('role', 'dialog'); kat.setAttribute('aria-modal', 'true');
  const ust = el('div', 'kv-ust'), rozet = el('span', 'kv-rozet', {textContent: 'Klik Voice'});
  const kapat = el('button', 'kv-kapat', {type: 'button', textContent: '×'});
  const sahne = el('canvas', 'kv-sahne'); sahne.tabIndex = 0; sahne.setAttribute('role', 'button');
  const durumYazi = el('p', 'kv-durum'), yazi = el('p', 'kv-yazi'), cevapYazi = el('p', 'kv-cevap');
  const alt = el('div', 'kv-alt');
  const susDugme = el('button', 'kv-tus', {type: 'button'}), bitirDugme = el('button', 'kv-tus kv-bitir', {type: 'button'});
  // ses seçimi (Erkek/Kadın): yalnız sunucuda iki ses de kuruluysa görünür
  const sesSecim = el('div', 'kv-ses', {hidden: true}); sesSecim.setAttribute('role', 'radiogroup');
  let secilenSes = oku('klik.ses') === 'kadin' ? 'kadin' : 'erkek';
  function sesDugmeleri(liste) {
    if (!liste.includes(secilenSes)) secilenSes = liste[0] || 'erkek';
    sesSecim.hidden = liste.length < 2; sesSecim.ariaLabel = tx('sesSec');
    sesSecim.replaceChildren(...liste.map(ad => {
      const b = el('button', '', {type: 'button', textContent: tx(ad)}); b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', ad === secilenSes);
      b.onclick = () => { secilenSes = ad; sakla('klik.ses', ad); sesDugmeleri(liste); };
      return b;
    }));
  }
  const sesleriAl = () => kubikTransport.fetch('/api/ses/sesler').then(r => r.ok ? r.json() : null).then(v => v && sesDugmeleri(v.sesler)).catch(() => {});
  // ses algılama (tık/alkış/kapı): varsayılan kapalı; açıkken mikrofon filtreleri kapanır ki tık sesleri silinmesin
  const olayDugme = el('button', 'kv-olay', {type: 'button'});
  let olayAcik = oku('klik.olay') === '1';
  function olayYaz() { olayDugme.textContent = tx('olay'); olayDugme.title = tx('olayIp'); olayDugme.setAttribute('aria-pressed', olayAcik); }
  olayDugme.onclick = () => { olayAcik = !olayAcik; sakla('klik.olay', olayAcik ? '1' : '0'); olayYaz(); };
  olayYaz(); new MutationObserver(olayYaz).observe(document.documentElement, {attributes: true, attributeFilter: ['lang']});
  ust.append(rozet, sesSecim, olayDugme, kapat); alt.append(susDugme, bitirDugme);
  kat.append(ust, sahne, durumYazi, yazi, cevapYazi, alt); document.body.append(kat);
  const ciz = sahne.getContext('2d');

  let ctx, analiz, mikrofon, isleyici, parcalar = [], durum = 'kapali', calan = null, sira = 0, seviye = 0, acilis = 0;
  const duzey = new Uint8Array(128);

  function durumYap(d, mesaj) {
    durum = d; kat.dataset.durum = d;
    durumYazi.textContent = mesaj ?? {dinliyor: tx('dinliyor'), yaziyor: tx('yaziyor'), dusunuyor: tx('dusunuyor'), konusuyor: tx('konusuyor')}[d] ?? '';
    sahne.ariaLabel = d === 'dinliyor' ? tx('ipucu') : d === 'konusuyor' ? tx('konusuyor') : tx('mod');
    susDugme.ariaLabel = susDugme.title = d === 'dinliyor' ? tx('gonder') : d === 'konusuyor' ? tx('sustur') : tx('tekrar');
    susDugme.dataset.ikon = d === 'dinliyor' ? 'gonder' : d === 'konusuyor' ? 'sustur' : 'mikrofon';
    if (d === 'konusuyor') kulakAc(); else kulakKapat();
  }
  // araya girme: konuşurken mikrofon yankı engeli AÇIK dinler (dinlerken kapalı, tık sesleri kaybolmasın).
  // ponytail: enerji eşiği + yankı tabanı; yanlış tetiklerse silero VAD'a geçilir. KULAK_ESIK ortama göre ayarlanır.
  const KULAK_ESIK = .02, KULAK_KARE = 6;                          // ~6 x 43 ms = 0.25 sn sürekli ses
  let kulak = null;
  async function kulakAc() {
    if (kulak || kat.hidden) return;
    kulak = {};
    const benim = kulak;
    try {
      benim.akis = await navigator.mediaDevices.getUserMedia({audio: {echoCancellation: true, noiseSuppression: true, autoGainControl: false}});
    } catch { return; }
    if (kulak !== benim || durum !== 'konusuyor') { benim.akis.getTracks().forEach(t => t.stop()); return; }
    const kaynak = ctx.createMediaStreamSource(benim.akis);
    benim.isleyici = ctx.createScriptProcessor(2048, 1, 1);
    const bas = performance.now(); let taban = 0, ust = 0;
    benim.isleyici.onaudioprocess = e => {
      const x = e.inputBuffer.getChannelData(0); let t = 0; for (const v of x) t += v * v;
      const rms = Math.sqrt(t / x.length);
      if (performance.now() - bas < 500) { taban = Math.max(taban, rms); return; }    // hoparlörden sızan yankı düzeyi
      if (rms > Math.max(KULAK_ESIK, taban * 3)) { if (++ust >= KULAK_KARE) { kulakKapat(); sustur(); dinle(); } }
      else { ust = 0; taban = taban * .98 + rms * .02; }
    };
    kaynak.connect(benim.isleyici); benim.isleyici.connect(ctx.destination);
  }
  function kulakKapat() {
    if (!kulak) return;
    if (kulak.isleyici) { kulak.isleyici.onaudioprocess = null; kulak.isleyici.disconnect(); }
    kulak.akis?.getTracks().forEach(t => t.stop()); kulak = null;
  }
  async function sesBaglami() {
    ctx ||= new AudioContext();
    if (ctx.state !== 'running') await ctx.resume();
    if (!analiz) { analiz = ctx.createAnalyser(); analiz.fftSize = 256; analiz.smoothingTimeConstant = .7; }
    return ctx;
  }

  // logo: imleç (klik-dusun.svg ile aynı köşeler) açılışta halkaya dönüşür; halka sesle dalgalanır
  const N = 160, IMLEC = [[36, 22], [76, 66], [55, 60], [37, 80]];
  const imlec = (() => {
    const kenar = IMLEC.map((a, i) => { const b = IMLEC[(i + 1) % 4]; return [a, b, Math.hypot(b[0] - a[0], b[1] - a[1])]; });
    const cevre = kenar.reduce((t, k) => t + k[2], 0), out = [];
    for (let i = 0; i < N; i++) {
      let d = i / N * cevre, j = 0;
      while (d > kenar[j][2]) d -= kenar[j++][2];
      const [a, b, l] = kenar[j]; out.push([a[0] + (b[0] - a[0]) * d / l - 50, a[1] + (b[1] - a[1]) * d / l - 50]);
    }
    return out;
  })();
  const bas0 = Math.atan2(IMLEC[0][1] - 50, IMLEC[0][0] - 50);
  const yumusak = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
  const maxPlan = () => document.documentElement.dataset.plan === 'max';

  function boya(w) {
    if (!maxPlan()) return '#f1f1f3';
    const g = ciz.createLinearGradient(-w / 2, 0, w / 2, 0);
    g.addColorStop(0, '#c46bff'); g.addColorStop(.5, '#6b5cff'); g.addColorStop(1, '#18d2ff'); return g;
  }
  function kare(zaman) {
    if (kat.hidden) return;
    const oran = devicePixelRatio || 1, W = sahne.clientWidth, H = sahne.clientHeight;
    if (sahne.width !== Math.round(W * oran) || sahne.height !== Math.round(H * oran)) { sahne.width = Math.round(W * oran); sahne.height = Math.round(H * oran); }
    ciz.setTransform(oran, 0, 0, oran, 0, 0); ciz.clearRect(0, 0, W, H);
    const canli = (durum === 'dinliyor' || durum === 'konusuyor') && analiz;
    if (canli) analiz.getByteFrequencyData(duzey);
    const bant = (a, b) => { if (!canli) return 0; let t = 0; for (let i = a; i < b; i++) t += duzey[i]; return t / (b - a) / 255; };
    seviye = seviye * .8 + Math.min(1, (bant(1, 6) * .4 + bant(6, 24) * .45 + bant(24, 64) * .15) * 1.6) * .2;
    const t = zaman / 1000, morf = yumusak(Math.max(0, Math.min(1, (zaman - acilis) / 900)));
    const R = Math.min(W * .22, H * .2), cx = W / 2, cy = H * .4, olcek = R / 26;
    const dusun = durum === 'dusunuyor' || durum === 'yaziyor';

    // halka (açılışta imleçten dönüşür)
    ciz.save(); ciz.translate(cx, cy);
    ciz.lineWidth = Math.max(3, R * .12); ciz.lineJoin = ciz.lineCap = 'round';
    ciz.strokeStyle = boya(R * 2);
    ciz.shadowColor = maxPlan() ? 'rgba(107,92,255,.55)' : 'rgba(255,255,255,.25)';
    ciz.shadowBlur = 16 + seviye * 60;
    ciz.beginPath();
    if (dusun && morf === 1) {                                     // düşünürken halka dönen bir yaya dönüşür
      ciz.arc(0, 0, R, t * 4.2, t * 4.2 + Math.PI * (1.1 + .5 * Math.sin(t * 2.6)));
    } else {
      for (let i = 0; i <= N; i++) {
        const k = i % N, a = bas0 + k / N * Math.PI * 2;
        const dalgalan = seviye * (.16 * Math.sin(3 * a + t * 2.1) + .1 * Math.sin(5 * a - t * 3.3) + .06 * Math.sin(8 * a + t * 5));
        const nefes = durum === 'bekliyor' || durum === 'hata' ? .03 * Math.sin(t * 2.2) : 0;
        const r = R * (1 + seviye * .12 + dalgalan + nefes);
        const hx = Math.cos(a) * r, hy = Math.sin(a) * r, ix = imlec[k][0] * olcek, iy = imlec[k][1] * olcek;
        const x = ix + (hx - ix) * morf, y = iy + (hy - iy) * morf;
        i ? ciz.lineTo(x, y) : ciz.moveTo(x, y);
      }
    }
    ciz.stroke(); ciz.restore();

    // altında ses dalgaları: üç katman, ortası yüksek, kenarları söner
    const dy = cy + R * 2.15, gen = Math.min(W - 32, 420), x0 = cx - gen / 2;
    ciz.save(); ciz.strokeStyle = boya(gen); ciz.lineWidth = 2; ciz.lineCap = 'round';
    for (const [guc, alfa, faz] of [[1, .95, 0], [.7, .45, 1.7], [.45, .25, 3.4]]) {
      ciz.globalAlpha = alfa; ciz.beginPath();
      const genlik = (canli ? 3 + seviye * R * 1.3 : dusun ? 5 + 3 * Math.sin(t * 3) : 2.5) * guc;
      for (let i = 0; i <= 120; i++) {
        const u = i / 120, zarf = Math.sin(Math.PI * u) ** 2;
        const y = dy + Math.sin(u * Math.PI * (3 + guc * 2) + t * (2.4 + faz) + faz) * genlik * zarf;
        i ? ciz.lineTo(x0 + u * gen, y) : ciz.moveTo(x0 + u * gen, y);
      }
      ciz.stroke();
    }
    ciz.restore();
    requestAnimationFrame(kare);
  }

  // --- dinleme: sessizlik gelince kendiliğinden biter ---
  async function dinle() {
    if (kat.hidden) return;
    kulakKapat();
    try {
      await sesBaglami();
      // gürültü bastırma/yankı engeli tık sesini siler: ses algılama açıkken kapalı; ses düzeyini sunucu yükseltir
      mikrofon = await navigator.mediaDevices.getUserMedia({audio: {echoCancellation: !olayAcik, noiseSuppression: !olayAcik, autoGainControl: false}});
    } catch { durumYap('hata', tx('izin')); return; }
    const kaynak = ctx.createMediaStreamSource(mikrofon);
    isleyici = ctx.createScriptProcessor(4096, 1, 1);
    parcalar = []; durumYap('dinliyor');
    const bas = performance.now(); let gurultu = 1, konustu = 0, sessiz = 0;
    isleyici.onaudioprocess = e => {
      const x = e.inputBuffer.getChannelData(0); parcalar.push(new Float32Array(x));
      let t = 0; for (const v of x) t += v * v; const rms = Math.sqrt(t / x.length);
      gurultu = Math.min(gurultu * 1.02, Math.max(rms, 1e-4));       // taban gürültü (yavaşça yükselir)
      const sure = (performance.now() - bas) / 1000;
      if (rms > Math.max(.006, gurultu * 3)) { konustu++; sessiz = 0; } else sessiz += x.length / ctx.sampleRate;
      if ((konustu > 1 && sessiz > 1.4) || sure > 29 || (!konustu && sure > 9)) bitir();
    };
    kaynak.connect(analiz); kaynak.connect(isleyici); isleyici.connect(ctx.destination);
  }
  function mikrofonuKapat() {
    if (isleyici) { isleyici.onaudioprocess = null; isleyici.disconnect(); isleyici = null; }
    mikrofon?.getTracks().forEach(t => t.stop()); mikrofon = null;
  }
  async function bitir() {
    if (durum !== 'dinliyor') return;
    const oran = ctx.sampleRate; mikrofonuKapat(); durumYap('yaziyor');
    const benim = ++sira;
    try {
      const cevap = await kubikTransport.fetch('/api/ses/stt?dil=' + (en() ? 'en' : 'tr') + (olayAcik ? '&olay=1' : ''),
        {method: 'POST', headers: {'X-Kubik-Request': '1', 'Content-Type': 'audio/wav'}, body: wav(parcalar, oran)});
      const veri = await cevap.json().catch(() => ({}));
      if (!cevap.ok) throw new Error(typeof veri.detail === 'string' ? veri.detail : `STT ${cevap.status}`);
      if (benim !== sira || kat.hidden) return;
      if (!veri.yazi) { durumYap('bekliyor', tx('duymadi')); setTimeout(dinle, 900); return; }
      yazi.textContent = veri.yazi; cevapYazi.textContent = '';
      gonder(veri.yazi);
    } catch (e) { if (benim === sira) durumYap('hata', e.message); }
  }
  function wav(liste, oran) {
    const toplam = liste.reduce((a, b) => a + b.length, 0), duz = new Float32Array(toplam);
    let o = 0; for (const p of liste) { duz.set(p, o); o += p.length; }
    const adim = oran / 16000, n = Math.floor(toplam / adim), b = new DataView(new ArrayBuffer(44 + n * 2));
    const yaz = (i, s) => [...s].forEach((c, j) => b.setUint8(i + j, c.charCodeAt(0)));
    yaz(0, 'RIFF'); b.setUint32(4, 36 + n * 2, true); yaz(8, 'WAVEfmt '); b.setUint32(16, 16, true); b.setUint16(20, 1, true);
    b.setUint16(22, 1, true); b.setUint32(24, 16000, true); b.setUint32(28, 32000, true); b.setUint16(32, 2, true); b.setUint16(34, 16, true);
    yaz(36, 'data'); b.setUint32(40, n * 2, true);
    for (let i = 0; i < n; i++) {                                       // aralığın ortalaması: basit alçak geçiren + yeniden örnekleme
      const a = Math.floor(i * adim), z = Math.max(a + 1, Math.floor((i + 1) * adim)); let t = 0;
      for (let j = a; j < z; j++) t += duz[j];
      b.setInt16(44 + i * 2, Math.max(-1, Math.min(1, t / (z - a))) * 32767, true);
    }
    return b.buffer;
  }

  // --- gönder ve cevabı bekle ---
  function gonder(metin) {
    if (send.disabled || !$('#stopReply')?.hidden) { durumYap('hata', tx('mesgul')); return; }
    const p = $('#prompt'); p.value = metin; p.dispatchEvent(new Event('input', {bubbles: true}));
    form.requestSubmit();
  }
  form.addEventListener('submit', () => {
    const sesli = !kat.hidden, okuAcik = okuDugme.getAttribute('aria-pressed') === 'true';
    if (!sesli && !okuAcik) return;
    if (sesli) durumYap('dusunuyor');
    const benim = ++sira, bas = Date.now(), okuyucu = yeniOkuyucu(benim);
    let goruldu = false, harf = 0;                                  // harf: kuyruğa giren harf/rakam sayısı
    const bak = setInterval(() => {
      if (benim !== sira) return clearInterval(bak);
      const canli = document.querySelector('#messages .message.assistant.streaming .message-text');
      const yaziyor = !$('#stopReply').hidden || canli;
      if (yaziyor) goruldu = true;
      if (canli) {                                                  // cevap akarken bitmiş cümleleri hemen okut
        const ham = hamSade(canli.textContent);
        if (sesli) cevapYazi.textContent = ham;
        const kes = Math.max(...[...'.!?…\n'].map(c => ham.lastIndexOf(c, ham.length - 2)));
        const yeni = kes > 0 ? kalan(ham.slice(0, kes + 1), harf) : '';
        if (harfSay(yeni) >= 12) { okuyucu.ekle(yeni); harf += harfSay(yeni); }
      }
      if ((goruldu || Date.now() - bas > 4000) && !yaziyor || Date.now() - bas > 300000) {
        clearInterval(bak);
        const son = [...document.querySelectorAll('#messages .message.assistant')].pop();
        const metin = son ? okunacak(son) : '';
        if (sesli && metin) cevapYazi.textContent = metin;
        okuyucu.ekle(kalan(metin, harf)); okuyucu.bitir();
      }
    }, 300);
  });
  function okunacak(mesaj) {
    const kopya = (mesaj.querySelector('.message-text') || mesaj).cloneNode(true);
    kopya.querySelectorAll('pre, .sources, .message-actions, button').forEach(x => x.remove());
    return kopya.textContent.replace(/\s+/g, ' ').trim().slice(0, 1500);
  }
  // akan ham markdown'u son hâle (pre/bağlantı/işaretsiz) yaklaştırır; iki metin harf sayısıyla eşlenir
  function hamSade(m) {
    if (m.trimStart().startsWith('⚡')) return '';                   // büyük model yüklenirken gelen hızlı ön cevap okunmaz
    return m.replace(/<think>[\s\S]*?(<\/think>|$)/g, '').replace(/```[\s\S]*?(```|$)/g, ' ').replace(/<[^>]*>?/g, ' ')
      .replace(/\[([^\]]*)\]\([^)]*\)?/g, '$1').replace(/https?:\/\/\S+/g, '').replace(/[*_#`>|~]+/g, '').replace(/[ \t]+/g, ' ');
  }
  const harfSay = m => (m.match(/[\p{L}\p{N}]/gu) || []).length;
  function kalan(m, n) {                                            // ilk n harf/rakamdan sonrası
    if (!n) return m;
    let i = 0;
    for (const x of m.matchAll(/[\p{L}\p{N}]/gu)) if (++i === n) return m.slice(x.index + x[0].length).replace(/^[^\p{L}\p{N}]+/u, '');
    return '';
  }

  // --- seslendirme kuyruğu: cümleler geldikçe sırayla; biri çalarken sonraki üretilir ---
  function cumleler(metin) {
    const out = []; let p = '';
    for (const c of metin.match(/[^.!?…\n]+[.!?…]*\s*/g) || [metin]) {
      if ((p + c).length > 240 && p) { out.push(p.trim()); p = ''; }
      p += c;
    }
    if (p.trim()) out.push(p.trim());
    return out.filter(harfSay);
  }
  let yedekSes = false;                                             // sunucuda Piper yoksa (503) tarayıcı sesi
  async function parcaUret(metin) {
    if (!yedekSes) {
      const r = await kubikTransport.fetch('/api/ses/tts', {method: 'POST', headers: {'X-Kubik-Request': '1', 'Content-Type': 'application/json'},
        body: JSON.stringify({metin, ses: secilenSes})});
      if (r.ok) return ctx.decodeAudioData(await r.arrayBuffer());
      if (r.status !== 503 || !('speechSynthesis' in window)) throw new Error('TTS ' + r.status);
      yedekSes = true;
    }
    return {yedek: metin};
  }
  const bekle = ms => new Promise(r => setTimeout(r, ms));
  function yeniOkuyucu(benim) {
    const kuyruk = []; let bitti = false;
    const gecerli = () => benim === sira;
    async function al() {
      while (!kuyruk.length && !bitti && gecerli()) await bekle(120);
      return gecerli() ? kuyruk.shift() : undefined;
    }
    (async () => {
      await sesBaglami();
      let metin = await al(), tampon = metin && parcaUret(metin), basladi = false;
      try {
        while (metin && gecerli()) {
          const ses = await tampon;
          if (!gecerli()) return;
          if (!basladi && !kat.hidden) durumYap('konusuyor');
          basladi = true;
          const caliyor = ses.yedek ? tarayiciSesi(ses.yedek) : cal(ses);
          const sonraki = await al();                               // akış yavaşsa çalma sürerken bekler
          const sonrakiTampon = sonraki && parcaUret(sonraki);
          sonrakiTampon?.catch(() => {});                            // hata sırası gelince yakalanır
          await caliyor;
          metin = sonraki; tampon = sonrakiTampon;
        }
      } catch (e) {
        if (gecerli() && !kat.hidden) durumYap('hata', e.message);
        return;
      }
      if (gecerli() && !kat.hidden) dinle();
    })();
    return {ekle: m => kuyruk.push(...cumleler(m || '')), bitir: () => { bitti = true; }};
  }
  function cal(tampon) {
    return new Promise(bitti => {
      calan = ctx.createBufferSource(); calan.buffer = tampon;
      calan.connect(analiz); analiz.connect(ctx.destination);
      calan.onended = () => { try { analiz.disconnect(ctx.destination); } catch { /* zaten ayrık */ } calan = null; bitti(); };
      calan.start();
    });
  }
  function tarayiciSesi(metin) {
    return new Promise(bitti => {
      const s = new SpeechSynthesisUtterance(metin); s.lang = en() ? 'en-US' : 'tr-TR';
      s.onend = s.onerror = bitti; speechSynthesis.speak(s);
    });
  }
  function sustur() {
    sira++;
    try { calan?.stop(); } catch { /* bitmiş */ }
    if ('speechSynthesis' in window) speechSynthesis.cancel();
  }

  // --- aç / kapat ---
  modDugme.onclick = () => {
    kat.hidden = false; kapat.ariaLabel = kapat.title = tx('kapat'); bitirDugme.ariaLabel = bitirDugme.title = tx('bitir');
    yazi.textContent = cevapYazi.textContent = ''; acilis = performance.now(); seviye = 0;
    durumYap('bekliyor', ''); requestAnimationFrame(kare); dinle(); sesleriAl();
  };
  function dokun() {
    if (durum === 'dinliyor') bitir();
    else if (durum === 'konusuyor') { sustur(); dinle(); }
    else if (durum === 'hata' || durum === 'bekliyor') dinle();
  }
  sahne.onclick = susDugme.onclick = dokun;
  sahne.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); dokun(); } };
  function kapatKat() { sustur(); mikrofonuKapat(); kat.hidden = true; durumYap('kapali'); }
  kapat.onclick = bitirDugme.onclick = kapatKat;
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !kat.hidden) kapatKat(); });
})();
