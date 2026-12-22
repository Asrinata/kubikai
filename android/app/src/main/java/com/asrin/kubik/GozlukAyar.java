package com.asrin.kubik;

import android.app.Activity;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.le.ScanResult;
import android.companion.AssociationRequest;
import android.companion.BluetoothLeDeviceFilter;
import android.companion.CompanionDeviceManager;
import android.content.Intent;
import android.content.IntentSender;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.SystemClock;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.regex.Pattern;

/**
 * "Remi Gözlük" simgesi: gözlüğü eşleme, durum, Remi'ye yazarak sorma, konuşma geçmişi, özellik anahtarları,
 * dokunma hareketleri, ses ayarları, notlar ve hatırlatıcılar. Sayfa assets/gozluk/index.html.
 */
public class GozlukAyar extends Activity {
    private static final int ESLE = 2001, IZIN = 2002;
    private static GozlukAyar acik;
    private WebView w;
    static final String[][] UYGULAMALAR = {{"com.whatsapp", "WhatsApp"}, {"com.whatsapp.w4b", "WhatsApp Business"}, {"org.telegram.messenger", "Telegram"},
            {"com.google.android.apps.messaging", "Mesajlar"}, {"com.samsung.android.messaging", "Samsung Mesajlar"}, {"com.instagram.android", "Instagram"},
            {"com.discord", "Discord"}, {"com.google.android.gm", "Gmail"}, {"com.microsoft.teams", "Teams"}, {"com.Slack", "Slack"},
            {"com.google.android.calendar", "Google Takvim"}, {"com.snapchat.android", "Snapchat"}, {"com.twitter.android", "X"}};

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        w = new WebView(this);
        w.getSettings().setJavaScriptEnabled(true);
        w.getSettings().setDomStorageEnabled(true);
        w.addJavascriptInterface(new Kopru(), "Gozluk");
        w.setBackgroundColor(0xFFFFFFFF);
        // confirm()/alert() WebChromeClient olmadan gösterilmez, confirm hep "hayır" döner (Çıkış, Geçmişi sil, Eşlemeyi kaldır çalışmıyordu)
        w.setWebChromeClient(new android.webkit.WebChromeClient() {
            @Override public boolean onJsConfirm(WebView v, String adres, String mesaj, android.webkit.JsResult sonuc) {
                new android.app.AlertDialog.Builder(GozlukAyar.this).setMessage(mesaj)
                        .setPositiveButton("Evet", (d, i) -> sonuc.confirm()).setNegativeButton("Vazgeç", (d, i) -> sonuc.cancel())
                        .setOnCancelListener(d -> sonuc.cancel()).show();
                return true;
            }
            @Override public boolean onJsAlert(WebView v, String adres, String mesaj, android.webkit.JsResult sonuc) {
                new android.app.AlertDialog.Builder(GozlukAyar.this).setMessage(mesaj)
                        .setPositiveButton("Tamam", (d, i) -> sonuc.confirm()).setOnCancelListener(d -> sonuc.confirm()).show();
                return true;
            }
        });
        w.setWebViewClient(new android.webkit.WebViewClient() {   // mailto ve dış linkler kendi uygulamalarında açılsın
            @Override public boolean shouldOverrideUrlLoading(WebView v, android.webkit.WebResourceRequest r) {
                android.net.Uri u = r.getUrl();
                if ("file".equals(u.getScheme())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, u)); } catch (Exception ignored) { }
                return true;
            }
        });
        w.loadUrl("file:///android_asset/gozluk/index.html");
        setContentView(w);
        getWindow().setStatusBarColor(0xFFFFFFFF); getWindow().setNavigationBarColor(0xFFFFFFFF);
        GozlukServis.baslat(this);
    }
    @Override protected void onResume() {
        super.onResume(); acik = this; yenile(); hesapYenile();
        SensorManager sm = getSystemService(SensorManager.class);
        Sensor ivme = sm == null ? null : sm.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
        if (ivme != null) sm.registerListener(salla, ivme, SensorManager.SENSOR_DELAY_GAME);
    }
    @Override protected void onPause() {
        if (acik == this) acik = null;
        SensorManager sm = getSystemService(SensorManager.class);
        if (sm != null) sm.unregisterListener(salla);
        super.onPause();
    }

    // ------------------------------------------------------------------ sallayınca deneme gözlüğü (yalnız yönetici)
    private final ArrayDeque<Long> tepeler = new ArrayDeque<>();
    private long sonTepe, sonSallama;
    private final SensorEventListener salla = new SensorEventListener() {
        @Override public void onSensorChanged(SensorEvent e) {
            double g = Math.sqrt(e.values[0] * e.values[0] + e.values[1] * e.values[1] + e.values[2] * e.values[2]) / SensorManager.GRAVITY_EARTH;
            if (g < 2.3) return;
            long t = SystemClock.uptimeMillis();
            if (t - sonTepe < 110) return;
            sonTepe = t; tepeler.addLast(t);
            while (!tepeler.isEmpty() && t - tepeler.peekFirst() > 1500) tepeler.pollFirst();
            if (tepeler.size() >= 4 && t - sonSallama > 5000) { sonSallama = t; tepeler.clear(); sallandi(); }
        }
        @Override public void onAccuracyChanged(Sensor s, int a) { }
    };
    private void sallandi() {
        if (ayar().getBoolean(GozlukServis.SANAL, false)) return;
        GozlukServis s = GozlukServis.aktif;
        if (s != null && s.bagliMi()) return;          // gerçek gözlük bağlıyken dokunma
        if (ayar().getBoolean(YONETICI, false) && GozlukServis.ozAcik(ayar(), 84)) sanalBul();
    }

    // ------------------------------------------------------------------ hesap: gözlük uygulamasında giriş
    static final String KULLANICI = "kullanici", YONETICI = "yonetici";
    /** Sunucuya JSON gönderir; {kod, govde} döner. */
    private static JSONObject istek(String yol, String yontem, String govde, String oturum) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(GozlukServis.SUNUCU + "/api" + yol).openConnection();
        c.setConnectTimeout(8000); c.setReadTimeout(12000); c.setRequestMethod(yontem);
        c.setRequestProperty("X-Kubik-Request", "1");
        if (oturum != null) c.setRequestProperty("Authorization", "Bearer " + oturum);
        if (govde != null) {
            c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json");
            c.getOutputStream().write(govde.getBytes(StandardCharsets.UTF_8));
        }
        int kod = c.getResponseCode();
        String metin;
        try { metin = new String(GozlukServis.oku(kod < 400 ? c.getInputStream() : c.getErrorStream()), StandardCharsets.UTF_8); } catch (Exception e) { metin = ""; }
        JSONObject j;
        try { j = new JSONObject(metin); } catch (Exception e) { j = new JSONObject(); }
        return j.put("_kod", kod);
    }
    /** /api/me ile adı ve yönetici olup olmadığını saklar. Oturum geçersizse siler. */
    private void hesapYenile() {
        SharedPreferences a = ayar();
        String kendi = a.getString(GozlukServis.OTURUM, null), ana = a.getString(GozlukServis.OTURUM_ANA, null);
        if (kendi == null && ana == null) { a.edit().remove(KULLANICI).putBoolean(YONETICI, false).apply(); hesapCiz(); return; }
        new Thread(() -> {
            try {
                String oturum = kendi != null ? kendi : ana;
                JSONObject me = istek("/me", "GET", null, oturum);
                int kod = me.optInt("_kod");
                if (kod == 401 && kendi != null && ana != null && !ana.equals(kendi)) {   // kendi oturumu bitti: ana uygulamanınkini dene
                    a.edit().remove(GozlukServis.OTURUM).apply(); oturum = ana;
                    me = istek("/me", "GET", null, oturum); kod = me.optInt("_kod");
                }
                a.edit().putString("hesap_not", "Son kontrol: " + new java.text.SimpleDateFormat("HH:mm").format(new java.util.Date()) + " · kod " + kod
                        + (kendi != null ? " · gözlük oturumu" : " · Remi uygulaması oturumu")).apply();
                if (kod == 401) {   // yalnız geçersiz olan silinir; ağ ya da sunucu hatasında son bilinen kalır
                    SharedPreferences.Editor e = a.edit().remove(KULLANICI).putBoolean(YONETICI, false);
                    if (oturum.equals(a.getString(GozlukServis.OTURUM, null))) e.remove(GozlukServis.OTURUM);
                    if (oturum.equals(a.getString(GozlukServis.OTURUM_ANA, null))) e.remove(GozlukServis.OTURUM_ANA);
                    e.apply();
                } else if (kod == 200 && !"guest".equals(me.optString("role"))) {
                    a.edit().putString(KULLANICI, me.optString("username", "")).putBoolean(YONETICI, "admin".equals(me.optString("role"))).apply();
                }
            } catch (Exception ex) { a.edit().putString("hesap_not", "Son kontrol: bağlanılamadı (" + ex.getClass().getSimpleName() + ")").apply(); }   // ağ yok: son bilineni kullan
            hesapCiz();
        }).start();
    }
    private void hesapCiz() { if (w != null) w.post(() -> w.evaluateJavascript("window.hesapGuncelle && hesapGuncelle()", null)); }
    /** Test gözlüğü yalnız yönetici hesabında açılır; kapatınca gerçek gözlük varsa ona döner. */
    private void testAyarla(boolean ac) {
        if (ac) { if (ayar().getBoolean(YONETICI, false)) sanalBagla(); return; }
        ayar().edit().putBoolean(GozlukServis.SANAL, false).apply();
        if (ayar().getString(GozlukServis.ADRES, null) != null) startService(new Intent(this, GozlukServis.class).setAction(GozlukServis.EYLEM_BAGLAN));
        else stopService(new Intent(this, GozlukServis.class));
        yenile();
    }
    private void sanalBul() {
        try { getSystemService(android.os.Vibrator.class).vibrate(android.os.VibrationEffect.createOneShot(60, 120)); } catch (Exception ignored) { }
        w.evaluateJavascript("window.sanalBulundu && sanalBulundu()", null);
    }
    private void sanalBagla() {
        ayar().edit().putBoolean(GozlukServis.SANAL, true).apply();
        GozlukServis s = GozlukServis.aktif;
        if (s != null) startService(new Intent(this, GozlukServis.class).setAction(GozlukServis.EYLEM_BAGLAN));
        else GozlukServis.baslat(this);
        List<String> eksik = eksikIzinler();
        if (checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) eksik.add(android.Manifest.permission.RECORD_AUDIO);
        // deneme gözlüğünün kamerası telefonun kamerası: kamera açıksa iznini de iste
        if (ayar().getBoolean(GozlukServis.KAMERA, false) && !izinVar(android.Manifest.permission.CAMERA)) eksik.add(android.Manifest.permission.CAMERA);
        if (!eksik.isEmpty()) requestPermissions(eksik.toArray(new String[0]), IZIN + 1);
    }
    @Override protected void onDestroy() { w.destroy(); super.onDestroy(); }

    /** Servis bir şey değişince çağırır: ekran açıksa yenilensin. */
    static void yenile() {
        GozlukAyar a = acik;
        if (a != null) a.w.post(() -> a.w.evaluateJavascript("window.guncelle && guncelle()", null));
    }

    private boolean izinVar(String izin) { return checkSelfPermission(izin) == PackageManager.PERMISSION_GRANTED; }
    private SharedPreferences ayar() { return getSharedPreferences(GozlukServis.AYARLAR, MODE_PRIVATE); }

    // ------------------------------------------------------------------ eşleme
    private void esle() {
        CompanionDeviceManager cdm = getSystemService(CompanionDeviceManager.class);
        AssociationRequest istek = new AssociationRequest.Builder().setSingleDevice(true)
                .addDeviceFilter(new BluetoothLeDeviceFilter.Builder().setNamePattern(Pattern.compile("Remi Gozluk")).build()).build();
        cdm.associate(istek, new CompanionDeviceManager.Callback() {
            @Override public void onDeviceFound(IntentSender secici) {
                try { startIntentSenderForResult(secici, ESLE, null, 0, 0, 0); }
                catch (IntentSender.SendIntentException e) { Toast.makeText(GozlukAyar.this, "Eşleşme açılamadı", Toast.LENGTH_LONG).show(); }
            }
            @Override public void onFailure(CharSequence hata) {
                Toast.makeText(GozlukAyar.this, "Gözlük bulunamadı. Açık mı? Sapa dokunup tekrar dene.", Toast.LENGTH_LONG).show();
            }
        }, null);
    }

    @Override protected void onActivityResult(int kod, int sonuc, Intent veri) {
        if (kod != ESLE) return;
        Object cihaz = sonuc == RESULT_OK && veri != null ? veri.getParcelableExtra(CompanionDeviceManager.EXTRA_DEVICE) : null;
        String adres = cihaz instanceof ScanResult ? ((ScanResult) cihaz).getDevice().getAddress()
                : cihaz instanceof BluetoothDevice ? ((BluetoothDevice) cihaz).getAddress() : null;
        if (adres == null) return;
        ayar().edit().putString(GozlukServis.ADRES, adres).putBoolean(GozlukServis.SANAL, false).apply();
        stopService(new Intent(this, GozlukServis.class));
        List<String> eksik = eksikIzinler();
        if (eksik.isEmpty()) basla(); else requestPermissions(eksik.toArray(new String[0]), IZIN);
    }
    private List<String> eksikIzinler() {
        List<String> e = new ArrayList<>();
        if (Build.VERSION.SDK_INT >= 31 && checkSelfPermission(android.Manifest.permission.BLUETOOTH_CONNECT) != PackageManager.PERMISSION_GRANTED) e.add(android.Manifest.permission.BLUETOOTH_CONNECT);
        if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(android.Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) e.add(android.Manifest.permission.POST_NOTIFICATIONS);
        return e;
    }
    private void basla() { GozlukServis.baslat(this); Toast.makeText(this, "Remi Gözlük eşlendi!", Toast.LENGTH_SHORT).show(); yenile(); }
    @Override public void onRequestPermissionsResult(int kod, String[] izinler, int[] sonuc) {
        if (kod == IZIN) basla();
        else { GozlukServis s = GozlukServis.aktif; if (s != null && s.yetenek != null) s.yetenek.adimKaydol(); yenile();
            w.evaluateJavascript("window.izinYenile && izinYenile()", null); }
    }

    // ------------------------------------------------------------------ sayfa köprüsü
    class Kopru {
        @JavascriptInterface public String durum() {
            GozlukServis s = GozlukServis.aktif;
            JSONObject j = s != null ? s.durumJson() : new JSONObject();
            try {
                j.put("eslendi", ayar().getString(GozlukServis.ADRES, null) != null || ayar().getBoolean(GozlukServis.SANAL, false)).put("servis", s != null);
                if (s == null) j.put("kamera", ayar().getBoolean(GozlukServis.KAMERALI, false));
            } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void esle() { runOnUiThread(GozlukAyar.this::esle); }
        @JavascriptInterface public void yenidenBaglan() { startService(new Intent(GozlukAyar.this, GozlukServis.class).setAction(GozlukServis.EYLEM_BAGLAN)); }
        @JavascriptInterface public void unut() {
            ayar().edit().remove(GozlukServis.ADRES).remove(GozlukServis.KAMERALI).putBoolean(GozlukServis.SANAL, false).apply();
            stopService(new Intent(GozlukAyar.this, GozlukServis.class)); yenile();
        }

        @JavascriptInterface public String ayarlar() {
            SharedPreferences a = ayar(); JSONObject j = new JSONObject();
            try {
                for (String k : new String[]{"bildirim_oku", "arama_anons", "takvim_anons", "unutma", "pil_uyari", "remi_sesi", "sunucu_stt"}) j.put(k, a.getBoolean(k, true));
                for (String k : new String[]{"sabah_ozeti", "tel_pil_uyari", "baglam", GozlukServis.CIKARINCA_SUS}) j.put(k, a.getBoolean(k, true));
                j.put("rahatsiz_etme", a.getBoolean("rahatsiz_etme", false)).put("mola_hatirlat", a.getBoolean("mola_hatirlat", false));
                j.put("acil_kisi", a.getString("acil_kisi", "")).put("acil_sms", a.getBoolean("acil_sms", true)).put("acil_ara", a.getBoolean("acil_ara", true));
                j.put("dokun1", a.getString("dokun1", "tekrar")).put("dokun2", a.getString("dokun2", "muzik")).put("dokun3", a.getString("dokun3", "ozet"));
                j.put("ses", a.getInt("ses", 80)).put("mik", a.getInt("mik", 2)).put("hiz", a.getFloat("hiz", 1.05f));
                j.put("kamera", a.getBoolean(GozlukServis.KAMERA, false)).put("kamera_onay", a.getBoolean("kamera_onay", false))
                 .put("kamera_coz", a.getString(GozlukServis.KAMERA_COZ, "VGA")).put("foto_sakla", a.getBoolean(GozlukServis.FOTO_SAKLA, false));
            } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void anahtar(String ad, boolean deger) { ayar().edit().putBoolean(ad, deger).apply(); }
        @JavascriptInterface public void secim(String ad, String deger) {
            if (ad.startsWith("dokun") || "acil_kisi".equals(ad)) ayar().edit().putString(ad, deger == null ? "" : deger.trim()).commit();
            if (ad.startsWith("dokun")) { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::fotoDokunGonder); }
            else if (GozlukServis.KAMERA_COZ.equals(ad) && ("QVGA".equals(deger) || "VGA".equals(deger) || "SVGA".equals(deger))) ayar().edit().putString(ad, deger).apply();
        }

        // ---- kamera (kameralı gözlük; deneme gözlüğünde telefonun kamerası)
        /** Kamera ilk açılışta KVKK notu onaylanınca çağrılır; sonra anahtar('kamera', …) yeter. */
        @JavascriptInterface public void kameraAc(boolean ac) {
            SharedPreferences.Editor e = ayar().edit().putBoolean(GozlukServis.KAMERA, ac);
            if (ac) e.putBoolean("kamera_onay", true);
            e.commit();
            GozlukServis s = GozlukServis.aktif;
            if (s != null) runOnUiThread(s::fotoDokunGonder);
            if (ac && s != null && s.sanalMi() && !izinVar(android.Manifest.permission.CAMERA))
                runOnUiThread(() -> requestPermissions(new String[]{android.Manifest.permission.CAMERA}, IZIN + 1));
        }
        /** Yeni kart: gözlük 2 dk kulaklık olarak görünür, telefonun Bluetooth ayarları açılır (ilk eşleşme oradan). */
        @JavascriptInterface public boolean eslestir() {
            GozlukServis s = GozlukServis.aktif;
            if (s == null) return false;
            boolean[] tamam = {false};
            java.util.concurrent.CountDownLatch l = new java.util.concurrent.CountDownLatch(1);
            runOnUiThread(() -> { tamam[0] = s.eslesmeBaslat(); l.countDown(); });
            try { l.await(2, java.util.concurrent.TimeUnit.SECONDS); } catch (InterruptedException ignored) { }
            if (tamam[0]) runOnUiThread(() -> {
                try { startActivity(new Intent(Settings.ACTION_BLUETOOTH_SETTINGS)); } catch (Exception ignored) { }
                Toast.makeText(GozlukAyar.this, "Listeden \"Remi Gozluk\"u seç", Toast.LENGTH_LONG).show();
            });
            return tamam[0];
        }
        @JavascriptInterface public void fotoSakla(boolean ac) { ayar().edit().putBoolean(GozlukServis.FOTO_SAKLA, ac).apply(); }
        @JavascriptInterface public String galeri() { return FotoGaleri.liste(GozlukAyar.this); }
        @JavascriptInterface public String fotoVeri(String ad, boolean kucuk) { return FotoGaleri.veri(GozlukAyar.this, ad, kucuk); }
        @JavascriptInterface public void fotoSil(String ad) { FotoGaleri.sil(GozlukAyar.this, ad); }
        @JavascriptInterface public void fotoHepsiniSil() { FotoGaleri.hepsiniSil(GozlukAyar.this); }
        @JavascriptInterface public void fotoCek() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::uygulamadanFoto); }
        // sanal gözlük ve ekrandaki sap kumandası
        @JavascriptInterface public void sanalBagla() { runOnUiThread(GozlukAyar.this::sanalBagla); }
        @JavascriptInterface public void sanalBas() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::sanalBas); }
        @JavascriptInterface public void sanalBirak() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::sanalBirak); }
        @JavascriptInterface public void sanalDokun(int n) { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(() -> s.sanalDokun(n)); }
        @JavascriptInterface public void hiz(float v) { ayar().edit().putFloat("hiz", Math.max(0.6f, Math.min(1.8f, v))).apply(); }
        @JavascriptInterface public void ses(int v) { GozlukServis s = GozlukServis.aktif; if (s != null) s.sesAyarlaDisaridan(v); else ayar().edit().putInt("ses", v).apply(); }
        @JavascriptInterface public void mik(int v) { GozlukServis s = GozlukServis.aktif; if (s != null) s.mikAyarla(v); else ayar().edit().putInt("mik", v).apply(); }

        @JavascriptInterface public String gecmis() { return ayar().getString("gecmis", "[]"); }
        @JavascriptInterface public void gecmisSil() { ayar().edit().putString("gecmis", "[]").apply(); }
        @JavascriptInterface public String notlar() { return ayar().getString("notlar", "[]"); }
        @JavascriptInterface public void notSil(int i) {
            try { JSONArray l = new JSONArray(ayar().getString("notlar", "[]")); l.remove(i); ayar().edit().putString("notlar", l.toString()).apply(); } catch (Exception ignored) { }
        }
        @JavascriptInterface public String hatirlaticilar() { return ayar().getString("hatirlatici", "[]"); }
        @JavascriptInterface public void hatirlaticiSil(String id) {
            GozlukServis s = GozlukServis.aktif;
            try { if (s != null) s.hatirlaticiSil(Long.parseLong(id)); } catch (Exception ignored) { }
        }

        @JavascriptInterface public String sor(String metin) {
            GozlukServis s = GozlukServis.aktif;
            if (s == null) return "Önce gözlüğü eşle";
            new android.os.Handler(getMainLooper()).post(() -> s.komut(metin));
            return "";
        }
        @JavascriptInterface public void dinle() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::dinle); }
        @JavascriptInterface public void testSes() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(() -> s.konus("Merhaba, ben Remi. Seni net duyuyor musun?")); }
        @JavascriptInterface public void bul() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::bul); }
        @JavascriptInterface public void kapat() { GozlukServis s = GozlukServis.aktif; if (s != null) runOnUiThread(s::kapatGozluk); }

        @JavascriptInterface public String izinler() {
            JSONObject j = new JSONObject();
            try {
                String dinleyiciler = Settings.Secure.getString(getContentResolver(), "enabled_notification_listeners");
                j.put("bildirim", dinleyiciler != null && dinleyiciler.contains(getPackageName()));
                j.put("takvim", checkSelfPermission(android.Manifest.permission.READ_CALENDAR) == PackageManager.PERMISSION_GRANTED);
                j.put("konum", izinVar(android.Manifest.permission.ACCESS_COARSE_LOCATION));
                j.put("kesin_konum", izinVar(android.Manifest.permission.ACCESS_FINE_LOCATION));
                j.put("mikrofon", izinVar(android.Manifest.permission.RECORD_AUDIO));
                j.put("kamera", izinVar(android.Manifest.permission.CAMERA));
                j.put("rehber", izinVar(android.Manifest.permission.READ_CONTACTS));
                j.put("arama", izinVar(android.Manifest.permission.CALL_PHONE));
                j.put("sms", izinVar(android.Manifest.permission.SEND_SMS));
                j.put("aramalar", izinVar(android.Manifest.permission.READ_CALL_LOG));
                j.put("adim", Build.VERSION.SDK_INT < 29 || izinVar(android.Manifest.permission.ACTIVITY_RECOGNITION));
                j.put("anahtar", getSharedPreferences(KubitServis.AYARLAR, MODE_PRIVATE).getString(KubitServis.ANAHTAR, null) != null);
                j.put("oturum", GozlukServis.oturumAl(ayar()) != null);
            } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void bildirimIzni() { runOnUiThread(() -> startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))); }
        @JavascriptInterface public void izinIste(String ne) {
            String[] izin;
            switch (ne) {
                case "takvim": izin = new String[]{android.Manifest.permission.READ_CALENDAR}; break;
                case "mikrofon": izin = new String[]{android.Manifest.permission.RECORD_AUDIO}; break;
                case "kamera": izin = new String[]{android.Manifest.permission.CAMERA}; break;
                case "rehber": izin = new String[]{android.Manifest.permission.READ_CONTACTS}; break;
                case "arama": izin = new String[]{android.Manifest.permission.CALL_PHONE}; break;
                case "sms": izin = new String[]{android.Manifest.permission.SEND_SMS}; break;
                case "acil": izin = new String[]{android.Manifest.permission.READ_CONTACTS, android.Manifest.permission.CALL_PHONE, android.Manifest.permission.SEND_SMS,
                        android.Manifest.permission.ACCESS_FINE_LOCATION, android.Manifest.permission.ACCESS_COARSE_LOCATION}; break;
                case "aramalar": izin = new String[]{android.Manifest.permission.READ_CALL_LOG}; break;
                case "adim": izin = Build.VERSION.SDK_INT >= 29 ? new String[]{android.Manifest.permission.ACTIVITY_RECOGNITION} : new String[0]; break;
                default: izin = new String[]{android.Manifest.permission.ACCESS_FINE_LOCATION, android.Manifest.permission.ACCESS_COARSE_LOCATION};
            }
            if (izin.length > 0) runOnUiThread(() -> requestPermissions(izin, IZIN + 1));
        }
        @JavascriptInterface public String hesap() {
            JSONObject j = new JSONObject();
            try {
                j.put("oturum", GozlukServis.oturumAl(ayar()) != null)
                 .put("ad", ayar().getString(KULLANICI, "")).put("admin", ayar().getBoolean(YONETICI, false))
                 .put("test", ayar().getBoolean(GozlukServis.SANAL, false)).put("not", ayar().getString("hesap_not", ""));
            } catch (Exception ignored) { }
            return j.toString();
        }
        /** Arka planda giriş yapar, sonucu window.girisSonuc({ok, hata}) ile bildirir. */
        @JavascriptInterface public void girisYap(String kullanici, String parola) {
            new Thread(() -> {
                JSONObject sonuc = new JSONObject();
                try {
                    String govde = new JSONObject().put("username", kullanici == null ? "" : kullanici.trim()).put("password", parola == null ? "" : parola).put("access_key", "").toString();
                    JSONObject r = istek("/auth/login", "POST", govde, null);
                    String token = r.optString("token", "");
                    if (r.optInt("_kod") == 200 && !token.isEmpty()) {
                        JSONObject me = istek("/me", "GET", null, token);
                        if (me.optInt("_kod") != 200) {
                            sonuc.put("ok", false).put("hata", "Giriş yapıldı ama hesap doğrulanamadı (" + me.optInt("_kod") + "). Tekrar dene.");
                        } else {
                            ayar().edit().remove(GozlukServis.CIKIS).putString(GozlukServis.OTURUM, token).putString(KULLANICI, me.optString("username", kullanici.trim()))
                                    .putBoolean(YONETICI, "admin".equals(me.optString("role"))).apply();
                            sonuc.put("ok", true);
                        }
                    } else if (r.optInt("_kod") == 200) {
                        sonuc.put("ok", false).put("hata", "Sunucu oturum vermedi. Remi uygulamasıyla girmeyi dene.");
                    } else {
                        Object d = r.opt("detail");
                        sonuc.put("ok", false).put("hata", (d instanceof String ? d : r.optInt("_kod") >= 500 ? "Sunucu şu an kapalı. Biraz sonra dene." : "Kullanıcı adı ya da parola yanlış.") + " (kod " + r.optInt("_kod") + ")");
                    }
                } catch (Exception e) {
                    try { sonuc.put("ok", false).put("hata", "İnternete bağlanılamadı (" + e.getClass().getSimpleName() + ")."); } catch (Exception ignored) { }
                }
                String js = "window.girisSonuc && girisSonuc(" + sonuc + ")";
                w.post(() -> w.evaluateJavascript(js, null));
            }).start();
        }
        @JavascriptInterface public void cikisYap() {
            String oturum = ayar().getString(GozlukServis.OTURUM, null);
            boolean test = ayar().getBoolean(GozlukServis.SANAL, false);
            String ana = ayar().getString(GozlukServis.OTURUM_ANA, null);
            ayar().edit().putString(GozlukServis.CIKIS, ana == null ? "" : ana)   // aynı Remi oturumu gözlüğe geri kopyalanmasın
                    .remove(GozlukServis.OTURUM).remove(GozlukServis.OTURUM_ANA).remove(KULLANICI).putBoolean(YONETICI, false).apply();
            if (test) runOnUiThread(() -> testAyarla(false));
            if (oturum != null) new Thread(() -> { try { istek("/auth/logout", "POST", "{}", oturum); } catch (Exception ignored) { } }).start();
            hesapCiz();
        }
        @JavascriptInterface public String kapaliOzellikler() {
            Set<String> k = ayar().getStringSet(GozlukServis.KAPALI, null);
            return new JSONArray(k == null ? new ArrayList<String>() : new ArrayList<>(k)).toString();
        }
        @JavascriptInterface public void ozellikAyarla(int no, boolean ac) {
            Set<String> k = ayar().getStringSet(GozlukServis.KAPALI, null);
            Set<String> yeni = new HashSet<>(); if (k != null) yeni.addAll(k);
            if (ac) yeni.remove(Integer.toString(no)); else yeni.add(Integer.toString(no));
            ayar().edit().putStringSet(GozlukServis.KAPALI, yeni).commit();
            GozlukServis sv = GozlukServis.aktif; if (sv != null) runOnUiThread(() -> sv.ozellikDegisti(no));
        }
        @JavascriptInterface public void testAc(boolean ac) { runOnUiThread(() -> testAyarla(ac)); }
        /** Verilmiş izin uygulamadan geri alınamaz: Android'in izin ekranını açar. */
        @JavascriptInterface public void izinAyarAc(String ne) {
            runOnUiThread(() -> {
                try {
                    if ("bildirim".equals(ne)) startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS));
                    else startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, android.net.Uri.fromParts("package", getPackageName(), null)));
                } catch (Exception ignored) { }
                Toast.makeText(GozlukAyar.this, "bildirim".equals(ne) ? "Remi'nin bildirim erişimini kapat" : "İzinler'e gir ve kapatmak istediğini \"İzin verme\" yap", Toast.LENGTH_LONG).show();
            });
        }
        /** "Google ile devam et": kullanıcı açıkça giriş istiyor, çıkış işaretini kaldır ki Remi'deki oturum gelsin. */
        @JavascriptInterface public void remiIleGiris() { ayar().edit().remove(GozlukServis.CIKIS).commit(); remiAc(); }
        @JavascriptInterface public void remiAc() { runOnUiThread(() -> startActivity(new Intent(GozlukAyar.this, MainActivity.class))); }

        @JavascriptInterface public String uygulamalar() {
            Set<String> secili = ayar().getStringSet("okunan_uygulamalar", null);
            JSONArray l = new JSONArray();
            for (String[] u : UYGULAMALAR) {
                boolean kurulu;
                try { getPackageManager().getApplicationInfo(u[0], 0); kurulu = true; } catch (PackageManager.NameNotFoundException e) { kurulu = false; }
                if (!kurulu) continue;
                boolean sec = (secili == null ? GozlukServis.MESAJ_UYGULAMALARI : secili).contains(u[0]);
                try { l.put(new JSONObject().put("paket", u[0]).put("ad", u[1]).put("secili", sec)); } catch (Exception ignored) { }
            }
            return l.toString();
        }
        @JavascriptInterface public void uygulamaSec(String paket, boolean sec) {
            Set<String> s = ayar().getStringSet("okunan_uygulamalar", null);
            Set<String> yeni = new HashSet<>();
            yeni.addAll(s == null ? GozlukServis.MESAJ_UYGULAMALARI : s);
            if (sec) yeni.add(paket); else yeni.remove(paket);
            ayar().edit().putStringSet("okunan_uygulamalar", yeni).apply();
        }
    }
}
