'use strict';
// İngilizce modda data-i18n'i olmayan sabit arayüz metinleri (giriş ekranı, Code paneli, pencereler, etiketler).
// app.js'in t() sözlüğü yalnız data-i18n'li öğeleri çeviriyordu; ~120 metin Türkçe kalıyordu.
// Tam metin eşleşmesi: metin değişirse burada da güncelle. Mesajlar, yazı kutuları ve [data-lang] metinler (KVKK) çevrilmez.
(() => {
  const EN = {
    'SUNUCU BAĞLANTISI': 'SERVER CONNECTION', 'Klik’e bağlan.': 'Connect to Klik.',
    'Pi’nin HTTPS bağlantısını bir kez bu tarayıcıya kaydet.': 'Save the Pi’s HTTPS address in this browser once.', 'Bağlan': 'Connect',
    'Oturum açmadan devam et': 'Continue without signing in', 'KENDİ ALANIN. KENDİ ASİSTANIN.': 'YOUR SPACE. YOUR ASSISTANT.',
    'Düşüncene': 'Make room', 'yer aç.': 'to think.', 'Sor, araştır, kodla.': 'Ask, research, code.',
    'Klik ile düşündüğünü bir adım ileri taşı.': 'Take your ideas one step further with Klik.',
    'Birlikte düşün. Birlikte üret.': 'Think together. Build together.', 'Düşünmek için biraz alan.': 'A little room to think.',
    'BETA · ERKEN ERİŞİM': 'BETA · EARLY ACCESS', 'HERKESE AÇIK': 'OPEN TO EVERYONE', 'Tekrar hoş geldin.': 'Welcome back.',
    'Devam etmek için hesabına giriş yap.': 'Sign in to your account to continue.', 'Kullanıcı adı': 'Username', 'Parola': 'Password',
    'Beta erişim anahtarı': 'Beta access key', 'Arkadaşına verilen anahtarı buraya yaz.': 'Enter the key your friend gave you.',
    'Kullanım koşullarını ve KVKK aydınlatma metnini okudum, koşulları kabul ediyorum.': 'I have read the terms of use and the privacy notice, and I accept the terms.',
    'Giriş yap': 'Sign in', 'Kayıt ol': 'Sign up', 'Google ile devam edin': 'Continue with Google', 'Google ile devam edin. Yeni sekmede açılır': 'Continue with Google. Opens in a new tab',
    'Hesabın yok mu? Kayıt ol': 'No account? Sign up', 'Zaten hesabın var mı? Giriş yap': 'Already have an account? Sign in',
    'Android uygulamasını indir': 'Download the Android app', 'Windows uygulamasını indir': 'Download the Windows app',
    'Bilgisayar uygulamasını indir (Windows)': 'Download the desktop app (Windows)',
    'Klik hesabınla sohbetlerine ve Code alanına eriş. Devam ederek': 'Your Klik account opens your chats and Code workspace. By continuing you confirm you have read the',
    'Kullanım Koşulları ve KVKK metnini': 'Terms of Use and privacy notice', 'okumuş ve koşulları kabul etmiş olursun.': 'and accept the terms.',
    'ÇALIŞMA ALANI': 'WORKSPACE', 'başarımlar · kostüm · davet': 'achievements · outfits · invites', 'Yönetici': 'Admin', 'Kullanıcı': 'User',
    'Yönetim paneli': 'Admin panel', 'Pardon, sunucu bakımda. Lütfen daha sonra tekrar dene.': 'Sorry, the server is under maintenance. Please try again later.',
    'Kişiler': 'People', 'Düşünme': 'Thinking', 'PC erişimi': 'PC access', 'Çalışma ortamı': 'Workspace',
    'Klik kodu yazar, güvenli VM içinde çalıştırır ve sonuçlara göre düzeltir. Komutları senin çalıştırman gerekmez.': 'Klik writes the code, runs it in a secure VM and fixes it based on the results. You do not need to run the commands.',
    'Önizleme giriş dosyası': 'Preview entry file', 'Canlı önizleme': 'Live preview', 'Projeyi ZIP indir': 'Download project as ZIP',
    'HTML, CSS ve JavaScript sitelerini gösterir. Bağımlılık klasörleri ve gizli dosyalar ZIP’e eklenmez.': 'Shows HTML, CSS and JavaScript sites. Dependency folders and hidden files are left out of the ZIP.',
    'Ortam kapalı': 'Workspace off', 'Ortamı başlat': 'Start workspace', 'Kapat': 'Close',
    'Komutlar hesabına ayrılan VM içinde, bu sohbetin proje klasöründe çalışır. Android SDK/Gradle indirmek ve APK derlemek için internet açık.': 'Commands run in the VM assigned to your account, inside this chat’s project folder. Internet is on so it can download the Android SDK/Gradle and build APKs.',
    'Proje dosyaları': 'Project files', 'Yenile': 'Refresh', 'KLİK’İN VM İŞLEM KAYDI': 'KLIK’S VM LOG',
    'Bir proje görevi verdiğinde Klik komutları VM’de çalıştırır; sonuçlar burada görünür.': 'When you give Klik a project task, it runs the commands in the VM; the results appear here.',
    'Derlenmiş dosya yolu': 'Built file path', 'Dosyayı indir': 'Download file', 'KİŞİSEL HAFIZA': 'PERSONAL MEMORY', 'Seni biraz daha tanısın.': 'Let it get to know you.',
    'Tercihlerini ve hatırlanmasını istediğin bilgileri ekle. İlgili notlar sohbetlerinde bağlam olarak kullanılır.': 'Add your preferences and anything you want remembered. Relevant notes are used as context in your chats.',
    'Yeni not': 'New note', 'Hafızaya ekle': 'Add to memory', 'Tüm hafızayı sil': 'Delete all memory', 'Mesajı düzenle': 'Edit message', 'Kaydet': 'Save',
    'Statik site önizlemesi. Harici bağlantılar ve sunucu API çağrıları kapalıdır.': 'Static site preview. External links and server API calls are disabled.',
    'Masaüstü uygulamasında Klik’in bu bilgisayarda yapabilecekleri. Yetkiyi artırınca Windows onay penceresi çıkar.': 'What Klik can do on this computer in the desktop app. Raising the access level shows a Windows confirmation dialog.',
    'Klasör seç': 'Choose folder', 'MAĞAZA': 'SHOP', 'Kübit kostümleri': 'Kübit outfits',
    'Kostümler Pixel ile alınır ve hemen giyilir. 1000 Pixel ve üstü alışverişte 200 Pixel geri gelir.': 'Outfits are bought with Pixel and worn right away. Spend 1000 Pixel or more and get 200 Pixel back.',
    'Telefonla giriş': 'Sign in with your phone', 'Telefonundaki Klik uygulamasında Profil →': 'In the Klik app on your phone, open Profile →',
    '’e dokun ve bu yıldızları okut. Kod': ', tap it and scan these stars. The code', 'Kübit · Klik Destek': 'Kübit · Klik Support', 'Geç': 'Skip', 'İleri': 'Next',
    'kullanıcı adın': 'your username', 'Parolanı gir': 'Enter your password', 'İndirdiğin dosyanın bozulmadığını ve değiştirilmediğini doğrulamak için': 'To check that the downloaded file is intact and unmodified',
    'Çıkış yap': 'Sign out', 'Menü': 'Menu', 'Klik 2.0: kurulu modellere sorar, en iyi cevabı seçer': 'Klik 2.0: asks the installed models and picks the best answer',
    'Work ayarları': 'Work settings', 'Kim cevaplasın': 'Who replies', 'Sen cevaplarsın': 'You reply', 'Yapay zekâ cevaplar': 'AI replies', 'Gönder': 'Send',
    'Mesajın': 'Your message', '+ Dosya / fotoğraf': '+ File / photo', 'Mesaj gönder': 'Send message', 'Örneğin: Python öğreniyorum. Örnekleri adım adım anlat.': 'For example: I am learning Python. Explain examples step by step.',
    'Düzeltilen metin': 'Corrected text', 'Önizlemeyi kapat': 'Close preview', 'Proje önizlemesi': 'Project preview', 'PC erişimi modu': 'PC access mode',
    'Cube Connect yıldız kodu': 'Cube Connect star code', 'Kübit · yardım': 'Kübit · help', 'Kübit ile yardım': 'Help with Kübit', 'Bir şey sor…': 'Ask something…',
    'Sohbeti ve dosyalarını sil': 'Delete the chat and its files', 'Çalışma alanı': 'Workspace', 'Yapay zekâ modeli': 'AI model', 'Work linki': 'Work link',
    'Önce devam eden yanıtı durdur.': 'Stop the current reply first.', 'Sohbet ve bağlı dosyaları silindi.': 'The chat and its files were deleted.',
    'Kod kopyalandı.': 'Code copied.', 'Dosya indirildi.': 'File downloaded.', 'Dosya yüklemesinin bitmesini bekle.': 'Wait for the upload to finish.',
    'Bir mesajda en fazla 3 dosya ekleyebilirsin.': 'You can attach up to 3 files per message.', 'Code için hesap oluşturman gerekiyor.': 'You need an account to use Code.',
    'Hafızan henüz boş. İlk notunu ekleyebilirsin.': 'Your memory is empty. Add your first note.', '🛍 Mağaza · Kübit kostümleri': '🛍 Shop · Kübit outfits',
    'Kübit’e Pixel ile kostüm al: Aslan, Galaksi, Kral…': 'Buy Kübit outfits with Pixel: Lion, Galaxy, King…', 'Mağazayı aç': 'Open shop', 'Kostümler': 'Outfits', '🛍 Mağaza': '🛍 Shop',
    'Arkadaşın bu linkle kayıt olunca ikiniz de Agent planı (30 gün) ve 500 Pixel alırsınız.': 'When your friend signs up with this link, you both get the Agent plan (30 days) and 500 Pixel.',
    'Kod gönder': 'Send code', 'Doğrula': 'Verify', 'Değiştir': 'Change', 'Kopyala': 'Copy', 'Model ömürleri': 'Model lifespans',
    'İlk adım': 'First step', 'İlk mesajını gönder': 'Send your first message', 'Sohbetçi': 'Chatter', '100 mesaj gönder': 'Send 100 messages',
    'Bin mesaj': 'Thousand messages', '1000 mesaj gönder': 'Send 1000 messages', 'Kodcu': 'Coder', 'Bir Code projesi başlat': 'Start a Code project',
    'Öğretmen': 'Teacher', '“Düzelt ve öğret” ile Klik’e bir şey öğret': 'Teach Klik something with “Correct and teach”', 'Eleştirmen': 'Critic',
    '10 yanıta geri bildirim ver': 'Give feedback on 10 replies', 'Sadık': 'Loyal', '7 farklı gün Klik’i kullan': 'Use Klik on 7 different days',
    'Davetçi': 'Inviter', 'Bir arkadaşını davet et': 'Invite a friend', 'Kalabalık': 'Crowd', '3 arkadaşını davet et': 'Invite 3 friends',
    'Doğrulanmış': 'Verified', 'E-postanı doğrula': 'Verify your email', 'Abone': 'Subscriber', 'Pixel ile bir plan al': 'Buy a plan with Pixel',
    'Hiper': 'Hyper', 'Hyper planını al': 'Buy the Hyper plan', 'Pixel zengini': 'Pixel rich', '10.000 Pixel biriktir': 'Save up 10,000 Pixel',
    'Stil sahibi': 'Stylish', 'Mağazadan bir kostüm al': 'Buy an outfit from the shop', 'Koleksiyoncu': 'Collector', 'Bütün kostümleri topla': 'Collect every outfit',
    'Geliştirici': 'Developer', 'Bir API anahtarı oluştur': 'Create an API key', 'Patron': 'Boss', 'Klik Work’ü kullan': 'Use Klik Work',
    'Oturum açman gerekiyor.': 'You need to sign in.', 'Rehberi tekrar göster': 'Show the guide again', 'Düzenle': 'Edit', 'Yeniden yanıtla': 'Regenerate', 'Düzelt ve öğret': 'Correct and teach',
    'İyi yanıt': 'Good reply', 'Kötü yanıt': 'Bad reply', 'Kopyala': 'Copy', 'Kaynaklar': 'Sources',
    'Arama motorundan okunabilir kaynak alınamadı; web bilgisi doğrulanamadı.': 'No readable sources came back from the search engine; web facts could not be checked.', 'KLİK': 'KLIK', 'KLİK CODE': 'KLIK CODE', 'KLİK 2.0': 'KLIK 2.0', 'KLİK WORK': 'KLIK WORK', 'ASRİN': 'ASRIN', 'Klik — Birlikte düşünelim': 'Klik — Let’s think together', 'Önce bir Code projesi oluştur.': 'Create a Code project first.',
  };
  const KALIP = [[/^(.+) \/ 30 gün$/, '$1 / 30 days'], [/^Arkadaş davet et · (\d+\/\d+)$/, 'Invite friends · $1'], [/^Başarımlar · (\d+\/\d+)$/, 'Achievements · $1'],
    [/^E-posta · doğrulanmadı$/, 'Email · not verified'], [/^E-posta · doğrulandı ✓$/, 'Email · verified ✓'], [/^([★☆]) (.+)$/, (m, y, a) => EN[a] ? `${y} ${EN[a]}` : m]];
  const bul = k => EN[k] ?? KALIP.reduce((c, [r, y]) => c ?? (r.test(k) ? k.replace(r, y) : null), null);
  const ATTR = ['placeholder', 'title', 'aria-label'];
  const HARIC = '#conversationList, script, style, textarea, [data-lang], [data-marka-yok], #accountName';
  const asil = new WeakMap();                         // Türkçeye dönünce geri yüklemek için özgün metin
  const anahtar = t => t.replace(/Remi/g, 'Klik').replace(/REMI/g, 'KLİK').replace(/Küp/g, 'Pixel').replace(/\s+/g, ' ').trim();   // marka.js Remi→Klik çevirisinden önce/sonra aynı
  const en = () => document.documentElement.lang === 'en';

  function metin(n) {
    const t = n.nodeValue, k = anahtar(t), e = n.parentElement;
    if (!k || !e || e.closest(HARIC) || (e.closest('#messages') && !e.closest('.message-actions, .message-label, .message-note'))) return;
    if (en()) {
      const c = bul(k);
      if (c) { asil.set(n, t); n.nodeValue = t.replace(t.trim(), c); }
    } else if (asil.has(n)) { n.nodeValue = asil.get(n); asil.delete(n); }
  }
  function ozellik(e) {
    if (e.closest(HARIC) || (e.closest('#messages') && !e.closest('.message-actions'))) return;
    for (const a of ATTR) {
      const v = e.getAttribute(a), sakli = e.dataset['tr' + a.replace('-', '')];
      if (en() && v && bul(anahtar(v))) { e.dataset['tr' + a.replace('-', '')] = v; e.setAttribute(a, bul(anahtar(v))); }
      else if (!en() && sakli) { e.setAttribute(a, sakli); delete e.dataset['tr' + a.replace('-', '')]; }
    }
  }
  function tara(kok) {
    if (kok === document.body) {                     // sekme başlığı body dışında
      const b = document.title, k = anahtar(b);
      if (en() && EN[k]) { asil.set(document, b); document.title = EN[k]; } else if (!en() && asil.has(document)) document.title = asil.get(document);
    }
    if (kok.nodeType === 3) return metin(kok);
    if (kok.nodeType !== 1) return;
    const w = document.createTreeWalker(kok, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) metin(w.currentNode);
    if (kok.matches?.('[placeholder],[title],[aria-label]')) ozellik(kok);
    kok.querySelectorAll('[placeholder],[title],[aria-label]').forEach(ozellik);
  }
  let bekleyen = new Set(), zaman = 0;
  new MutationObserver(kayitlar => {
    for (const k of kayitlar) {
      if (k.type === 'attributes' && k.target === document.documentElement) { bekleyen = new Set([document.body]); break; }
      if (k.type === 'characterData') bekleyen.add(k.target);
      k.addedNodes?.forEach(n => bekleyen.add(n));
    }
    clearTimeout(zaman);
    zaman = setTimeout(() => { const l = bekleyen; bekleyen = new Set(); l.forEach(n => n.isConnected && tara(n)); }, 30);
  }).observe(document.documentElement, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['lang']});
  tara(document.body);
})();
