package com.asrin.kubik;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.RemoteInput;
import android.app.Service;
import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothGatt;
import android.bluetooth.BluetoothGattCallback;
import android.bluetooth.BluetoothGattCharacteristic;
import android.bluetooth.BluetoothGattDescriptor;
import android.bluetooth.BluetoothGattService;
import android.bluetooth.BluetoothManager;
import android.bluetooth.BluetoothProfile;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.database.Cursor;
import android.location.Address;
import android.location.Geocoder;
import android.location.Location;
import android.location.LocationManager;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioRecord;
import android.media.AudioTrack;
import android.media.MediaRecorder;
import android.media.ToneGenerator;
import android.media.Ringtone;
import android.media.RingtoneManager;
import android.media.session.MediaController;
import android.media.session.MediaSessionManager;
import android.media.session.PlaybackState;
import android.os.BatteryManager;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.ParcelFileDescriptor;
import android.provider.CalendarContract;
import android.service.notification.StatusBarNotification;
import android.speech.RecognitionListener;
import android.speech.RecognizerIntent;
import android.speech.SpeechRecognizer;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Calendar;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Remi Gözlük köprüsü (ekransız gözlük, ESP32-C3). Gözlüğe BLE ile bağlı kalır; ses de Bluetooth'tan gelir/gider.
 *
 * Akış: gözlükte sapa basılı tut -> mikrofon sesi (ADPCM) gelir -> yazıya çevrilir (önce Remi sunucusu, olmazsa Android'in
 * tanıyıcısı) -> önce telefondaki hızlı komutlara bakılır (saat, hatırlat, not, hava, müzik, bildirim, cevap ver, çeviri…),
 * değilse Remi'ye sorulur -> cevap seslendirilir (Remi sesi ya da Android TTS) -> ADPCM olarak gözlüğe gider.
 *
 * Gözlük -> telefon satırları: KAYIT:BASLA, KAYIT:BITTI|neden, DOKUN:1-3, PIL:mV|yüzde|sürüm, CALMA:BITTI, CALMA:KESILDI
 * Telefon -> gözlük: CAL:BASLA, CAL:BITTI, DUR, BIP:1-5, SES:0-100, MIK:0-4, DINLE, DINLEME, DURUM, BUL, KAPAN
 *
 * Kameralı gözlük (v2, gozluk/KAMERA_PLAN.md bölüm 5): 0005 karakteristiği varsa kamera vardır. Telefon FOTO[:QVGA|:SVGA] yazar,
 * gözlük FOTO+ bayt crc32 → 0005'ten parçalar → FOTO. (ya da FOTO! neden) gönderir. Telefon FOTODOKUN:n ile "Fotoğraf çek"
 * atanmış dokunuşu bildirir; o dokunuşta gözlük DOKUN:n yerine FOTO:DOKUN + FOTO+ gönderir.
 * Yeni kart (müzik + arama): KAYDIR:ILERI|GERI|ses (ses gözlükte değişti), TAKILI:0|1, ESLES (kulaklık eşleşmesi),
 * FOTO! ARAMA, KAYIT:BITTI|ARAMA|HATA. Eski gözlük bunları göndermez. 0005 yoksa (eski gözlük) kamera özellikleri
 * gizlenir, "ne görüyorsun" gibi sözler eskisi gibi Remi'ye yazı olarak gider.
 */
public class GozlukServis extends Service {
    static final String AYARLAR = "gozluk", ADRES = "adres", OTURUM = "oturum", SANAL = "sanal";
    /** Gözlük uygulamasında açılan oturum önce; yoksa ana Remi uygulamasınınki. */
    static final String OTURUM_ANA = "oturum_ana", CIKIS = "cikis_oturum";
    /** Remi uygulamasının oturumunu gözlüğe yazar; gözlükte çıkış yapılmışsa aynı oturumu geri getirmez (Remi'de yeniden girince gelir). */
    static void anaOturumYaz(android.content.Context c, String t) {
        android.content.SharedPreferences a = c.getSharedPreferences(AYARLAR, android.content.Context.MODE_PRIVATE);
        if (t == null || t.isEmpty() || "null".equals(t)) { a.edit().remove(OTURUM_ANA).remove(CIKIS).commit(); return; }
        if (t.equals(a.getString(CIKIS, null))) return;
        a.edit().putString(OTURUM_ANA, t).remove(CIKIS).commit();
    }
    static String oturumAl(android.content.SharedPreferences a) { String t = a.getString(OTURUM, null); return t != null ? t : a.getString(OTURUM_ANA, null); }
    private static final UUID SERVIS = UUID.fromString("5e3a0001-7265-6d69-2d67-6f7a6c756b00");
    private static final UUID KONTROL = UUID.fromString("5e3a0002-7265-6d69-2d67-6f7a6c756b00");
    private static final UUID SES_UP = UUID.fromString("5e3a0003-7265-6d69-2d67-6f7a6c756b00");
    private static final UUID SES_DN = UUID.fromString("5e3a0004-7265-6d69-2d67-6f7a6c756b00");
    private static final UUID FOTO = UUID.fromString("5e3a0005-7265-6d69-2d67-6f7a6c756b00");
    /** Kamera ayarları: kamera (varsayılan kapalı), çözünürlük QVGA/VGA/SVGA, fotoğrafları telefonda sakla (varsayılan kapalı). */
    /** Yeni kart (TAKILI/KAYDIR gönderen): kulaklık eşleşmesi düğmesi için. Çıkarınca sustur: varsayılan açık. */
    static final String YENI_KART = "yeni_kart", CIKARINCA_SUS = "cikarinca_sus";
    private Boolean takili;                       // null: bilinmiyor (eski gözlük)
    private long sesGosterSonu, eslesmeSonu;
    private boolean pilBitti;
    /** KAPANIYOR:PIL: süren okuma, kayıt ve fotoğraf sessizce biter; yazı bağlantı kopunca da kalır. */
    private void pilBittiGeldi() {
        pilBitti = true;
        calmaNo++; caliyor = false; if (tts != null) tts.stop(); bekleyenKonusma.clear();   // gözlüğe DUR yazmaya gerek yok, uyuyor
        kayit = null; kayitTelefondan = false;
        if (fotoIs != null) { fotoIs = null; ana.removeCallbacks(fotoBekci); }
        onayIs = null;
        durum(GozlukSatir.PIL_BITTI);
    }
    private void yeniKart() { if (!acik(YENI_KART, false)) ayar().edit().putBoolean(YENI_KART, true).apply(); }
    /** "Müzik ve arama için eşleştir": gözlük 2 dakika kulaklık olarak görünür. */
    boolean eslesmeBaslat() {
        if (!bagli || sanal) return false;
        yaz("ESLES"); eslesmeSonu = System.currentTimeMillis() + GozlukSatir.ESLESME_MS;
        return true;
    }
    static final String KAMERA = "kamera", KAMERA_COZ = "kamera_coz", FOTO_SAKLA = "foto_sakla", KAMERALI = "kamerali_gozluk";
    private static final UUID CCCD = UUID.fromString("00002902-0000-1000-8000-00805f9b34fb");
    static final String SUNUCU = "https://kubik-ai.asrinatayilmazok.workers.dev";
    private static final String KANAL = "gozluk", UYARI = "gozluk_uyari";
    static final String EYLEM_BAGLAN = "com.asrin.kubik.GOZLUK_BAGLAN", EYLEM_HATIRLAT = "com.asrin.kubik.GOZLUK_HATIRLAT";
    private static final Locale TR = new Locale("tr", "TR");
    static final Set<String> MESAJ_UYGULAMALARI = new HashSet<>(Arrays.asList("com.whatsapp", "com.whatsapp.w4b",
            "org.telegram.messenger", "com.google.android.apps.messaging", "com.samsung.android.messaging", "com.instagram.android",
            "com.discord", "com.microsoft.teams", "com.Slack", "com.google.android.gm"));

    static GozlukServis aktif;
    final Handler ana = new Handler(Looper.getMainLooper());

    // ---- Bluetooth ----
    private BluetoothGatt gatt;
    private BluetoothGattCharacteristic kontrolKar, sesUpKar, sesDnKar, fotoKar;
    private boolean bagli, kameraVar;
    long bagliZaman; private long bekleme = 3000;
    private static final class Is { BluetoothGattCharacteristic k; BluetoothGattDescriptor d; byte[] v; int tip; }
    private final ArrayDeque<Is> isler = new ArrayDeque<>();   // Android aynı anda tek GATT işi yapar
    private boolean isMesgul;
    int gozPil = -1, gozMv = -1; String gozSurum = ""; private boolean pilUyarildi;

    // ---- kayıt / çalma ----
    private ByteArrayOutputStream kayit;
    private boolean kayitTelefondan; private int sessizPaket, sesliPaket;
    private int calmaNo; private boolean caliyor;
    private TextToSpeech tts; private boolean ttsHazir;
    String sonCevap = ""; private String durumYazi = "Bağlanıyor…";
    private final ArrayDeque<String> bekleyenKonusma = new ArrayDeque<>();

    // ---- bildirim / arama / onay ----
    static final class Bildirim { String paket, uygulama, kim, metin; Notification.Action cevap; long zaman; }
    final ArrayDeque<Bildirim> bildirimler = new ArrayDeque<>();
    private Notification aramaBildirimi; private boolean aramaVar;
    private Runnable onayIs; private long onaySonu;
    private Ringtone zil;
    private String ceviriDil = null;                  // null: çeviri modu kapalı
    private final Set<Long> anonsEdilen = new HashSet<>();
    private Runnable ertelenen;                       // dokunuşla iptal edilebilen iş (ör. arama)
    Yetenekler yetenek;

    // ---- sanal (deneme) gözlük: mikrofon ve hoparlör telefonun kendisi ----
    private boolean sanal; private volatile boolean sanalKayitta;
    private AudioTrack sanalIz; private ToneGenerator ton;
    private int sanalPil = 86, sanalDakika;

    static void baslat(Context c) {
        SharedPreferences a = c.getSharedPreferences(AYARLAR, MODE_PRIVATE);
        if (a.getString(ADRES, null) == null && !a.getBoolean(SANAL, false)) return;
        Intent i = new Intent(c, GozlukServis.class);
        if (Build.VERSION.SDK_INT >= 26) c.startForegroundService(i); else c.startService(i);
    }

    SharedPreferences ayar() { return getSharedPreferences(AYARLAR, MODE_PRIVATE); }
    boolean acik(String ad, boolean varsayilan) { return ayar().getBoolean(ad, varsayilan); }
    /** Uygulamadaki 100 özellik listesinden kapatılanlar (numara olarak). */
    static final String KAPALI = "kapali_ozellik";
    static boolean ozAcik(android.content.SharedPreferences a, int no) { java.util.Set<String> k = a.getStringSet(KAPALI, null); return k == null || !k.contains(Integer.toString(no)); }
    boolean ozAcik(int no) { return ozAcik(ayar(), no); }

    @Override public void onCreate() {
        super.onCreate();
        aktif = this;
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(KANAL, "Remi Gözlük", NotificationManager.IMPORTANCE_LOW));
        nm.createNotificationChannel(new NotificationChannel(UYARI, "Remi Gözlük uyarıları", NotificationManager.IMPORTANCE_HIGH));
        if (Build.VERSION.SDK_INT >= 29) startForeground(2, bildirim(), ServiceInfo.FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE);
        else startForeground(2, bildirim());
        tts = new TextToSpeech(this, d -> { ttsHazir = d == TextToSpeech.SUCCESS; if (ttsHazir) tts.setLanguage(TR); });
        yetenek = new Yetenekler(this); yetenek.baslat();
        baglan();
        ana.postDelayed(dakikalik, 20_000);
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        String e = intent == null ? null : intent.getAction();
        if (EYLEM_BAGLAN.equals(e)) { kapat(); bekleme = 3000; baglan(); }
        else if (EYLEM_HATIRLAT.equals(e)) hatirlatmaCal(intent.getLongExtra("id", 0), intent.getStringExtra("metin"));
        return START_STICKY;
    }

    @Override public void onDestroy() {
        aktif = null; ana.removeCallbacksAndMessages(null); kapat();
        if (yetenek != null) yetenek.bitir();
        if (tts != null) tts.shutdown();
        if (ton != null) ton.release();
        zilDurdur();
        super.onDestroy();
    }
    @Override public IBinder onBind(Intent i) { return null; }

    private Notification bildirim() {
        Intent ac = new Intent(this, GozlukAyar.class);
        PendingIntent pi = PendingIntent.getActivity(this, 0, ac, PendingIntent.FLAG_IMMUTABLE);
        PendingIntent baglanPi = PendingIntent.getService(this, 1, new Intent(this, GozlukServis.class).setAction(EYLEM_BAGLAN), PendingIntent.FLAG_IMMUTABLE);
        String metin = durumYazi + (bagli && Boolean.FALSE.equals(takili) ? " · çıkarıldı" : "") + (bagli && gozPil >= 0 ? " · pil %" + gozPil : "");
        return new Notification.Builder(this, KANAL).setSmallIcon(android.R.drawable.stat_sys_data_bluetooth)
                .setContentTitle("Remi Gözlük").setContentText(metin).setContentIntent(pi).setOngoing(true)
                .addAction(new Notification.Action.Builder(null, "Yeniden bağlan", baglanPi).build()).build();
    }
    private void durum(String yazi) {
        if (pilBitti && !bagli) yazi = GozlukSatir.PIL_BITTI;   // KAPANIYOR:PIL sonrası: yeniden bağlanana kadar bu yazı kalsın
        durumYazi = yazi;
        getSystemService(NotificationManager.class).notify(2, bildirim());
        GozlukAyar.yenile();
    }
    void uyari(String baslik, String metin) {
        getSystemService(NotificationManager.class).notify((int) (System.currentTimeMillis() % 100000) + 200,
                new Notification.Builder(this, UYARI).setSmallIcon(android.R.drawable.stat_notify_error).setContentTitle(baslik)
                        .setContentText(metin).setAutoCancel(true).build());
    }

    // ======================================================================== Bluetooth
    private void baglan() {
        if (ayar().getBoolean(SANAL, false)) { sanalBaslat(); return; }
        String adres = ayar().getString(ADRES, null);
        if (adres == null) { durum("Eşli gözlük yok"); return; }
        try {
            BluetoothDevice cihaz = getSystemService(BluetoothManager.class).getAdapter().getRemoteDevice(adres);
            durum("Bağlanıyor…");
            gatt = cihaz.connectGatt(this, false, gc, BluetoothDevice.TRANSPORT_LE);
        } catch (SecurityException | IllegalArgumentException e) { durum("Bluetooth izni yok"); }
    }
    private void kapat() {
        if (sanal) { sanalKayitta = false; sanalDur(); sanal = false; }
        isler.clear(); isMesgul = false; bagli = false;
        kontrolKar = sesUpKar = sesDnKar = fotoKar = null; kameraVar = false; takili = null; eslesmeSonu = 0;
        if (fotoIs != null) { fotoIs = null; ana.removeCallbacks(fotoBekci); }
        if (gatt != null) { try { gatt.disconnect(); gatt.close(); } catch (SecurityException ignored) { } gatt = null; }
    }
    private void yenidenDene() {
        ana.removeCallbacks(yenidenBaglan);
        if (!ozAcik(76)) { durum("Bağlantı yok · yeniden bağlanma kapalı"); return; }
        ana.postDelayed(yenidenBaglan, bekleme);
        bekleme = Math.min(bekleme * 2, pilBitti ? 60_000 : 20_000);   // pili bitmiş gözlüğü daha seyrek ara
    }
    private final Runnable yenidenBaglan = () -> { kapat(); baglan(); };

    private final BluetoothGattCallback gc = new BluetoothGattCallback() {
        @Override public void onConnectionStateChange(BluetoothGatt g, int durumKod, int yeni) {
            ana.post(() -> {
                if (g != gatt) return;
                if (yeni == BluetoothProfile.STATE_CONNECTED) {
                    try { g.requestMtu(247); } catch (SecurityException ignored) { }
                } else if (yeni == BluetoothProfile.STATE_DISCONNECTED) {
                    boolean uzunSure = bagli && System.currentTimeMillis() - bagliZaman > 5 * 60_000;
                    kapat(); durum(pilBitti ? GozlukSatir.PIL_BITTI : "Bağlantı yok · yeniden deneniyor");   // pil yazısı yeniden bağlanınca kalkar
                    if (uzunSure && !pilBitti && acik("unutma", true)) uyari("Gözlüğü unuttun mu?", "Remi Gözlük ile bağlantı koptu");
                    caliyor = false;
                    yenidenDene();
                }
            });
        }
        @Override public void onMtuChanged(BluetoothGatt g, int mtu, int s) {
            ana.post(() -> { try { if (g == gatt) g.discoverServices(); } catch (SecurityException ignored) { } });
        }
        @Override public void onServicesDiscovered(BluetoothGatt g, int s) {
            ana.post(() -> {
                if (g != gatt) return;
                BluetoothGattService sv = g.getService(SERVIS);
                if (sv == null) { durum("Bu cihaz Remi Gözlük değil"); return; }
                kontrolKar = sv.getCharacteristic(KONTROL); sesUpKar = sv.getCharacteristic(SES_UP); sesDnKar = sv.getCharacteristic(SES_DN);
                try { g.requestConnectionPriority(BluetoothGatt.CONNECTION_PRIORITY_HIGH); } catch (SecurityException ignored) { }
                fotoKar = sv.getCharacteristic(FOTO); kameraVar = fotoKar != null;   // eski (kamerasız) gözlükte yok
                ayar().edit().putBoolean(KAMERALI, kameraVar).apply();               // bağlantı yokken de ayarlar görünsün diye
                abone(kontrolKar); abone(sesUpKar); abone(fotoKar);
                bagli = true; bagliZaman = System.currentTimeMillis(); bekleme = 3000;
                yaz("SES:" + ayar().getInt("ses", 80)); yaz("MIK:" + mikDegeri()); yaz("UYKU:" + (ozAcik(77) ? 1 : 0)); yaz("DURUM");
                fotoDokunGonder();
                pilBitti = false;
                durum("Bağlı");
            });
        }
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic k, byte[] v) { gelen(k, v); }
        @SuppressWarnings("deprecation")
        @Override public void onCharacteristicChanged(BluetoothGatt g, BluetoothGattCharacteristic k) { gelen(k, k.getValue()); }
        @Override public void onCharacteristicWrite(BluetoothGatt g, BluetoothGattCharacteristic k, int s) { ana.post(GozlukServis.this::isBitti); }
        @Override public void onDescriptorWrite(BluetoothGatt g, BluetoothGattDescriptor d, int s) { ana.post(GozlukServis.this::isBitti); }
    };

    private void gelen(BluetoothGattCharacteristic k, byte[] v) {
        if (v == null) return;
        byte[] kopya = v.clone();
        if (SES_UP.equals(k.getUuid())) ana.post(() -> sesGeldi(kopya));
        else if (KONTROL.equals(k.getUuid())) ana.post(() -> satirGeldi(new String(kopya, StandardCharsets.UTF_8).trim()));
        else if (FOTO.equals(k.getUuid())) ana.post(() -> fotoParca(kopya));
    }

    private void abone(BluetoothGattCharacteristic k) {
        if (k == null) return;
        try { gatt.setCharacteristicNotification(k, true); } catch (SecurityException ignored) { }
        BluetoothGattDescriptor d = k.getDescriptor(CCCD);
        if (d == null) return;
        Is is = new Is(); is.d = d; is.v = BluetoothGattDescriptor.ENABLE_NOTIFICATION_VALUE; isler.add(is); isCalistir();
    }
    /** Gözlüğe metin satırı. */
    void yaz(String satir) {
        if (sanal) { sanalKomut(satir); return; }
        if (kontrolKar == null) return;
        Is is = new Is(); is.k = kontrolKar; is.v = satir.getBytes(StandardCharsets.UTF_8); is.tip = BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT;
        isler.add(is); isCalistir();
    }
    private void sesYaz(byte[] paket) {
        if (sesDnKar == null) return;
        Is is = new Is(); is.k = sesDnKar; is.v = paket; is.tip = BluetoothGattCharacteristic.WRITE_TYPE_NO_RESPONSE;
        isler.add(is); isCalistir();
    }
    private void isBitti() { isMesgul = false; isCalistir(); }
    @SuppressWarnings("deprecation")
    private void isCalistir() {
        if (isMesgul || gatt == null) return;
        Is is = isler.poll();
        if (is == null) return;
        boolean tamam;
        try {
            if (is.d != null) {
                if (Build.VERSION.SDK_INT >= 33) tamam = gatt.writeDescriptor(is.d, is.v) == BluetoothGatt.GATT_SUCCESS;
                else { is.d.setValue(is.v); tamam = gatt.writeDescriptor(is.d); }
            } else if (Build.VERSION.SDK_INT >= 33) tamam = gatt.writeCharacteristic(is.k, is.v, is.tip) == BluetoothGatt.GATT_SUCCESS;
            else { is.k.setWriteType(is.tip); is.k.setValue(is.v); tamam = gatt.writeCharacteristic(is.k); }
        } catch (SecurityException e) { tamam = false; }
        if (tamam) { isMesgul = true; ana.postDelayed(bekci, 1500); }
        else ana.postDelayed(this::isCalistir, 20);   // yığın doluysa biraz sonra
    }
    private final Runnable bekci = () -> { if (isMesgul) { isMesgul = false; isCalistir(); } };   // geri çağrı kaybolursa takılma

    boolean bagliMi() { return bagli; }

    // ======================================================================== gözlükten gelenler
    private void satirGeldi(String s) {
        if (s.equals("KAYIT:BASLA")) {
            if (!ozAcik(1) && !kayitTelefondan) { kayit = null; yaz("DINLEME"); konus("Basılı tut konuş kapalı. Uygulamadan açabilirsin."); return; }
            sustur(false);
            kayit = new ByteArrayOutputStream(); sessizPaket = sesliPaket = 0;
            durum("Dinliyor…");
        } else if (s.startsWith("KAYIT:BITTI")) {
            ByteArrayOutputStream k = kayit; kayit = null; kayitTelefondan = false;
            String neden = GozlukSatir.kayitCumlesi(GozlukSatir.kayitNedeni(s));
            if (neden != null) {                              // FOTO: fotoğraf için kesildi; ARAMA/HATA: yeni kart, yarım sesi yazıya çevirme
                durum("Bağlı");
                if (!neden.isEmpty()) { yaz("BIP:3"); konus(neden); }
                return;
            }
            durum("Bağlı");
            if (k == null || k.size() < 16000 * 2 * 4 / 10) { yaz("BIP:3"); return; }   // 0.4 sn'den kısa
            byte[] b = k.toByteArray(); short[] pcm = new short[b.length / 2];
            java.nio.ByteBuffer.wrap(b).order(java.nio.ByteOrder.LITTLE_ENDIAN).asShortBuffer().get(pcm);
            yaziyaCevir(pcm);
        } else if (s.startsWith("KAYDIR:")) {               // yeni kart: kaydırınca ses gözlükte değişti, telefon yalnız kaydeder
            int[] k = GozlukSatir.kaydir(s);
            if (k != null) { yeniKart(); ayar().edit().putInt("ses", k[1]).apply(); sesGosterSonu = System.currentTimeMillis() + 2500; GozlukAyar.yenile(); }
        } else if (s.startsWith("KAPANIYOR:")) {            // yeni kart: pil bitti, ~0,3 sn sonra uyur
            if ("PIL".equals(GozlukSatir.kapaniyor(s))) pilBittiGeldi();
        } else if (s.startsWith("TAKILI:")) {
            Boolean t = GozlukSatir.takili(s);
            if (t != null) { yeniKart(); takili = t; if (!t && acik(CIKARINCA_SUS, true) && (caliyor || !bekleyenKonusma.isEmpty())) sustur(false); durum(durumYazi); }
        } else if (s.startsWith("FOTO+")) fotoBasladi(s);
        else if (s.equals("FOTO.")) ana.postDelayed(this::fotoBitti, 120);   // kuyrukta kalmış son parçalar önce işlensin
        else if (s.startsWith("FOTO!")) fotoGozlukHatasi(FotoBirlestirici.hataNedeni(s));
        else if (s.equals("FOTO:DOKUN")) fotoDokunustan();
        else if (s.startsWith("DOKUN:")) hareket(s.substring(6));
        else if (s.startsWith("PIL:")) {
            String[] p = s.substring(4).split("\\|");
            try { gozMv = Integer.parseInt(p[0]); gozPil = Integer.parseInt(p[1]); gozSurum = p.length > 2 ? p[2] : ""; } catch (Exception ignored) { }
            if (gozPil >= 0 && gozPil <= 15 && !pilUyarildi && acik("pil_uyari", true)) { pilUyarildi = true; konus("Gözlük pili yüzde " + gozPil + ". Şarja takmayı unutma."); }
            if (gozPil > 25) pilUyarildi = false;
            durum(durumYazi);
        } else if (s.equals("CALMA:BITTI") || s.equals("CALMA:KESILDI")) {
            caliyor = false;
            if (!bekleyenKonusma.isEmpty()) ana.postDelayed(() -> { if (!caliyor && !bekleyenKonusma.isEmpty()) konus(bekleyenKonusma.poll()); }, 400);
        }
    }

    private void sesGeldi(byte[] paket) { if (kayit != null) pcmGeldi(Adpcm.coz(paket)); }
    private void pcmGeldi(short[] pcm) {
        if (kayit == null) return;
        long enerji = 0;
        for (short o : pcm) { kayit.write(o & 0xFF); kayit.write((o >> 8) & 0xFF); enerji += (long) o * o; }
        if (kayitTelefondan && pcm.length > 0) {                // dokun-konuş: sessizlikte kendiliğinden bitir
            double rms = Math.sqrt((double) enerji / pcm.length);
            if (rms > 900) { sesliPaket++; sessizPaket = 0; } else sessizPaket++;
            if ((sesliPaket > 3 && sessizPaket > 40) || (sesliPaket == 0 && sessizPaket > 200)) { kayitTelefondan = false; yaz("DINLEME"); }
        }
    }

    /** Uygulamadan ya da tek dokunuştan: gözlük dinlemeye başlasın, susunca kendi bitsin. */
    void dinle() { if (!bagli) return; kayitTelefondan = true; yaz("DINLE"); }

    private void hareket(String n) {
        if (fotoIs != null) return;                       // fotoğraf gelirken (gözlük 2 dokunuşla kendi başlatmış olabilir) dokunuşları yok say
        if (ertelenen != null) { ana.removeCallbacks(ertelenen); ertelenen = null; konus("Vazgeçtim."); return; }
        if (aramaVar) {                                   // çalan arama: 1 sessize al, 2 reddet
            if ("1".equals(n) && ozAcik(50)) { aramaSessiz(); konus("Sessize alındı"); }
            else if ("2".equals(n) && ozAcik(51)) { aramaReddet(); konus("Reddedildi"); }
            return;
        }
        if (onayIs != null && System.currentTimeMillis() < onaySonu && "2".equals(n)) { Runnable r = onayIs; onayIs = null; r.run(); return; }
        if (zil != null) { zilDurdur(); return; }
        if (caliyor && "1".equals(n) && ozAcik(9)) { sustur(true); return; }
        String eylem = !ozAcik(78) ? ("1".equals(n) ? "tekrar" : "2".equals(n) ? "muzik" : "ozet") : ayar().getString("dokun" + n, "1".equals(n) ? "tekrar" : "2".equals(n) ? "muzik" : "ozet");
        switch (eylem) {
            case "dinle": if (ozAcik(10)) dinle(); break;
            case "tekrar": if (ozAcik(7)) konus(sonCevap.isEmpty() ? "Henüz bir şey sormadın. Konuşmak için sapa basılı tut." : sonCevap); break;
            case "muzik": muzik("oynat"); break;
            case "ozet": konus(ozet()); break;
            case "bildirim": bildirimleriOku(); break;
            case "foto": { String r = kameraKomutu("gor", "Ne görüyorsun?"); if (r != null && !r.isEmpty()) konus(r); break; }
            default: break;
        }
    }

    // ======================================================================== konuşma -> yazı
    private void yaziyaCevir(short[] pcm) {
        durum("Anlıyor…");
        String oturum = oturumAl(ayar());
        if (oturum != null && acik("sunucu_stt", true)) {
            arkada(() -> {
                String metin = null;
                try {
                    HttpURLConnection c = baglanti("/api/ses/stt?dil=tr", oturum);
                    c.setRequestProperty("Content-Type", "audio/wav"); c.setRequestProperty("X-Kubik-Request", "1");
                    c.setRequestMethod("POST"); c.setDoOutput(true);
                    try (OutputStream o = c.getOutputStream()) { o.write(Adpcm.wavYaz(pcm)); }
                    if (c.getResponseCode() == 200) metin = new JSONObject(new String(oku(c.getInputStream()), StandardCharsets.UTF_8)).optString("yazi", "");
                } catch (Exception ignored) { }
                String m = metin;
                ana.post(() -> { if (m != null) { if (m.trim().isEmpty()) anlamadim(); else komut(m.trim()); } else androidTanima(pcm); });
            });
        } else androidTanima(pcm);
    }

    private void androidTanima(short[] pcm) {
        if (Build.VERSION.SDK_INT < 33 || !SpeechRecognizer.isRecognitionAvailable(this)) {
            konus("Konuşmayı yazıya çeviremedim. Remi uygulamasında bir kez giriş yap ya da Android 13 ve üstü gerekli.");
            return;
        }
        try {
            ParcelFileDescriptor[] boru = ParcelFileDescriptor.createPipe();
            arkada(() -> {
                try (OutputStream o = new ParcelFileDescriptor.AutoCloseOutputStream(boru[1])) {
                    byte[] b = new byte[pcm.length * 2];
                    java.nio.ByteBuffer.wrap(b).order(java.nio.ByteOrder.LITTLE_ENDIAN).asShortBuffer().put(pcm);
                    o.write(b);
                } catch (Exception ignored) { }
            });
            SpeechRecognizer sr = SpeechRecognizer.createSpeechRecognizer(this);
            Intent i = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                    .putExtra(RecognizerIntent.EXTRA_LANGUAGE, "tr-TR")
                    .putExtra(RecognizerIntent.EXTRA_AUDIO_SOURCE, boru[0])
                    .putExtra(RecognizerIntent.EXTRA_AUDIO_SOURCE_CHANNEL_COUNT, 1)
                    .putExtra(RecognizerIntent.EXTRA_AUDIO_SOURCE_ENCODING, AudioFormat.ENCODING_PCM_16BIT)
                    .putExtra(RecognizerIntent.EXTRA_AUDIO_SOURCE_SAMPLING_RATE, 16000);
            sr.setRecognitionListener(new RecognitionListener() {
                @Override public void onResults(Bundle b) {
                    ArrayList<String> l = b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
                    sr.destroy();
                    if (l == null || l.isEmpty() || l.get(0).trim().isEmpty()) anlamadim(); else komut(l.get(0).trim());
                }
                @Override public void onError(int hata) { sr.destroy(); anlamadim(); }
                @Override public void onReadyForSpeech(Bundle b) { }
                @Override public void onBeginningOfSpeech() { }
                @Override public void onRmsChanged(float r) { }
                @Override public void onBufferReceived(byte[] b) { }
                @Override public void onEndOfSpeech() { }
                @Override public void onPartialResults(Bundle b) { }
                @Override public void onEvent(int t, Bundle b) { }
            });
            sr.startListening(i);
        } catch (Exception e) { anlamadim(); }
    }
    private void anlamadim() { durum("Bağlı"); yaz("BIP:3"); konus("Anlayamadım, bir daha söyler misin?"); }

    // ======================================================================== komutlar
    /** Uygulamadaki yazı kutusu da buraya gelir. */
    void komut(String soru) {
        durum("Bağlı");
        String s = soru.toLowerCase(TR).replaceAll("[?!.,]", " ").replaceAll("\\s+", " ").trim();
        String yerel = ceviriDil != null && !s.startsWith("çeviri") ? null : hizliKomut(s, soru);
        if (yerel != null) { if (!yerel.isEmpty()) { gecmisEkle(soru, yerel); konus(yerel); } return; }
        if (ceviriDil != null) { cevir(soru); return; }
        remiyeSor(soru, null, null);
    }

    /** Telefonda hemen yapılabilenler. Cevap ya da (kendi konuşuyorsa) "" döner; Remi'ye gidecekse null. */
    private String hizliKomut(String s, String asil) {
        String tur = GorselSoru.tur(s);
        if (tur != null) { String k = kameraKomutu(tur, asil); if (k != null) return k; }   // kamerasız gözlükte eskisi gibi Remi'ye gider
        String y = yetenek.komut(s, asil);
        if (y != null) return y;
        Calendar c = Calendar.getInstance();
        if (ozAcik(22) && s.matches(".*(saat kaç|saati söyle).*")) return "Saat " + new SimpleDateFormat("HH:mm", TR).format(c.getTime());
        if (ozAcik(22) && s.matches(".*(bugün günlerden ne|tarih ne|bugünün tarihi|bugün ayın kaçı).*")) return new SimpleDateFormat("d MMMM EEEE", TR).format(c.getTime());
        if (ozAcik(66) && s.matches(".*(pil|şarj).*(kaç|ne durumda|durumu|yüzde).*") || s.equals("pil") || s.equals("şarj")) return pilDurumu();
        if (s.matches(".*(neler yapabilirsin|ne yapabilirsin|yardım).*")) return "Bana her şeyi sorabilirsin. Ayrıca: günaydın, hatırlatıcı, alarm, kronometre, not al, anahtarlarım nerede, hava, yarın yağmur var mı, "
                + "neredeyim, arabamı park ettim, eve yol tarifi, annemi ara, Ali'ye mesaj at, kim aradı, bildirimleri oku ya da özetle, müzik, 10 saniye geri sar, "
                + "hesap ve birim çevirme, dolar kaç, Londra'da saat kaç, kaç adım attım, feneri aç, odak modu, çeviri modu, telefonumu bul. Uygulamada yüz özelliğin hepsi listeli.";
        if (ozAcik(7) && s.matches(".*(tekrar et|ne dedin|tekrarla).*")) return sonCevap.isEmpty() ? "Henüz bir şey söylemedim." : sonCevap;
        // hatırlatıcı ve zamanlayıcı
        if ((s.contains("hatırlat") || s.contains("zamanlayıcı") || s.contains("alarm kur")) && ozAcik(s.contains("zamanlayıcı") ? 24 : 23)) return hatirlatici(s, asil);
        if (ozAcik(27) && s.matches(".*(hatırlatıcılarım|hatırlatmalarım).*")) return hatirlaticilariOku();
        // notlar
        Matcher m = Pattern.compile("^(not al|not et|kaydet|aklında tut|unutma)\\s*:?\\s*(.+)$").matcher(s);
        if (ozAcik(28) && m.find()) { notEkle(asil.substring(Math.min(asil.length(), asil.toLowerCase(TR).indexOf(m.group(1)) + m.group(1).length())).replaceFirst("^\\s*:?\\s*", "")); return "Not aldım."; }
        if (ozAcik(28) && s.matches(".*(notlarımı oku|notlarım neler|notlarım|notları oku).*")) return notlariOku();
        if (ozAcik(28) && s.matches(".*(notlarımı sil|notları sil|notları temizle).*")) { ayar().edit().putString("notlar", "[]").apply(); return "Notları sildim."; }
        // yer ve hava
        if (ozAcik(41) && s.matches(".*(neredeyim|nerdeyim|konumum|hangi sokaktayım|adresim).*")) { neredeyim(); return ""; }
        if (ozAcik(37) && s.matches(".*(hava|yağmur|derece|sıcaklık).*(nasıl|yağacak|kaç|var mı|durumu).*") || s.equals("hava durumu")) { hava(); return ""; }
        if (ozAcik(30) && s.matches(".*(takvim|bugün ne var|programım|sıradaki etkinlik|toplantım).*")) return takvimOzeti();
        // bildirim ve mesaj
        if (ozAcik(47) && s.matches(".*(bildirim|mesajları oku|son mesaj).*(oku|ne|neler|var mı).*") || s.equals("bildirimleri oku")) { bildirimleriOku(); return ""; }
        m = Pattern.compile("^(cevap ver|yanıtla|cevapla|cevap yaz|şunu yaz|yanıt ver)\\s*:?\\s*(.+)$").matcher(s);
        if (ozAcik(48) && m.find()) { int k = asil.toLowerCase(TR).indexOf(m.group(1)) + m.group(1).length(); return cevapHazirla(asil.substring(Math.min(asil.length(), k)).replaceFirst("^\\s*:?\\s*", "")); }
        if (ozAcik(55) && s.matches(".*(rahatsız etme|sessiz mod|bildirimleri sustur).*(aç|açık)?.*") && !s.contains("kapat")) { ayar().edit().putBoolean("rahatsiz_etme", true).apply(); return "Rahatsız etme açık. Bildirimleri okumayacağım."; }
        if (ozAcik(55) && s.matches(".*(rahatsız etme|sessiz mod).*kapat.*")) { ayar().edit().putBoolean("rahatsiz_etme", false).apply(); return "Rahatsız etme kapandı."; }
        // müzik
        if (ozAcik(59) && s.matches(".*(müziği|şarkıyı)?\\s*(durdur|duraklat).*") && (s.contains("müzik") || s.contains("şarkı"))) { muzik("dur"); return "Tamam."; }
        if (ozAcik(59) && s.matches(".*(müziği|şarkıyı) (aç|başlat|devam).*|.*müzik çal.*")) { muzik("cal"); return ""; }
        if (ozAcik(60) && s.matches(".*(sonraki|diğer|geç).*(şarkı|parça).*|.*şarkıyı geç.*")) { muzik("sonraki"); return ""; }
        if (ozAcik(60) && s.matches(".*(önceki).*(şarkı|parça).*")) { muzik("onceki"); return ""; }
        if (ozAcik(61) && s.matches(".*(ne çalıyor|bu şarkı ne|hangi şarkı).*")) return calanSarki();
        // gözlük sesi
        if (ozAcik(63) && s.matches(".*(sesi|sesini) (aç|yükselt|arttır|artır).*")) return sesAyarla(ayar().getInt("ses", 80) + 15);
        if (ozAcik(63) && s.matches(".*(sesi|sesini) (kıs|azalt|düşür).*")) return sesAyarla(ayar().getInt("ses", 80) - 15);
        // çeviri
        m = Pattern.compile("çeviri mod(u|unu)? (aç|başlat)?\\s*(ingilizce|almanca|fransızca|ispanyolca|italyanca|rusça|arapça|japonca|korece|çince)?").matcher(s);
        if (ozAcik(13) && s.contains("çeviri") && s.contains("kapat")) { ceviriDil = null; return "Çeviri modu kapandı."; }
        if (ozAcik(13) && m.find()) { String dil = m.group(3) == null ? "ingilizce" : m.group(3); ceviriDil = dil; return "Çeviri modu açık. Söylediklerini " + dil + "ye çevireceğim. Kapatmak için çeviriyi kapat de."; }
        // telefon ve gözlük
        if (ozAcik(65) && s.matches(".*(telefonumu bul|telefon nerede|telefonu çal).*")) { zilCal(); return ""; }
        if (ozAcik(81) && s.matches(".*(gözlüğü kapat|kendini kapat).*")) { konus("Görüşürüz."); ana.postDelayed(() -> yaz("KAPAN"), 2500); return ""; }
        return null;
    }

    String pilDurumu() {
        BatteryManager bm = getSystemService(BatteryManager.class);
        int tel = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY);
        return "Telefon yüzde " + tel + (bm.isCharging() ? ", şarj oluyor" : "") + ". Gözlük " + (gozPil >= 0 ? "yüzde " + gozPil : "pilini ölçemiyorum") + ".";
    }
    private String ozet() {
        String saat = new SimpleDateFormat("HH:mm", TR).format(new java.util.Date());
        String t = takvimSiradaki();
        return "Saat " + saat + ". " + pilDurumu() + (t == null ? "" : " Sıradaki: " + t + ".") + (bildirimler.isEmpty() ? "" : " " + bildirimler.size() + " yeni bildirim var.");
    }
    private String sesAyarla(int v) {
        v = Math.max(10, Math.min(100, v));
        ayar().edit().putInt("ses", v).apply(); yaz("SES:" + v);
        return "Ses yüzde " + v;
    }

    // ---------------------------------------------------------------- hatırlatıcı
    static int sayi(String s) {
        switch (s) {
            case "bir": return 1; case "iki": return 2; case "üç": return 3; case "dört": return 4; case "beş": return 5;
            case "altı": return 6; case "yedi": return 7; case "sekiz": return 8; case "dokuz": return 9; case "on": return 10;
            case "on beş": return 15; case "yirmi": return 20; case "otuz": return 30; case "kırk": return 40; case "elli": return 50;
            case "kırk beş": return 45; case "yarım": return -1;
            default: try { return Integer.parseInt(s); } catch (Exception e) { return 0; }
        }
    }
    private String hatirlatici(String s, String asil) {
        long zaman = 0; String kalan = s;
        Matcher m = Pattern.compile("(\\d+|bir|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on beş|on|yirmi|otuz|kırk beş|kırk|elli|yarım) ?(saniye|dakika|saat|gün)( sonra)?").matcher(s);
        Matcher a = Pattern.compile("saat (\\d{1,2})(?:[:. ](\\d{2}))?('?(d[ae]|t[ae]|da|de|ta|te))?").matcher(s);
        if (m.find()) {
            int n = sayi(m.group(1)); String b = m.group(2);
            long birim = "saniye".equals(b) ? 1000 : "dakika".equals(b) ? 60_000 : "saat".equals(b) ? 3_600_000 : 86_400_000;
            zaman = System.currentTimeMillis() + (n == -1 ? birim / 2 : (long) Math.max(1, n) * birim);
            kalan = s.replace(m.group(0), " ");
        } else if (a.find()) {
            Calendar c = Calendar.getInstance();
            c.set(Calendar.HOUR_OF_DAY, Integer.parseInt(a.group(1))); c.set(Calendar.MINUTE, a.group(2) == null ? 0 : Integer.parseInt(a.group(2))); c.set(Calendar.SECOND, 0);
            if (s.contains("yarın")) c.add(Calendar.DAY_OF_MONTH, 1);
            else if (c.getTimeInMillis() <= System.currentTimeMillis()) c.add(Calendar.DAY_OF_MONTH, 1);
            zaman = c.getTimeInMillis(); kalan = s.replace(a.group(0), " ");
        }
        if (zaman == 0) return "Ne zaman hatırlatayım? Örneğin: 10 dakika sonra çayı hatırlat.";
        String ne = kalan.replaceAll("\\b(bana|bunu|şunu|hatırlat|hatırlatır mısın|hatırlatıcı kur|zamanlayıcı|kur|alarm|sonra|yarın|lütfen|mısın|misin)\\b", " ").replaceAll("\\s+", " ").trim();
        if (s.contains("zamanlayıcı") && ne.isEmpty()) ne = "Zamanlayıcı bitti";
        if (ne.isEmpty()) ne = "Hatırlatma zamanı";
        long id = System.currentTimeMillis();
        try {
            JSONArray l = new JSONArray(ayar().getString("hatirlatici", "[]"));
            l.put(new JSONObject().put("id", id).put("zaman", zaman).put("metin", ne));
            ayar().edit().putString("hatirlatici", l.toString()).apply();
        } catch (Exception ignored) { }
        kur(id, zaman, ne);
        return "Tamam, " + new SimpleDateFormat(zaman - System.currentTimeMillis() > 86_400_000L ? "d MMMM HH:mm" : "HH:mm", TR).format(new java.util.Date(zaman)) + " için kurdum: " + ne;
    }
    private void kur(long id, long zaman, String metin) {
        Intent i = new Intent(this, GozlukServis.class).setAction(EYLEM_HATIRLAT).putExtra("id", id).putExtra("metin", metin);
        PendingIntent pi = Build.VERSION.SDK_INT >= 26 ? PendingIntent.getForegroundService(this, (int) (id % 100000), i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT)
                : PendingIntent.getService(this, (int) (id % 100000), i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);
        AlarmManager am = getSystemService(AlarmManager.class);
        if (Build.VERSION.SDK_INT < 31 || am.canScheduleExactAlarms()) am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, zaman, pi);
        else am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, zaman, pi);
    }
    private void hatirlatmaCal(long id, String metin) {
        try {
            JSONArray l = new JSONArray(ayar().getString("hatirlatici", "[]")), yeni = new JSONArray();
            for (int i = 0; i < l.length(); i++) if (l.getJSONObject(i).optLong("id") != id) yeni.put(l.getJSONObject(i));
            ayar().edit().putString("hatirlatici", yeni.toString()).apply();
        } catch (Exception ignored) { }
        yaz("BIP:4");
        konus("Hatırlatma: " + (metin == null ? "" : metin));
        if (!bagli) uyari("Remi hatırlatma", metin == null ? "" : metin);
        GozlukAyar.yenile();
    }
    private String hatirlaticilariOku() {
        try {
            JSONArray l = new JSONArray(ayar().getString("hatirlatici", "[]"));
            if (l.length() == 0) return "Kurulu hatırlatıcı yok.";
            StringBuilder b = new StringBuilder(l.length() + " hatırlatıcı var. ");
            for (int i = 0; i < l.length() && i < 5; i++) { JSONObject o = l.getJSONObject(i);
                b.append(new SimpleDateFormat("HH:mm", TR).format(new java.util.Date(o.getLong("zaman")))).append(", ").append(o.getString("metin")).append(". "); }
            return b.toString();
        } catch (Exception e) { return "Hatırlatıcıları okuyamadım."; }
    }

    // ---------------------------------------------------------------- notlar
    void notEkle(String metin) {
        if (metin == null || metin.trim().isEmpty()) return;
        try { JSONArray l = new JSONArray(ayar().getString("notlar", "[]")); l.put(new JSONObject().put("t", System.currentTimeMillis()).put("metin", metin.trim()));
            ayar().edit().putString("notlar", l.toString()).apply(); } catch (Exception ignored) { }
        GozlukAyar.yenile();
    }
    private String notlariOku() {
        try {
            JSONArray l = new JSONArray(ayar().getString("notlar", "[]"));
            if (l.length() == 0) return "Hiç notun yok.";
            StringBuilder b = new StringBuilder(l.length() + " notun var. ");
            for (int i = Math.max(0, l.length() - 5); i < l.length(); i++) b.append(l.getJSONObject(i).getString("metin")).append(". ");
            return b.toString();
        } catch (Exception e) { return "Notları okuyamadım."; }
    }

    // ---------------------------------------------------------------- konum ve hava
    double[] konum() {
        try {
            LocationManager lm = getSystemService(LocationManager.class); Location en = null;
            for (String p : lm.getProviders(true)) { Location l = lm.getLastKnownLocation(p); if (l != null && (en == null || l.getTime() > en.getTime())) en = l; }
            if (en != null) return new double[]{en.getLatitude(), en.getLongitude()};
        } catch (SecurityException ignored) { }
        SharedPreferences k = getSharedPreferences(KubitServis.AYARLAR, MODE_PRIVATE);   // uygulama açıkken kaydedilen yaklaşık konum
        try { return new double[]{Double.parseDouble(k.getString(KubitServis.ENLEM, "")), Double.parseDouble(k.getString(KubitServis.BOYLAM, ""))}; }
        catch (Exception e) { return null; }
    }
    private void neredeyim() {
        double[] k = konum();
        if (k == null || !Geocoder.isPresent()) { konus("Konumunu bilmiyorum. Remi uygulamasını bir kez açıp konum izni ver."); return; }
        arkada(() -> {
            String cevap;
            try {
                List<Address> a = new Geocoder(this, TR).getFromLocation(k[0], k[1], 1);
                cevap = a == null || a.isEmpty() ? "Adresi bulamadım." : "Yaklaşık olarak " + a.get(0).getAddressLine(0) + " civarındasın.";
            } catch (Exception e) { cevap = "Adresi bulamadım."; }
            String c = cevap; ana.post(() -> { gecmisEkle("Neredeyim?", c); konus(c); });
        });
    }
    private void hava() {
        double[] k = konum();
        if (k == null) { konus("Konumunu bilmiyorum. Remi uygulamasını bir kez açıp konum izni ver."); return; }
        arkada(() -> {
            String cevap;
            try {
                HttpURLConnection c = (HttpURLConnection) new URL(String.format(Locale.ROOT, "https://api.open-meteo.com/v1/forecast?latitude=%.2f&longitude=%.2f"
                        + "&current=temperature_2m,weather_code&daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max&timezone=auto&forecast_days=1", k[0], k[1])).openConnection();
                c.setConnectTimeout(8000); c.setReadTimeout(10000);
                JSONObject j = new JSONObject(new String(oku(c.getInputStream()), StandardCharsets.UTF_8));
                JSONObject s = j.getJSONObject("current"), g = j.getJSONObject("daily");
                cevap = "Şu an " + Math.round(s.getDouble("temperature_2m")) + " derece, " + havaAdi(s.getInt("weather_code")) + ". Bugün en yüksek "
                        + Math.round(g.getJSONArray("temperature_2m_max").getDouble(0)) + ", en düşük " + Math.round(g.getJSONArray("temperature_2m_min").getDouble(0))
                        + " derece. Yağış ihtimali yüzde " + g.getJSONArray("precipitation_probability_max").optInt(0, 0) + ".";
            } catch (Exception e) { cevap = "Hava durumunu alamadım."; }
            String c = cevap; ana.post(() -> { gecmisEkle("Hava nasıl?", c); konus(c); });
        });
    }
    static String havaAdi(int k) {
        if (k == 0) return "açık"; if (k <= 2) return "parçalı bulutlu"; if (k == 3) return "kapalı"; if (k <= 48) return "sisli";
        if (k <= 57) return "çiseliyor"; if (k <= 67) return "yağmurlu"; if (k <= 77) return "karlı"; if (k <= 82) return "sağanak yağışlı";
        if (k <= 86) return "kar sağanaklı"; return "gök gürültülü";
    }

    // ---------------------------------------------------------------- takvim
    private Cursor etkinlikler(long bas, long son) {
        if (checkSelfPermission(android.Manifest.permission.READ_CALENDAR) != PackageManager.PERMISSION_GRANTED) return null;
        android.net.Uri.Builder b = CalendarContract.Instances.CONTENT_URI.buildUpon();
        android.content.ContentUris.appendId(b, bas); android.content.ContentUris.appendId(b, son);
        try { return getContentResolver().query(b.build(), new String[]{CalendarContract.Instances.TITLE, CalendarContract.Instances.BEGIN, CalendarContract.Instances.ALL_DAY, CalendarContract.Instances.EVENT_ID},
                null, null, CalendarContract.Instances.BEGIN + " ASC"); } catch (Exception e) { return null; }
    }
    private String takvimSiradaki() {
        long simdi = System.currentTimeMillis();
        try (Cursor c = etkinlikler(simdi, simdi + 86_400_000L)) {
            while (c != null && c.moveToNext()) if (c.getInt(2) == 0 && c.getLong(1) >= simdi)
                return new SimpleDateFormat("HH:mm", TR).format(new java.util.Date(c.getLong(1))) + ", " + c.getString(0);
        }
        return null;
    }
    String takvimOzeti() {
        if (checkSelfPermission(android.Manifest.permission.READ_CALENDAR) != PackageManager.PERMISSION_GRANTED) return "Takvim izni yok. Remi Gözlük uygulamasından açabilirsin.";
        Calendar gece = Calendar.getInstance(); gece.set(Calendar.HOUR_OF_DAY, 23); gece.set(Calendar.MINUTE, 59);
        StringBuilder b = new StringBuilder(); int n = 0;
        try (Cursor c = etkinlikler(System.currentTimeMillis(), gece.getTimeInMillis())) {
            while (c != null && c.moveToNext() && n < 5) { n++;
                b.append(c.getInt(2) == 1 ? "Gün boyu" : new SimpleDateFormat("HH:mm", TR).format(new java.util.Date(c.getLong(1)))).append(", ").append(c.getString(0)).append(". "); }
        }
        return n == 0 ? "Bugün başka etkinlik yok." : "Bugün " + n + " etkinlik var. " + b;
    }
    /** Her dakika: 10 dakika içinde başlayacak etkinliği bir kez söyler. */
    private final Runnable dakikalik = new Runnable() {
        @Override public void run() {
            if (bagli && acik("takvim_anons", true)) {
                long simdi = System.currentTimeMillis();
                try (Cursor c = etkinlikler(simdi + 9 * 60_000L, simdi + 11 * 60_000L)) {
                    while (c != null && c.moveToNext()) {
                        long anahtar = c.getLong(3) * 31 + c.getLong(1);
                        if (c.getInt(2) == 0 && c.getLong(1) > simdi + 9 * 60_000L && anonsEdilen.add(anahtar)) konus("10 dakika sonra: " + c.getString(0));
                    }
                }
            }
            if (bagli) yaz("DURUM");
            yetenek.dakikalik();
            ana.postDelayed(this, 60_000);
        }
    };

    // ---------------------------------------------------------------- bildirimler (KubitBildirim'den)
    void bildirimGeldi(StatusBarNotification sbn, String uygulama, String kim, String metin) {
        Notification n = sbn.getNotification();
        Bildirim b = new Bildirim(); b.paket = sbn.getPackageName(); b.uygulama = uygulama; b.kim = kim; b.metin = metin; b.zaman = System.currentTimeMillis();
        if (n.actions != null) for (Notification.Action a : n.actions) if (a.getRemoteInputs() != null && a.getRemoteInputs().length > 0) { b.cevap = a; break; }
        ana.post(() -> {
            bildirimler.addLast(b); while (bildirimler.size() > 10) bildirimler.pollFirst();
            if (!bagli || !acik("bildirim_oku", true) || acik("rahatsiz_etme", false) || aramaVar) return;
            if (Boolean.FALSE.equals(takili) && acik(CIKARINCA_SUS, true)) return;   // gözlük çıkarılmış: okuma
            Set<String> izinli = ozAcik(87) ? ayar().getStringSet("okunan_uygulamalar", MESAJ_UYGULAMALARI) : MESAJ_UYGULAMALARI;
            if (!izinli.contains(b.paket)) return;
            String s = uygulama + ", " + kim + ": " + kirp(metin, 220);
            if (caliyor || kayit != null) { if (bekleyenKonusma.size() < 3) bekleyenKonusma.add(s); } else konus(s);
        });
    }
    private void bildirimleriOku() {
        if (bildirimler.isEmpty()) { konus("Yeni bildirim yok."); return; }
        StringBuilder s = new StringBuilder(); int n = 0;
        for (java.util.Iterator<Bildirim> it = bildirimler.descendingIterator(); it.hasNext() && n < 3; n++) { Bildirim b = it.next();
            s.append(b.uygulama).append(", ").append(b.kim).append(": ").append(kirp(b.metin, 160)).append(". "); }
        konus(s.toString());
    }
    private String cevapHazirla(String metin) {
        Bildirim hedef = null;
        for (java.util.Iterator<Bildirim> it = bildirimler.descendingIterator(); it.hasNext(); ) { Bildirim b = it.next(); if (b.cevap != null) { hedef = b; break; } }
        if (hedef == null) return "Cevap verilebilecek bir mesaj yok.";
        if (metin.trim().isEmpty()) return "Ne yazayım?";
        Bildirim h = hedef;
        onayIs = () -> {
            try {
                Intent i = new Intent(); Bundle b = new Bundle();
                for (RemoteInput r : h.cevap.getRemoteInputs()) b.putCharSequence(r.getResultKey(), metin);
                RemoteInput.addResultsToIntent(h.cevap.getRemoteInputs(), i, b);
                h.cevap.actionIntent.send(this, 0, i);
                konus("Gönderildi.");
            } catch (Exception e) { konus("Gönderemedim."); }
        };
        onaySonu = System.currentTimeMillis() + 10_000;
        return h.kim + " kişisine: " + metin + ". Göndermek için iki kez dokun.";
    }
    void aramaGeldi(Notification n, String kim) {
        ana.post(() -> {
            aramaBildirimi = n; aramaVar = true;
            if (bagli && acik("arama_anons", true)) { sustur(false); konus((kim.isEmpty() ? "Bilinmeyen numara" : kim) + " arıyor. Sessize almak için bir, reddetmek için iki kez dokun."); }
        });
    }
    void aramaBitti() { ana.post(() -> { aramaVar = false; aramaBildirimi = null; }); }
    private void aramaReddet() {
        Notification n = aramaBildirimi;
        if (n == null || n.actions == null) return;
        for (Notification.Action a : n.actions) {
            String ad = a.title == null ? "" : a.title.toString().toLowerCase(Locale.ROOT);
            if (ad.contains("reddet") || ad.contains("decline") || ad.contains("reject") || ad.contains("kapat") || ad.contains("dismiss") || ad.contains("meşgul")) {
                try { a.actionIntent.send(); } catch (Exception ignored) { }
                return;
            }
        }
    }
    private void aramaSessiz() { try { getSystemService(AudioManager.class).adjustStreamVolume(AudioManager.STREAM_RING, AudioManager.ADJUST_MUTE, 0); } catch (Exception ignored) { } }

    // ---------------------------------------------------------------- müzik
    MediaController calan() {
        try {
            List<MediaController> l = getSystemService(MediaSessionManager.class).getActiveSessions(new ComponentName(this, KubitBildirim.class));
            return l.isEmpty() ? null : l.get(0);
        } catch (SecurityException e) { return null; }
    }
    private void muzik(String ne) {
        MediaController m = calan();
        if (m == null) { konus("Çalan müzik yok ya da bildirim erişimi kapalı."); return; }
        boolean caliyorMu = m.getPlaybackState() != null && m.getPlaybackState().getState() == PlaybackState.STATE_PLAYING;
        MediaController.TransportControls t = m.getTransportControls();
        if ("oynat".equals(ne)) { if (caliyorMu) t.pause(); else t.play(); }
        else if ("dur".equals(ne)) t.pause();
        else if ("cal".equals(ne)) t.play();
        else if ("sonraki".equals(ne)) t.skipToNext();
        else if ("onceki".equals(ne)) t.skipToPrevious();
        yaz("BIP:2");
    }
    private String calanSarki() {
        MediaController m = calan();
        if (m == null || m.getMetadata() == null) return "Şu an çalan bir şey yok.";
        CharSequence ad = m.getMetadata().getText(android.media.MediaMetadata.METADATA_KEY_TITLE), kim = m.getMetadata().getText(android.media.MediaMetadata.METADATA_KEY_ARTIST);
        return (kim == null ? "" : kim + ", ") + (ad == null ? "bilinmeyen parça" : ad);
    }

    // ---------------------------------------------------------------- telefonu bul
    private void zilCal() {
        zilDurdur();
        try {
            zil = RingtoneManager.getRingtone(this, RingtoneManager.getDefaultUri(RingtoneManager.TYPE_ALARM));
            zil.setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).build());
            zil.play();
            konus("Telefon çalıyor. Durdurmak için gözlüğe dokun.");
            ana.postDelayed(this::zilDurdur, 30_000);
        } catch (Exception e) { konus("Telefonu çaldıramadım."); }
    }
    private void zilDurdur() { if (zil != null) { try { zil.stop(); } catch (Exception ignored) { } zil = null; } }

    // ======================================================================== kamera (kameralı gözlük ya da deneme gözlüğünde telefon)
    /** Süren fotoğraf işi: istenen tür, kullanıcının sözü, gelen parçalar. */
    private static final class FotoIs { String tur, soru; FotoBirlestirici b; boolean yenidenIstendi, at, dokunus; long bas; }
    private FotoIs fotoIs;
    private static final long FOTO_BASLIK_SURESI = 8000, FOTO_SESSIZLIK = 4000, FOTO_EN_UZUN = 45_000;

    boolean kameraKullanilir() { return sanal || kameraVar; }
    /** Uygulama ekranı için: şu an bağlı olmasa da son bağlanan gözlük kameralı mıydı? */
    boolean kameraliMi() { return sanal || kameraVar || (!bagli && acik(KAMERALI, false)); }
    private String cozunurluk() { String c = ayar().getString(KAMERA_COZ, "VGA"); return "QVGA".equals(c) || "SVGA".equals(c) ? c : "VGA"; }

    /**
     * Kamera isteyen söz ya da dokunuş. null: bu gözlükte kamera yok, söz eskisi gibi Remi'ye gitsin.
     * "": fotoğraf istendi (cevap sonra seslendirilir). Diğer: seslendirilecek açıklama (kamera kapalı vb.).
     */
    String kameraKomutu(String tur, String soru) {
        if (!kameraKullanilir()) return null;
        if (!acik(KAMERA, false)) return "Kamera kapalı. Remi Gözlük uygulamasında Ayarlar, Kamera bölümünden açabilirsin.";
        if (!ozAcik(GorselSoru.ozellik(tur))) return "Bu özellik kapalı. Uygulamadaki özellik listesinden açabilirsin.";
        if (fotoIs != null) return "Fotoğraf zaten geliyor, biraz bekle.";
        fotoIste(tur, soru);
        return "";
    }

    /** Uygulamadaki "Şimdi çek" düğmesi. */
    void uygulamadanFoto() {
        String r = kameraKomutu("gor", "Ne görüyorsun?");
        if (r == null) konus("Bu gözlükte kamera yok.");
        else if (!r.isEmpty()) konus(r);
    }

    private void fotoIste(String tur, String soru) {
        sustur(false);
        FotoIs f = new FotoIs(); f.tur = tur; f.soru = soru == null || soru.isEmpty() ? GorselSoru.baslik(tur) : soru; f.bas = System.currentTimeMillis();
        fotoIs = f;
        durum("Fotoğraf çekiliyor…");
        if (sanal) {                                       // deneme gözlüğü: telefonun arka kamerası
            sanalBip("2");
            TelefonKamera.cek(this, cozunurluk(), (jpeg, hata) -> {
                if (fotoIs != f) return;
                if (jpeg != null) { fotoSonu(); fotoHazir(f, jpeg); }
                else fotoHatasi("izin".equals(hata) ? "Deneme gözlüğü telefonun kamerasını kullanır. Remi Gözlük uygulamasında kamera iznini ver."
                        : "Telefonun kamerasını açamadım. Uygulama açıkken tekrar dene.");
            });
            return;
        }
        yaz(FotoBirlestirici.istek(cozunurluk()));
        bekciKur(FOTO_BASLIK_SURESI);
    }
    private void bekciKur(long ms) { ana.removeCallbacks(fotoBekci); ana.postDelayed(fotoBekci, ms); }

    /** Gözlükte "Fotoğraf çek" atanmış dokunuş: FOTO:DOKUN, ardından gözlüğün kendi başlattığı FOTO+ gelir. Telefon FOTO yazmaz. */
    private void fotoDokunustan() {
        if (fotoIs != null) return;                       // zaten bir fotoğraf bekleniyor: gelen FOTO+ onundur
        dokunustanFotoIs();
        bekciKur(FOTO_BASLIK_SURESI);
    }
    private FotoIs dokunustanFotoIs() {
        FotoIs f = new FotoIs(); f.tur = "gor"; f.soru = GorselSoru.baslik("gor"); f.bas = System.currentTimeMillis(); f.dokunus = true;
        f.at = !acik(KAMERA, false) || !ozAcik(GorselSoru.ozellik("gor"));   // kamera kapalıysa parçalar alınır ama hiçbir yere gitmez
        fotoIs = f;
        if (!f.at) { sustur(false); durum("Fotoğraf çekiliyor…"); }
        return f;
    }
    /** Gözlükte dokunuşla fotoğraf: kamera açık ve bir dokunuşa "Fotoğraf çek" atanmışsa o dokunuş sayısı, değilse 0. */
    int fotoDokunSayisi() {
        if (!acik(KAMERA, false) || !ozAcik(GorselSoru.ozellik("gor")) || !ozAcik(78)) return 0;   // 78 kapalı: varsayılan eylemler (foto yok)
        for (int n = 1; n <= 3; n++) if ("foto".equals(ayar().getString("dokun" + n, ""))) return n;
        return 0;
    }
    /** Her bağlanışta ve ilgili ayar değişince gözlüğe FOTODOKUN:n. Eski (kamerasız) gözlüğe gönderilmez. */
    void fotoDokunGonder() { if (bagli && kameraVar && !sanal) yaz("FOTODOKUN:" + fotoDokunSayisi()); }

    /** FOTO+ geldi. Telefon istemeden (FOTO:DOKUN da gelmeden) geldiyse dokunuşla başlamış sayılır: "ne görüyorsun". */
    private void fotoBasladi(String satir) {
        FotoBirlestirici b = FotoBirlestirici.baslik(satir);
        if (b == null) { if (fotoIs != null) fotoHatasi("Gözlükten gelen fotoğraf bilgisi okunamadı."); return; }
        if (fotoIs == null) dokunustanFotoIs();
        fotoIs.b = b;
        if (!fotoIs.at) durum("Fotoğraf geliyor…");
        bekciKur(FOTO_SESSIZLIK);
    }
    private void fotoParca(byte[] v) {
        FotoIs f = fotoIs;
        if (f == null || f.b == null) return;
        f.b.parca(v);
        bekciKur(f.b.dolu() ? 800 : FOTO_SESSIZLIK);       // hepsi geldiyse "FOTO." kaybolsa da çok bekleme
    }
    /** FOTO. geldi ya da parçalar sustu: birleştir, CRC'ye bak; eksik/bozuksa bir kez yeniden iste. */
    private void fotoBitti() {
        FotoIs f = fotoIs;
        if (f == null || f.b == null) return;
        FotoBirlestirici.Sonuc r = f.b.bitir();
        if (r == FotoBirlestirici.Sonuc.TAMAM) {
            fotoSonu();
            if (f.at) konus("Kamera kapalı olduğu için fotoğrafı kullanmadım. Remi Gözlük uygulamasından açabilirsin.");
            else fotoHazir(f, f.b.jpeg());
            return;
        }
        if (!f.yenidenIstendi && !f.at && bagli && System.currentTimeMillis() - f.bas < FOTO_EN_UZUN) {
            f.yenidenIstendi = true; f.b = null;
            durum("Fotoğraf yeniden isteniyor…");
            yaz(FotoBirlestirici.istek(cozunurluk()));
            bekciKur(FOTO_BASLIK_SURESI);
            return;
        }
        if (f.at) { fotoSonu(); bekleyenleriSoyle(); return; }
        fotoHatasi(r == FotoBirlestirici.Sonuc.EKSIK ? "Fotoğraf eksik geldi. Gözlüğü telefona yaklaştırıp tekrar dene." : "Fotoğraf bozuk geldi. Tekrar dene.");
    }
    /** Zaman aşımı: başlık hiç gelmediyse bir kez daha iste, parçalar sustuysa elimizdekine bak. */
    private final Runnable fotoBekci = () -> {
        FotoIs f = fotoIs;
        if (f == null) return;
        if (f.b != null) { fotoBitti(); return; }
        if (!f.yenidenIstendi && !f.dokunus && bagli && System.currentTimeMillis() - f.bas < FOTO_EN_UZUN) {   // dokunuşta telefon FOTO yazmaz
            f.yenidenIstendi = true;
            yaz(FotoBirlestirici.istek(cozunurluk()));
            bekciKur(FOTO_BASLIK_SURESI);
            return;
        }
        fotoHatasi("Gözlük fotoğraf göndermedi. Kamera bağlantısını kontrol et.");
    };
    /** FOTO! neden: geçici hatalarda (KAMERA, CEKIM, ZAMAN) bir kez yeniden iste; PIL, ABONE, BOYUT, BELLEK'te isteme. */
    private void fotoGozlukHatasi(String neden) {
        FotoIs f = fotoIs;
        if (f == null) return;
        if (!FotoBirlestirici.yenidenDenenmez(neden) && !f.yenidenIstendi && !f.at && bagli && System.currentTimeMillis() - f.bas < FOTO_EN_UZUN) {
            f.yenidenIstendi = true; f.b = null;
            durum("Fotoğraf yeniden isteniyor…");
            yaz(FotoBirlestirici.istek(cozunurluk()));
            bekciKur(FOTO_BASLIK_SURESI);
            return;
        }
        fotoHatasi(FotoBirlestirici.hataCumlesi(neden));
    }
    private void fotoHatasi(String metin) {
        boolean at = fotoIs != null && fotoIs.at;
        fotoSonu();
        if (at) { bekleyenleriSoyle(); return; }
        yaz("BIP:3");
        konus(metin);
    }
    /** Aktarım bitti: bekçiyi durdur. Fotoğraf sırasında biriken konuşmalar cevaptan sonra (CALMA:BITTI ile) sırayla söylenir. */
    private void fotoSonu() {
        fotoIs = null; ana.removeCallbacks(fotoBekci);
        durum(bagli ? "Bağlı" : "Bağlantı yok");
    }
    private void bekleyenleriSoyle() {
        if (!bekleyenKonusma.isEmpty()) ana.postDelayed(() -> { if (fotoIs == null && !caliyor && !bekleyenKonusma.isEmpty()) konus(bekleyenKonusma.poll()); }, 300);
    }

    /** Fotoğraf elde: istenirse telefonda sakla, Remi'nin görüntü destekli sohbetine sor, cevabı seslendir. */
    private void fotoHazir(FotoIs f, byte[] jpeg) {
        String ad = acik(FOTO_SAKLA, false) ? FotoGaleri.kaydet(this, jpeg, f.tur, f.soru) : null;
        if (ad != null) GozlukAyar.yenile();
        String on = !"cek".equals(f.tur) ? "" : ad != null ? "Fotoğrafı çektim. " : "Fotoğrafı çektim ama saklama kapalı olduğu için telefona kaydetmedim. ";
        String oturum = oturumAl(ayar());
        if (oturum == null) {
            String m = on + "Fotoğrafı Remi'ye göndermek için Remi Gözlük uygulamasında Remi hesabına giriş yap.";
            FotoGaleri.cevapYaz(this, ad, m); konus(m); return;
        }
        durum("Remi bakıyor…"); yaz("BIP:2");
        String mesaj = GorselSoru.istem(f.tur, f.soru);
        arkada(() -> {
            String cevap;
            try { cevap = temizle(gorselSor(jpeg, mesaj, oturum)); if (cevap.isEmpty()) cevap = "Remi bu fotoğraf için bir şey söylemedi."; }
            catch (SunucuHatasi e) {
                cevap = e.kod == 401 ? "Remi oturumun bitmiş. Remi Gözlük uygulamasında yeniden giriş yap."
                        : e.kod == 413 ? "Fotoğraf çok büyük. Uygulamada kamera çözünürlüğünü düşür."
                        : e.kod == 404 || e.kod == 405 ? "Remi sunucusu fotoğraf kabul etmiyor. Sunucunun güncellenmesi gerekiyor."
                        : "Remi fotoğrafa bakamadı: " + e.getMessage();
            } catch (Exception e) { cevap = "Remi'ye ulaşamadım. İnternet bağlantını kontrol et."; }
            String c = on + cevap;
            ana.post(() -> { durum(bagli ? "Bağlı" : "Bağlantı yok"); FotoGaleri.cevapYaz(this, ad, c); gecmisEkle("Fotoğraf: " + f.soru, c); konus(c); });
        });
    }

    static final class SunucuHatasi extends Exception { final int kod; SunucuHatasi(int kod, String m) { super(m); this.kod = kod; } }
    /** Remi sunucusuna JSON isteği (Remi uygulamasının kullandığı /api yolları, oturumla). */
    private JSONObject jsonIstek(String yol, String yontem, JSONObject govde, String oturum) throws Exception {
        HttpURLConnection c = baglanti(yol, oturum);
        c.setRequestMethod(yontem); c.setRequestProperty("X-Kubik-Request", "1");
        if (govde != null) {
            c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json");
            try (OutputStream o = c.getOutputStream()) { o.write(govde.toString().getBytes(StandardCharsets.UTF_8)); }
        }
        return yanit(c);
    }
    private static JSONObject yanit(HttpURLConnection c) throws Exception {
        int kod = c.getResponseCode();
        byte[] b;
        try { b = oku(kod < 400 ? c.getInputStream() : c.getErrorStream()); } catch (Exception e) { b = new byte[0]; }
        JSONObject j;
        try { j = new JSONObject(b.length > 0 ? new String(b, StandardCharsets.UTF_8) : "{}"); } catch (Exception e) { j = new JSONObject(); }
        if (kod >= 400) { Object d = j.opt("detail"); throw new SunucuHatasi(kod, d instanceof String ? (String) d : "HTTP " + kod); }
        return j;
    }
    /**
     * Fotoğrafı Remi'ye sorar. Kübit anahtarlı /api/kubit/sor yalnız yazı aldığı için Remi uygulamasının ek yolu kullanılır:
     * POST /api/attachments (JPEG) → POST /api/chat {message, attachment_ids} → GET /api/jobs/{id} → result.text.
     * Gizlilik için iş bitince açılan sohbet (yoksa ek) sunucudan silinir.
     */
    private String gorselSor(byte[] jpeg, String mesaj, String oturum) throws Exception {
        HttpURLConnection c = baglanti("/api/attachments?name=gozluk-" + System.currentTimeMillis() + ".jpg", oturum);
        c.setRequestMethod("POST"); c.setDoOutput(true); c.setFixedLengthStreamingMode(jpeg.length);
        c.setRequestProperty("X-Kubik-Request", "1"); c.setRequestProperty("Content-Type", "application/octet-stream");
        try (OutputStream o = c.getOutputStream()) { o.write(jpeg); }
        String ek = yanit(c).optString("id", "");
        if (ek.isEmpty()) throw new SunucuHatasi(500, "fotoğraf yüklenemedi");
        String sohbet = "";
        try {
            JSONObject bas = jsonIstek("/api/chat", "POST", new JSONObject().put("message", mesaj).put("attachment_ids", new JSONArray().put(ek))
                    .put("conversation_id", JSONObject.NULL).put("mode", "chat").put("language", "tr").put("past_chats", false).put("tool", ""), oturum);
            sohbet = bas.optString("conversation_id", "");
            String is = bas.getString("job_id");
            for (int i = 0; i < 150; i++) {
                Thread.sleep(1200);
                JSONObject j = jsonIstek("/api/jobs/" + is, "GET", null, oturum);
                String d = j.optString("state");
                if ("done".equals(d)) { JSONObject r = j.optJSONObject("result"); return r == null ? "" : r.optString("text", ""); }
                if ("error".equals(d) || "canceled".equals(d)) throw new SunucuHatasi(500, j.optString("status", d));
            }
            throw new SunucuHatasi(504, "cevap çok gecikti");
        } finally {
            try { if (!sohbet.isEmpty()) jsonIstek("/api/conversations/" + sohbet, "DELETE", null, oturum); else jsonIstek("/api/attachments/" + ek, "DELETE", null, oturum); }
            catch (Exception ignored) { }
        }
    }

    // ======================================================================== Remi
    void remiyeSor(String soru, String ozelIstem, Locale dil) {
        String anahtar = getSharedPreferences(KubitServis.AYARLAR, MODE_PRIVATE).getString(KubitServis.ANAHTAR, null);
        if (anahtar == null) { konus("Remi anahtarı yok. Remi'de yönetici paneli, Güvenlik, yeni Kübit anahtarı al; gözlük de onu kullanır."); return; }
        durum("Remi düşünüyor…"); yaz("BIP:2");
        String istem = ozelIstem != null ? ozelIstem
                : "Sen Remi'sin, kullanıcının ekransız akıllı gözlüğündeki sesli asistan. Cevabın sesli okunacak: kısa, doğal, en fazla üç cümle; liste, tablo, emoji, bağlantı ve kod kullanma.\n"
                + (ozAcik(4) ? yetenek.baglam() : "") + "\nSoru: " + soru;
        arkada(() -> {
            String cevap;
            try {
                String id = istek("/api/kubit/sor", new JSONObject().put("soru", istem).toString(), anahtar).getString("id");
                cevap = "Remi cevap vermedi.";
                for (int i = 0; i < 160; i++) {
                    Thread.sleep(1200);
                    JSONObject j = istek("/api/kubit/sor/" + id, null, anahtar);
                    String d = j.optString("state");
                    if ("done".equals(d)) { cevap = j.optString("text"); break; }
                    if (!"queued".equals(d) && !"running".equals(d)) { cevap = "Bir sorun oldu: " + j.optString("status"); break; }
                }
            } catch (Exception e) { cevap = "Remi'ye ulaşamadım. İnternet bağlantını kontrol et."; }
            String c = temizle(cevap);
            ana.post(() -> { durum(bagli ? "Bağlı" : "Bağlantı yok"); gecmisEkle(soru, c); konus(c, dil); });
        });
    }
    private void cevir(String metin) {
        String[][] diller = {{"ingilizce", "English", "en"}, {"almanca", "German", "de"}, {"fransızca", "French", "fr"}, {"ispanyolca", "Spanish", "es"},
                {"italyanca", "Italian", "it"}, {"rusça", "Russian", "ru"}, {"arapça", "Arabic", "ar"}, {"japonca", "Japanese", "ja"}, {"korece", "Korean", "ko"}, {"çince", "Chinese", "zh"}};
        String[] d = diller[0]; for (String[] x : diller) if (x[0].equals(ceviriDil)) d = x;
        remiyeSor(metin, "Aşağıdaki metni " + d[1] + " diline çevir. Yalnız çeviriyi yaz, açıklama ekleme.\n\n" + metin, new Locale(d[2]));
    }
    private static String temizle(String m) {
        return m.replaceAll("(?s)<secenekler.*?</secenekler>", "").replaceAll("(?s)```.*?```", "").replaceAll("[*#`_>|]", "").replaceAll("\\s+", " ").trim();
    }
    static String kirp(String s, int n) { return s == null ? "" : s.length() <= n ? s : s.substring(0, n) + "…"; }

    void gecmisEkle(String soru, String cevap) {
        sonCevap = cevap;
        if (!ozAcik(6)) return;                         // konuşma geçmişi kapalı: kaydetme
        try {
            JSONArray l = new JSONArray(ayar().getString("gecmis", "[]"));
            l.put(new JSONObject().put("t", System.currentTimeMillis()).put("s", soru).put("c", cevap));
            JSONArray kes = new JSONArray(); for (int i = Math.max(0, l.length() - 60); i < l.length(); i++) kes.put(l.get(i));
            ayar().edit().putString("gecmis", kes.toString()).apply();
        } catch (Exception ignored) { }
        GozlukAyar.yenile();
    }

    // ======================================================================== konuşma (yazı -> ses -> gözlük)
    void konus(String metin) { konus(metin, null); }
    void konus(String metin, Locale dil) {
        if (metin == null || metin.trim().isEmpty()) return;
        String m = kirp(metin.trim(), 1200);
        if (fotoIs != null && !sanal && bagli) { if (bekleyenKonusma.size() < 4) bekleyenKonusma.add(m); return; }   // fotoğraf gelirken gözlükte ses akışı durur
        if (!bagli) { if (ttsHazir) { tts.setLanguage(dil == null ? TR : dil); tts.speak(m, TextToSpeech.QUEUE_FLUSH, null, "telefon"); } return; }
        int benim = ++calmaNo;
        String oturum = oturumAl(ayar());
        if (dil == null && oturum != null && acik("remi_sesi", true)) {
            arkada(() -> {
                short[] pcm = null;
                try {
                    HttpURLConnection c = baglanti("/api/ses/tts", oturum);
                    c.setRequestMethod("POST"); c.setDoOutput(true);
                    c.setRequestProperty("Content-Type", "application/json"); c.setRequestProperty("X-Kubik-Request", "1");
                    try (OutputStream o = c.getOutputStream()) { o.write(new JSONObject().put("metin", m).toString().getBytes(StandardCharsets.UTF_8)); }
                    if (c.getResponseCode() == 200) pcm = Adpcm.wavOku(oku(c.getInputStream()));
                } catch (Exception ignored) { }
                short[] p = pcm;
                ana.post(() -> { if (benim != calmaNo) return; if (p != null) gozlugeCal(p, benim); else androidSesi(m, null, benim); });
            });
        } else androidSesi(m, dil, benim);
    }

    private void androidSesi(String metin, Locale dil, int benim) {
        if (!ttsHazir) { yaz("BIP:3"); return; }
        File f = new File(getCacheDir(), "remi_tts.wav");
        String id = "g" + benim;
        tts.setLanguage(dil == null ? TR : dil);
        tts.setSpeechRate(ozAcik(80) ? ayar().getFloat("hiz", 1.05f) : 1.0f);
        tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
            @Override public void onStart(String u) { }
            @Override public void onDone(String u) {
                if (!id.equals(u)) return;
                arkada(() -> {
                    short[] pcm = null;
                    try (InputStream in = new java.io.FileInputStream(f)) { pcm = Adpcm.wavOku(oku(in)); } catch (Exception ignored) { }
                    short[] p = pcm; ana.post(() -> { if (benim == calmaNo && p != null) gozlugeCal(p, benim); });
                });
            }
            @Override public void onError(String u) { }
        });
        tts.synthesizeToFile(metin, null, f, id);
    }

    /** PCM'i gözlüğe gerçek zamanlı hızla akıt (180 ms ön tampon). */
    private void gozlugeCal(short[] pcm, int benim) {
        if (sanal) { sanalCal(pcm, benim); return; }
        if (!bagli || sesDnKar == null) return;
        List<byte[]> paketler = Adpcm.paketle(pcm);
        caliyor = true;
        yaz("CAL:BASLA");
        long bas = android.os.SystemClock.uptimeMillis() + 150;
        int onTampon = 6;
        for (int i = 0; i < paketler.size(); i++) {
            byte[] p = paketler.get(i);
            long ne = bas + Math.max(0, (i - onTampon)) * 30L;
            ana.postAtTime(() -> { if (benim == calmaNo && caliyor) sesYaz(p); }, ne);
        }
        ana.postAtTime(() -> { if (benim == calmaNo) yaz("CAL:BITTI"); }, bas + Math.max(0, paketler.size() - onTampon) * 30L + 20);
    }

    /** Şu an söyleneni kes. */
    void sustur(boolean bip) {
        calmaNo++;
        if (caliyor) { caliyor = false; yaz("DUR"); }
        if (tts != null) tts.stop();
        bekleyenKonusma.clear();
        if (bip) yaz("BIP:2");
    }

    // ======================================================================== ağ
    private HttpURLConnection baglanti(String yol, String anahtar) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(SUNUCU + yol).openConnection();
        c.setConnectTimeout(8000); c.setReadTimeout(30000);
        if (anahtar != null) c.setRequestProperty("Authorization", "Bearer " + anahtar);   // yalnız Remi sunucusuna gider
        return c;
    }
    private JSONObject istek(String yol, String govde, String anahtar) throws Exception {
        HttpURLConnection c = baglanti(yol, anahtar);
        if (govde != null) {
            c.setRequestMethod("POST"); c.setDoOutput(true); c.setRequestProperty("Content-Type", "application/json");
            try (OutputStream o = c.getOutputStream()) { o.write(govde.getBytes(StandardCharsets.UTF_8)); }
        }
        int kod = c.getResponseCode();
        byte[] b = oku(kod < 400 ? c.getInputStream() : c.getErrorStream());
        if (kod >= 400) throw new Exception(new JSONObject(b.length > 0 ? new String(b, StandardCharsets.UTF_8) : "{}").optString("detail", "HTTP " + kod));
        return new JSONObject(new String(b, StandardCharsets.UTF_8));
    }
    static byte[] oku(InputStream in) throws Exception {
        ByteArrayOutputStream t = new ByteArrayOutputStream(); byte[] p = new byte[8192];
        if (in != null) for (int n; (n = in.read(p)) > 0; ) t.write(p, 0, n);
        return t.toByteArray();
    }
    static void arkada(Runnable r) { new Thread(r).start(); }

    // ======================================================================== uygulama ekranı için
    JSONObject durumJson() {
        JSONObject j = new JSONObject();
        try { j.put("bagli", bagli).put("durum", durumYazi).put("pil", gozPil).put("mv", gozMv).put("surum", gozSurum)
                .put("cevirli", ceviriDil == null ? "" : ceviriDil).put("caliyor", caliyor)
                .put("sanal", sanal).put("kayitta", kayit != null).put("kamera", kameraliMi()).put("foto", fotoIs != null)
                .put("takili", takili == null ? -1 : takili ? 1 : 0).put("yeni_kart", acik(YENI_KART, false))
                .put("ses_goster", System.currentTimeMillis() < sesGosterSonu ? ayar().getInt("ses", 80) : -1)
                .put("esles_kalan", Math.max(0, (eslesmeSonu - System.currentTimeMillis()) / 1000)).put("adim", yetenek == null ? -1 : yetenek.bugunkuAdim()); } catch (Exception ignored) { }
        return j;
    }
    void bul() { if (bagli && ozAcik(74)) yaz("BUL"); }

    /** İki dokunuşla onaylanacak iş (varsayılan 10 sn içinde). */
    void onayla(Runnable r) { onayla(r, 10_000); }
    void onayla(Runnable r, long sure) { onayIs = r; onaySonu = System.currentTimeMillis() + sure; }
    /** Birazdan yapılacak, bir dokunuşla iptal edilebilen iş. */
    void ertele(Runnable r, long ms) {
        if (ertelenen != null) ana.removeCallbacks(ertelenen);
        ertelenen = () -> { ertelenen = null; r.run(); };
        ana.postDelayed(ertelenen, ms);
    }

    // ======================================================================== sanal (deneme) gözlük
    // Gerçek gözlük yokken uygulamayı denemek için: gözlüğün yerine telefonun mikrofonu, hoparlörü ve ekrandaki sap kumandası.
    // Yalnız yönetici hesabında telefonu sallayınca açılır (GozlukAyar).
    private void sanalBaslat() {
        kapat();
        sanal = true; bagli = true; bagliZaman = System.currentTimeMillis(); bekleme = 3000;
        if (ton == null) try { ton = new ToneGenerator(AudioManager.STREAM_MUSIC, 70); } catch (RuntimeException ignored) { }
        durum("Bağlı");
        yaz("DURUM");
        ana.postDelayed(() -> { if (sanal) yaz("BIP:2"); }, 300);
    }
    boolean sanalMi() { return sanal; }
    void sanalBas() { if (!sanal || !bagli) return; kayitTelefondan = false; sanalKayitBasla(); }
    void sanalBirak() { sanalKayitta = false; }
    void sanalDokun(int n) { if (sanal && bagli) { sanalBip("1"); hareket(String.valueOf(n)); } }

    private void sanalKomut(String s) {
        if (s.startsWith("BIP:")) sanalBip(s.substring(4));
        else if (s.equals("DINLE")) sanalKayitBasla();
        else if (s.equals("DINLEME")) sanalKayitta = false;
        else if (s.equals("DUR")) { boolean c = sanalIz != null; sanalDur(); if (c) ana.post(() -> satirGeldi("CALMA:KESILDI")); }
        else if (s.equals("BUL")) sanalBip("5");
        else if (s.equals("DURUM")) {
            if (++sanalDakika % 4 == 0 && sanalPil > 5) sanalPil--;
            ana.post(() -> satirGeldi("PIL:" + (3400 + sanalPil * 8) + "|" + sanalPil + "|1.0 (deneme)"));
        } else if (s.equals("KAPAN")) ana.postDelayed(() -> { kapat(); durum("Gözlük kapalı"); }, 400);
    }
    private void sanalBip(String n) {
        if (ton == null) return;
        try {
            switch (n) {
                case "2": ton.startTone(ToneGenerator.TONE_PROP_ACK, 150); break;
                case "3": ton.startTone(ToneGenerator.TONE_PROP_NACK, 250); break;
                case "4": ton.startTone(ToneGenerator.TONE_CDMA_ALERT_CALL_GUARD, 400); break;
                case "5": ton.startTone(ToneGenerator.TONE_CDMA_ALERT_NETWORK_LITE, 2500); break;
                default: ton.startTone(ToneGenerator.TONE_PROP_BEEP, 90);
            }
        } catch (RuntimeException ignored) { }
    }
    private void sanalKayitBasla() {
        if (sanalKayitta) return;
        if (checkSelfPermission(android.Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED) {
            konus("Deneme gözlüğü telefonun mikrofonunu kullanır. Remi Gözlük uygulamasında mikrofon iznini ver."); return;
        }
        sanalBip("1");
        satirGeldi("KAYIT:BASLA");
        sanalKayitta = true;
        new Thread(() -> {
            AudioRecord r;
            try {
                int min = AudioRecord.getMinBufferSize(16000, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT);
                r = new AudioRecord(MediaRecorder.AudioSource.VOICE_RECOGNITION, 16000, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_16BIT, Math.max(min, 32000));
                r.startRecording();
            } catch (Exception e) { sanalKayitta = false; ana.post(() -> { kayit = null; durum("Bağlı"); konus("Mikrofonu açamadım."); }); return; }
            short[] t = new short[480];
            long son = android.os.SystemClock.uptimeMillis() + 30_000;
            while (sanalKayitta && android.os.SystemClock.uptimeMillis() < son) {
                int n = r.read(t, 0, t.length);
                if (n <= 0) break;
                short[] k = java.util.Arrays.copyOf(t, n);
                ana.post(() -> pcmGeldi(k));
            }
            try { r.stop(); } catch (Exception ignored) { }
            r.release();
            sanalKayitta = false;
            ana.post(() -> { sanalBip("1"); satirGeldi("KAYIT:BITTI|birak"); });
        }).start();
    }
    private void sanalCal(short[] pcm, int benim) {
        sanalDur();
        if (pcm.length == 0) return;
        caliyor = true;
        AudioTrack t;
        try {
            t = new AudioTrack.Builder()
                    .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANT).setContentType(AudioAttributes.CONTENT_TYPE_SPEECH).build())
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(16000).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setTransferMode(AudioTrack.MODE_STATIC).setBufferSizeInBytes(pcm.length * 2).build();
            t.write(pcm, 0, pcm.length);
            t.setVolume(Math.max(0.1f, ayar().getInt("ses", 80) / 100f));
            t.play();
        } catch (Exception e) { caliyor = false; return; }
        sanalIz = t;
        ana.postDelayed(() -> { if (sanalIz == t) { sanalDur(); if (benim == calmaNo) satirGeldi("CALMA:BITTI"); } }, pcm.length * 1000L / 16000 + 200);
    }
    private void sanalDur() {
        AudioTrack t = sanalIz; sanalIz = null;
        if (t != null) { try { t.stop(); } catch (Exception ignored) { } t.release(); }
    }
    void kapatGozluk() { if (bagli) yaz("KAPAN"); }
    void mikAyarla(int v) { ayar().edit().putInt("mik", v).apply(); yaz("MIK:" + mikDegeri()); }
    int mikDegeri() { return ozAcik(79) ? ayar().getInt("mik", 2) : 2; }      // 79 kapalı: varsayılan hassasiyet
    /** Uygulamada bir özellik değişince gözlüğe gidecek ayarlar. */
    void ozellikDegisti(int no) {
        if (no == 77) yaz("UYKU:" + (ozAcik(77) ? 1 : 0));
        else if (no == 79) yaz("MIK:" + mikDegeri());
        else if (no == 78 || no == GorselSoru.ozellik("gor")) fotoDokunGonder();
        else if (no == 76 && ozAcik(76) && !bagli) baglan();
    }
    void sesAyarlaDisaridan(int v) { sesAyarla(v); }
    void hatirlaticiSil(long id) {
        try {
            JSONArray l = new JSONArray(ayar().getString("hatirlatici", "[]")), yeni = new JSONArray();
            for (int i = 0; i < l.length(); i++) if (l.getJSONObject(i).optLong("id") != id) yeni.put(l.getJSONObject(i));
            ayar().edit().putString("hatirlatici", yeni.toString()).apply();
            Intent i = new Intent(this, GozlukServis.class).setAction(EYLEM_HATIRLAT);
            PendingIntent pi = Build.VERSION.SDK_INT >= 26 ? PendingIntent.getForegroundService(this, (int) (id % 100000), i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_NO_CREATE)
                    : PendingIntent.getService(this, (int) (id % 100000), i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_NO_CREATE);
            if (pi != null) getSystemService(AlarmManager.class).cancel(pi);
        } catch (Exception ignored) { }
    }
}
