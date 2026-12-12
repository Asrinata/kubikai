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
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.widget.Toast;

import org.json.JSONArray;
import org.json.JSONObject;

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
        w.loadUrl("file:///android_asset/gozluk/index.html");
        setContentView(w);
        getWindow().setStatusBarColor(0xFFFFFFFF); getWindow().setNavigationBarColor(0xFFFFFFFF);
        GozlukServis.baslat(this);
    }
    @Override protected void onResume() { super.onResume(); acik = this; yenile(); }
    @Override protected void onPause() { if (acik == this) acik = null; super.onPause(); }
    @Override protected void onDestroy() { w.destroy(); super.onDestroy(); }

    /** Servis bir şey değişince çağırır: ekran açıksa yenilensin. */
    static void yenile() {
        GozlukAyar a = acik;
        if (a != null) a.w.post(() -> a.w.evaluateJavascript("window.guncelle && guncelle()", null));
    }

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
        ayar().edit().putString(GozlukServis.ADRES, adres).apply();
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
        if (kod == IZIN) basla(); else yenile();
    }

    // ------------------------------------------------------------------ sayfa köprüsü
    class Kopru {
        @JavascriptInterface public String durum() {
            GozlukServis s = GozlukServis.aktif;
            JSONObject j = s != null ? s.durumJson() : new JSONObject();
            try { j.put("eslendi", ayar().getString(GozlukServis.ADRES, null) != null).put("servis", s != null); } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void esle() { runOnUiThread(GozlukAyar.this::esle); }
        @JavascriptInterface public void yenidenBaglan() { startService(new Intent(GozlukAyar.this, GozlukServis.class).setAction(GozlukServis.EYLEM_BAGLAN)); }
        @JavascriptInterface public void unut() {
            ayar().edit().remove(GozlukServis.ADRES).apply();
            stopService(new Intent(GozlukAyar.this, GozlukServis.class)); yenile();
        }

        @JavascriptInterface public String ayarlar() {
            SharedPreferences a = ayar(); JSONObject j = new JSONObject();
            try {
                for (String k : new String[]{"bildirim_oku", "arama_anons", "takvim_anons", "unutma", "pil_uyari", "remi_sesi", "sunucu_stt"}) j.put(k, a.getBoolean(k, true));
                j.put("rahatsiz_etme", a.getBoolean("rahatsiz_etme", false));
                j.put("dokun1", a.getString("dokun1", "tekrar")).put("dokun2", a.getString("dokun2", "muzik")).put("dokun3", a.getString("dokun3", "ozet"));
                j.put("ses", a.getInt("ses", 80)).put("mik", a.getInt("mik", 2)).put("hiz", a.getFloat("hiz", 1.05f));
            } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void anahtar(String ad, boolean deger) { ayar().edit().putBoolean(ad, deger).apply(); }
        @JavascriptInterface public void secim(String ad, String deger) { if (ad.startsWith("dokun")) ayar().edit().putString(ad, deger).apply(); }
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
                j.put("konum", checkSelfPermission(android.Manifest.permission.ACCESS_COARSE_LOCATION) == PackageManager.PERMISSION_GRANTED);
                j.put("anahtar", getSharedPreferences(KubitServis.AYARLAR, MODE_PRIVATE).getString(KubitServis.ANAHTAR, null) != null);
                j.put("oturum", ayar().getString(GozlukServis.OTURUM, null) != null);
            } catch (Exception ignored) { }
            return j.toString();
        }
        @JavascriptInterface public void bildirimIzni() { runOnUiThread(() -> startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS))); }
        @JavascriptInterface public void izinIste(String ne) {
            String izin = "takvim".equals(ne) ? android.Manifest.permission.READ_CALENDAR : android.Manifest.permission.ACCESS_COARSE_LOCATION;
            runOnUiThread(() -> requestPermissions(new String[]{izin}, IZIN + 1));
        }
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
