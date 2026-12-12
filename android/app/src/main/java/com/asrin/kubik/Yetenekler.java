package com.asrin.kubik;

import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.database.Cursor;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraManager;
import android.location.Address;
import android.location.Geocoder;
import android.location.Location;
import android.location.LocationManager;
import android.media.AudioManager;
import android.media.session.MediaController;
import android.media.session.PlaybackState;
import android.net.Uri;
import android.os.BatteryManager;
import android.os.Build;
import android.provider.AlarmClock;
import android.provider.CallLog;
import android.provider.ContactsContract;
import android.telephony.SmsManager;

import org.json.JSONArray;
import org.json.JSONObject;

import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.text.DecimalFormat;
import java.text.DecimalFormatSymbols;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.Locale;
import java.util.TimeZone;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Remi Gözlük'ün telefonda yapılan ek yetenekleri: hesap, birim, döviz, dünya saati, kronometre, çalar saat, hafıza,
 * sabah özeti, odak modu, mola, yarın hava, güneş, park yeri, yol tarifi, yakındaki yerler, konum paylaşma,
 * rehberden arama, SMS, cevapsız aramalar, acil durum, fener, zil modu, adım, uygulama açma, medya sarma.
 *
 * {@link #komut} cevap metni, kendi konuşacaksa "" ya da bu sınıfın işi değilse null döner.
 */
final class Yetenekler {
    private static final Locale TR = new Locale("tr", "TR");
    private final GozlukServis s;
    private long kronoBas, kronoBirikmis;            // kronometre (ms)
    private SensorEventListener adimDinle;
    private int dakikaSayac;
    private Runnable odakBitti;

    Yetenekler(GozlukServis s) { this.s = s; }

    void baslat() { adimKaydol(); }
    void bitir() {
        if (adimDinle != null) s.getSystemService(SensorManager.class).unregisterListener(adimDinle);
        if (odakBitti != null) s.ana.removeCallbacks(odakBitti);
    }

    private boolean izinli(String izin) { return s.checkSelfPermission(izin) == PackageManager.PERMISSION_GRANTED; }

    // ===================================================================== yönlendirme
    String komut(String c, String asil) {
        String r;
        if (s.ozAcik(21) && (r = dunyaSaati(c)) != null) return r;
        if (s.ozAcik(25) && (r = kronometre(c)) != null) return r;
        if (s.ozAcik(26) && (r = calarSaat(c)) != null) return r;
        if (s.ozAcik(c.contains("yüzde") ? 17 : c.contains("kişi") ? 18 : 16) && (r = hesap(c)) != null) return r;
        if (s.ozAcik(19) && (r = birim(c)) != null) return r;
        if (s.ozAcik(20) && (r = doviz(c)) != null) return r;
        if (s.ozAcik(32) && c.matches(".*(günaydın|günüm nasıl|günün özeti|brifing|bugün beni ne bekliyor|iyi akşamlar remi).*")) { brifing(false); return ""; }
        if (s.ozAcik(8) && c.matches("^(bunu|son cevabı|bu cevabı) (kaydet|not al|not et|hatırla)$")) {
            if (s.sonCevap.isEmpty()) return "Kaydedecek bir cevap yok.";
            s.notEkle(s.sonCevap); return "Son cevabı notlarına ekledim.";
        }
        if (s.ozAcik(c.matches(".*(nerede|nerde|nereye|yerim).*") ? 43 : 42) && (r = park(c)) != null) return r;
        if (s.ozAcik(29) && (r = hafiza(c, asil)) != null) return r;
        if (s.ozAcik(34) && (r = odak(c)) != null) return r;
        if (s.ozAcik(c.matches(".*(güneş|gün batımı|gün doğumu|karar|ağar|ezan).*") ? 40 : c.matches(".*(yağmur|şemsiye).*") ? 39 : 38) && (r = havaEk(c)) != null) return r;
        if (s.ozAcik(c.matches("^(en yakın|yakındaki|yakınlarda|buralarda).*") ? 45 : 44) && (r = yol(c, asil)) != null) return r;
        if (s.ozAcik(46) && (r = konumPaylas(c)) != null) return r;
        if (s.ozAcik(56) && (r = acil(c)) != null) return r;
        if (s.ozAcik(54) && (r = cevapsiz(c)) != null) return r;
        if (s.ozAcik(53) && (r = sms(c, asil)) != null) return r;
        if (s.ozAcik(52) && (r = ara(c)) != null) return r;
        if (s.ozAcik(68) && (r = fener(c)) != null) return r;
        if (s.ozAcik(69) && (r = zilModu(c)) != null) return r;
        if (s.ozAcik(70) && (r = adim(c)) != null) return r;
        if (s.ozAcik(62) && (r = medyaSar(c)) != null) return r;
        if (s.ozAcik(11) && c.matches(".*bildirim.*özetle.*|.*mesajları özetle.*")) { bildirimOzeti(); return ""; }
        if (s.ozAcik(71) && (r = uygulamaAc(c)) != null) return r;
        return null;
    }

    // ===================================================================== sayılar
    private static final DecimalFormat SAYI = new DecimalFormat("#,##0.##", DecimalFormatSymbols.getInstance(TR));
    static String yaz(double v) { return SAYI.format(v); }
    /** "1.250,5" / "12,5" / "12.5" / "on beş" -> sayı; olmazsa NaN. */
    static double sayiOku(String t) {
        if (t == null) return Double.NaN;
        t = t.trim().replaceAll("'.*$", "");
        if (t.matches("\\d{1,3}(\\.\\d{3})+(,\\d+)?")) t = t.replace(".", "");
        t = t.replace(',', '.');
        try { return Double.parseDouble(t); } catch (Exception e) { }
        int n = GozlukServis.sayi(t);
        return n > 0 ? n : Double.NaN;
    }
    private static final String SAYI_RE = "(\\d[\\d.,]*)";

    // ===================================================================== hesap makinesi, yüzde, bölüştürme
    private String hesap(String c) {
        Matcher m = Pattern.compile(SAYI_RE + "\\s*(?:'\\S*)?\\s*(?:\\S+\\s+){0,2}yüzde\\s*" + SAYI_RE).matcher(c);
        if (m.find()) {
            double a = sayiOku(m.group(1)), y = sayiOku(m.group(2));
            if (!Double.isNaN(a) && !Double.isNaN(y)) {
                double sonuc = a * y / 100;
                if (c.contains("bahşiş")) return "Yüzde " + yaz(y) + " bahşiş " + yaz(sonuc) + ", toplam " + yaz(a + sonuc) + ".";
                if (c.contains("indirim")) return "İndirim " + yaz(sonuc) + ", indirimli fiyat " + yaz(a - sonuc) + ".";
                if (c.contains("zam") || c.contains("kdv")) return "Fark " + yaz(sonuc) + ", yeni tutar " + yaz(a + sonuc) + ".";
                return yaz(a) + " için yüzde " + yaz(y) + ", " + yaz(sonuc) + " eder.";
            }
        }
        m = Pattern.compile(SAYI_RE + "\\s*(?:'\\S*)?\\s*(?:\\S+\\s+)?(\\d+)\\s*kişi").matcher(c);
        if (m.find() && c.matches(".*(böl|paylaş|kişi başı).*")) {
            double a = sayiOku(m.group(1)); int k = Integer.parseInt(m.group(2));
            if (!Double.isNaN(a) && k > 0) return "Kişi başı " + yaz(a / k) + ".";
        }
        m = Pattern.compile("(?:karekök|kare kökü)\\s*" + SAYI_RE + "|" + SAYI_RE + "\\s*(?:'\\S*)?\\s*(?:karekökü|kare kökü)").matcher(c);
        if (m.find()) { double a = sayiOku(m.group(1) != null ? m.group(1) : m.group(2)); if (!Double.isNaN(a)) return yaz(a) + " sayısının karekökü " + yaz(Math.sqrt(a)) + "."; }
        m = Pattern.compile(SAYI_RE + "\\s*(?:'\\S*)?\\s*(karesi|küpü)").matcher(c);
        if (m.find()) { double a = sayiOku(m.group(1)); if (!Double.isNaN(a)) return yaz(a) + " sayısının " + m.group(2) + " " + yaz(Math.pow(a, "karesi".equals(m.group(2)) ? 2 : 3)) + "."; }
        m = Pattern.compile("(-?" + SAYI_RE.substring(1) + "\\s*(artı|\\+|eksi|çarpı|kere|x|\\*|×|bölü|/)\\s*(-?\\d[\\d.,]*)((?:\\s*(?:artı|\\+|eksi|çarpı|kere|x|\\*|×|bölü|/)\\s*-?\\d[\\d.,]*)*)").matcher(c);
        if (m.find()) {
            Matcher p = Pattern.compile("(artı|\\+|eksi|çarpı|kere|x|\\*|×|bölü|/)\\s*(-?\\d[\\d.,]*)").matcher(m.group(0));
            List<Double> sayilar = new ArrayList<>(); List<String> islemler = new ArrayList<>();
            sayilar.add(sayiOku(m.group(1)));
            while (p.find()) { islemler.add(p.group(1)); sayilar.add(sayiOku(p.group(2))); }
            for (double d : sayilar) if (Double.isNaN(d)) return null;
            // önce çarpma ve bölme
            for (int i = 0; i < islemler.size(); ) {
                String o = islemler.get(i);
                if (o.matches("çarpı|kere|x|\\*|×|bölü|/")) {
                    double a = sayilar.get(i), b = sayilar.get(i + 1);
                    if (o.matches("bölü|/") && b == 0) return "Sıfıra bölünmez.";
                    sayilar.set(i, o.matches("bölü|/") ? a / b : a * b); sayilar.remove(i + 1); islemler.remove(i);
                } else i++;
            }
            double sonuc = sayilar.get(0);
            for (int i = 0; i < islemler.size(); i++) sonuc += islemler.get(i).matches("eksi") ? -sayilar.get(i + 1) : sayilar.get(i + 1);
            return "Sonuç " + yaz(sonuc) + ".";
        }
        return null;
    }

    // ===================================================================== birim çevirme
    private static final Object[][] BIRIMLER = {
            // ad kalıbı, tür, taban birime çarpan
            {"kilometre|km", "u", 1000.0}, {"metre|m", "u", 1.0}, {"santimetre|santim|cm", "u", 0.01}, {"milimetre|mm", "u", 0.001},
            {"mil", "u", 1609.344}, {"deniz mili", "u", 1852.0}, {"yarda|yard", "u", 0.9144}, {"feet|fit|ayak", "u", 0.3048}, {"inç|inch", "u", 0.0254},
            {"kilogram|kilo|kg", "k", 1.0}, {"gram|gr", "k", 0.001}, {"ton", "k", 1000.0}, {"pound|libre|lb", "k", 0.45359237}, {"ons", "k", 0.028349523},
            {"litre|lt", "h", 1.0}, {"mililitre|ml", "h", 0.001}, {"galon", "h", 3.785411784}, {"bardak", "h", 0.2},
            {"km/s|kilometre saat", "v", 1.0}, {"mil saat|mph", "v", 1.609344},
    };
    private static Object[] birimBul(String ad) {
        for (Object[] b : BIRIMLER) if (ad.matches("(" + b[0] + ")(dir|dır|de|da|ye|ya|e|a|yi|yı|i|ı)?")) return b;
        return null;
    }
    private String birim(String c) {
        Matcher m = Pattern.compile(SAYI_RE + "\\s*(?:derece\\s*)?(fahrenhayt|fahrenheit|santigrat|celsius|derece)\\s*(?:kaç|ne kadar)\\s*(fahrenhayt|fahrenheit|santigrat|celsius|derece)").matcher(c);
        if (m.find()) {
            double v = sayiOku(m.group(1)); boolean fdan = m.group(2).startsWith("fahren");
            if (Double.isNaN(v)) return null;
            return fdan ? yaz(v) + " Fahrenhayt, " + yaz((v - 32) * 5 / 9) + " santigrat derece." : yaz(v) + " derece, " + yaz(v * 9 / 5 + 32) + " Fahrenhayt.";
        }
        m = Pattern.compile(SAYI_RE + "\\s*([a-zçğıöşü/ ]+?)\\s+(?:kaç|ne kadar|kaç tane|eder kaç)\\s+([a-zçğıöşü/ ]+?)(?:\\s+(?:eder|yapar|ediyor))?$").matcher(c);
        if (!m.find()) return null;
        Object[] a = birimBul(m.group(2).trim()), b = birimBul(m.group(3).trim());
        if (a == null || b == null || !a[1].equals(b[1])) return null;
        double v = sayiOku(m.group(1));
        if (Double.isNaN(v)) return null;
        double sonuc = v * (double) a[2] / (double) b[2];
        return yaz(v) + " " + m.group(2).trim() + ", " + (Math.abs(sonuc) < 0.01 ? String.format(TR, "%.4f", sonuc) : yaz(sonuc)) + " " + m.group(3).trim() + " eder.";
    }

    // ===================================================================== döviz
    private static final String[][] PARALAR = {{"dolar", "USD"}, {"euro", "EUR"}, {"avro", "EUR"}, {"sterlin", "GBP"}, {"pound sterlin", "GBP"},
            {"frank", "CHF"}, {"yen", "JPY"}, {"kanada doları", "CAD"}, {"avustralya doları", "AUD"}, {"lira", "TRY"}, {"tl", "TRY"}, {"türk lirası", "TRY"}};
    private static String para(String ad) {
        if (ad == null) return null;
        ad = ad.trim().replaceAll("('|\\s)(yı|yi|ı|i|a|e|ya|ye|ın|in|nın|nin)$", "").replaceAll("(ı|i|u|ü)$", "");
        for (String[] p : PARALAR) if (ad.equals(p[0]) || ad.equals(p[0].replaceAll("(ı|i|u|ü)$", ""))) return p[1];
        for (String[] p : PARALAR) if (ad.startsWith(p[0])) return p[1];
        return null;
    }
    private String doviz(String c) {
        if (!c.matches(".*(dolar|euro|avro|sterlin|frank|yen|lira|tl|kur).*")) return null;
        Matcher m = Pattern.compile("(?:" + SAYI_RE + "\\s*)?(dolar|euro|avro|sterlin|frank|yen|lira|tl|türk lirası)\\S*\\s*(?:kaç|ne kadar|kaç para)\\s*(dolar|euro|avro|sterlin|frank|yen|lira|tl)?").matcher(c);
        String kaynak, hedef; double miktar = 1;
        if (m.find()) {
            kaynak = para(m.group(2)); hedef = m.group(3) == null ? null : para(m.group(3));
            if (m.group(1) != null) miktar = sayiOku(m.group(1));
        } else if ((m = Pattern.compile("(dolar|euro|avro|sterlin|frank|yen)\\s*kuru").matcher(c)).find()) { kaynak = para(m.group(1)); hedef = null; }
        else return null;
        if (kaynak == null || Double.isNaN(miktar)) return null;
        if (hedef == null) hedef = "TRY".equals(kaynak) ? "USD" : "TRY";
        if (kaynak.equals(hedef)) return null;
        final String k = kaynak, h = hedef; final double mk = miktar;
        GozlukServis.arkada(() -> {
            String cevap;
            try {
                HttpURLConnection b = (HttpURLConnection) new URL("https://api.frankfurter.app/latest?from=" + k + "&to=" + h).openConnection();
                b.setConnectTimeout(8000); b.setReadTimeout(10000);
                JSONObject j = new JSONObject(new String(GozlukServis.oku(b.getInputStream()), StandardCharsets.UTF_8));
                double kur = j.getJSONObject("rates").getDouble(h);
                cevap = yaz(mk) + " " + paraAdi(k) + ", " + yaz(mk * kur) + " " + paraAdi(h) + " ediyor. Kur " + j.optString("date") + " tarihli.";
            } catch (Exception e) { cevap = "Döviz kurunu alamadım."; }
            String son = cevap; s.ana.post(() -> { s.gecmisEkle(c, son); s.konus(son); });
        });
        return "";
    }
    private static String paraAdi(String kod) {
        switch (kod) { case "USD": return "dolar"; case "EUR": return "euro"; case "GBP": return "sterlin"; case "CHF": return "İsviçre frangı";
            case "JPY": return "yen"; case "CAD": return "Kanada doları"; case "AUD": return "Avustralya doları"; default: return "lira"; }
    }

    // ===================================================================== dünya saati
    private static final String[][] SEHIRLER = {{"londra", "Europe/London"}, {"paris", "Europe/Paris"}, {"berlin", "Europe/Berlin"}, {"amsterdam", "Europe/Amsterdam"},
            {"roma", "Europe/Rome"}, {"madrid", "Europe/Madrid"}, {"moskova", "Europe/Moscow"}, {"bakü", "Asia/Baku"}, {"dubai", "Asia/Dubai"},
            {"new york", "America/New_York"}, {"nevyork", "America/New_York"}, {"washington", "America/New_York"}, {"chicago", "America/Chicago"},
            {"los angeles", "America/Los_Angeles"}, {"san francisco", "America/Los_Angeles"}, {"toronto", "America/Toronto"}, {"meksiko", "America/Mexico_City"},
            {"rio", "America/Sao_Paulo"}, {"tokyo", "Asia/Tokyo"}, {"seul", "Asia/Seoul"}, {"pekin", "Asia/Shanghai"}, {"şanghay", "Asia/Shanghai"},
            {"hong kong", "Asia/Hong_Kong"}, {"singapur", "Asia/Singapore"}, {"sidney", "Australia/Sydney"}, {"delhi", "Asia/Kolkata"}, {"hindistan", "Asia/Kolkata"},
            {"amerika", "America/New_York"}, {"ingiltere", "Europe/London"}, {"almanya", "Europe/Berlin"}, {"japonya", "Asia/Tokyo"}, {"çin", "Asia/Shanghai"}, {"kore", "Asia/Seoul"}};
    private String dunyaSaati(String c) {
        if (!c.contains("saat")) return null;
        for (String[] sh : SEHIRLER) if (c.matches(".*(?<!\\p{L})" + sh[0] + "('?(da|de|ta|te|nda|nde)|\\s).*saat.*")) {
            SimpleDateFormat f = new SimpleDateFormat("HH:mm", TR); f.setTimeZone(TimeZone.getTimeZone(sh[1]));
            int fark = (TimeZone.getTimeZone(sh[1]).getOffset(System.currentTimeMillis()) - TimeZone.getDefault().getOffset(System.currentTimeMillis())) / 60_000;
            StringBuilder ad = new StringBuilder();
            for (String p : sh[0].split(" ")) ad.append(ad.length() > 0 ? " " : "").append(p.substring(0, 1).toUpperCase(TR)).append(p.substring(1));
            return ad + "'da saat " + f.format(new Date()) + (fark == 0 ? ", burayla aynı." : ", burayla " + Math.abs(fark / 60) + (fark % 60 != 0 ? " buçuk" : "") + " saat " + (fark > 0 ? "ileride." : "geride."));
        }
        return null;
    }

    // ===================================================================== kronometre
    private String kronometre(String c) {
        if (!c.contains("kronometre") && !c.matches(".*(süre tut|süreyi durdur|kaç dakika oldu|ne kadar oldu).*")) return null;
        long simdi = System.currentTimeMillis();
        long gecen = kronoBirikmis + (kronoBas > 0 ? simdi - kronoBas : 0);
        if (c.matches(".*(sıfırla).*")) { kronoBas = 0; kronoBirikmis = 0; return "Kronometre sıfırlandı."; }
        if (c.matches(".*(durdur|bitir|(?<!\\p{L})dur(?!\\p{L})).*")) { if (kronoBas == 0) return gecen > 0 ? "Kronometre zaten duruyor: " + sure(gecen) : "Kronometre çalışmıyor.";
            kronoBirikmis = gecen; kronoBas = 0; return "Durdu. " + sure(gecen); }
        if (c.matches(".*(başlat|başla|(?<!\\p{L})aç(?!\\p{L})|devam|süre tut).*")) { if (kronoBas > 0) return "Zaten çalışıyor: " + sure(gecen); kronoBas = simdi; return gecen > 0 ? "Devam ediyor." : "Kronometre başladı."; }
        return gecen > 0 ? sure(gecen) + (kronoBas > 0 ? ", çalışıyor." : ".") : "Kronometre çalışmıyor. Kronometre başlat diyebilirsin.";
    }
    private static String sure(long ms) {
        long sn = ms / 1000, sa = sn / 3600, dk = sn % 3600 / 60; sn %= 60;
        return (sa > 0 ? sa + " saat " : "") + (dk > 0 ? dk + " dakika " : "") + sn + " saniye";
    }

    // ===================================================================== çalar saat (telefonun saat uygulaması)
    private String calarSaat(String c) {
        if (!c.matches(".*(uyandır|alarm kur|alarmı kur|alarm ayarla|çalar saat).*")) return null;
        Matcher m = Pattern.compile("(\\d{1,2})(?:[:. ](\\d{2}))?(?:'?(?:de|da|te|ta|e|a|ye|ya))?").matcher(c);
        if (!m.find()) return null;   // "10 dakika sonra alarm kur" gibi: hatırlatıcıya düşsün
        if (c.matches(".*\\d+\\s*(dakika|saniye|saat) sonra.*")) return null;
        int sa = Integer.parseInt(m.group(1)), dk = m.group(2) == null ? 0 : Integer.parseInt(m.group(2));
        if (c.matches(".*(buçuk).*") && m.group(2) == null) dk = 30;
        if (c.matches(".*(akşam|gece|öğleden sonra).*") && sa < 12 && !(c.contains("gece") && sa <= 4)) sa += 12;
        if (sa > 23 || dk > 59) return null;
        Intent i = new Intent(AlarmClock.ACTION_SET_ALARM).putExtra(AlarmClock.EXTRA_HOUR, sa).putExtra(AlarmClock.EXTRA_MINUTES, dk)
                .putExtra(AlarmClock.EXTRA_MESSAGE, "Remi").putExtra(AlarmClock.EXTRA_SKIP_UI, true).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        try { s.startActivity(i); return String.format(TR, "Alarm %02d:%02d için kuruldu.", sa, dk); }
        catch (Exception e) { return null; }   // saat uygulaması yoksa hatırlatıcıya düşsün
    }

    // ===================================================================== hafıza ("anahtarlar çekmecede" -> "anahtarlarım nerede")
    private String hafiza(String c, String asil) {
        Matcher m = Pattern.compile("^(hatırla|aklında olsun|aklında tut|unutma ki|bil ki)\\s*:?\\s+(.+)$").matcher(c);
        if (m.find() && !c.startsWith("hatırlat")) {
            int k = asil.toLowerCase(TR).indexOf(m.group(1)) + m.group(1).length();
            s.notEkle(asil.substring(Math.min(asil.length(), Math.max(0, k))).replaceFirst("^\\s*:?\\s*", ""));
            return "Tamam, aklımda.";
        }
        m = Pattern.compile("^(.+?)\\s+(nerede|nerde|nereye koydum|nereye bıraktım|neydi|ne zamandı|kaçtı)$").matcher(c);
        if (!m.find()) return null;
        String[] kelimeler = m.group(1).replaceAll("\\b(benim|bizim|en son|acaba)\\b", " ").trim().split("\\s+");
        try {
            JSONArray l = new JSONArray(s.ayar().getString("notlar", "[]"));
            for (int i = l.length() - 1; i >= 0; i--) {
                String not = l.getJSONObject(i).getString("metin"), kucuk = not.toLowerCase(TR);
                boolean hepsi = true;
                for (String w : kelimeler) { if (w.length() < 3) continue; String kok = w.substring(0, Math.min(w.length(), Math.max(4, w.length() - 3))); if (!kucuk.contains(kok)) { hepsi = false; break; } }
                if (hepsi) return "Notlarına göre: " + not + ". " + new SimpleDateFormat("d MMMM HH:mm", TR).format(new Date(l.getJSONObject(i).getLong("t"))) + " tarihinde kaydetmiştin.";
            }
        } catch (Exception ignored) { }
        return null;   // notlarda yoksa Remi'ye (ya da "telefon nerede"ye) gitsin
    }

    // ===================================================================== sabah özeti
    void brifing(boolean kendiliginden) {
        GozlukServis.arkada(() -> {
            Calendar c = Calendar.getInstance(); int sa = c.get(Calendar.HOUR_OF_DAY);
            StringBuilder b = new StringBuilder(sa < 12 ? "Günaydın! " : sa < 18 ? "İyi günler! " : "İyi akşamlar! ");
            b.append("Bugün ").append(new SimpleDateFormat("d MMMM EEEE", TR).format(c.getTime())).append(", saat ").append(new SimpleDateFormat("HH:mm", TR).format(c.getTime())).append(". ");
            String h = havaMetni(0, false); if (h != null) b.append(h).append(' ');
            String[] tv = new String[1];
            try { s.ana.post(() -> { synchronized (tv) { tv[0] = s.takvimOzeti() + " " + hatirlaticiOzeti(); tv.notify(); } });
                synchronized (tv) { if (tv[0] == null) tv.wait(3000); } } catch (InterruptedException ignored) { }
            if (tv[0] != null) b.append(tv[0]).append(' ');
            int bildirim = s.bildirimler.size(); if (bildirim > 0) b.append(bildirim).append(" okunmamış bildirim var. ");
            if (s.gozPil >= 0 && s.gozPil < 40) b.append("Gözlük pili yüzde ").append(s.gozPil).append(". ");
            String son = b.toString().trim();
            s.ana.post(() -> { s.gecmisEkle(kendiliginden ? "Sabah özeti" : "Günaydın", son); s.konus(son); });
        });
    }
    private String hatirlaticiOzeti() {
        try {
            JSONArray l = new JSONArray(s.ayar().getString("hatirlatici", "[]"));
            Calendar gece = Calendar.getInstance(); gece.set(Calendar.HOUR_OF_DAY, 23); gece.set(Calendar.MINUTE, 59);
            int n = 0; String ilk = null;
            for (int i = 0; i < l.length(); i++) { JSONObject o = l.getJSONObject(i); if (o.getLong("zaman") <= gece.getTimeInMillis()) { n++; if (ilk == null) ilk = new SimpleDateFormat("HH:mm", TR).format(new Date(o.getLong("zaman"))) + ", " + o.getString("metin"); } }
            return n == 0 ? "" : "Bugün " + n + " hatırlatıcın var, ilki " + ilk + ".";
        } catch (Exception e) { return ""; }
    }

    // ===================================================================== odak modu
    private String odak(String c) {
        if (!c.matches(".*(odak|odaklan|pomodoro|çalışma modu|ders modu).*")) return null;
        if (c.matches(".*(kapat|bitir|durdur|iptal).*")) { odakBitir(false); return "Odak modu kapandı."; }
        Matcher m = Pattern.compile("(\\d+|bir|iki|üç|on beş|yirmi|otuz|kırk beş|elli)\\s*(dakika|saat)").matcher(c);
        long dk = 25;
        if (m.find()) { int n = GozlukServis.sayi(m.group(1)); dk = "saat".equals(m.group(2)) ? n * 60L : n; }
        if (dk <= 0) dk = 25;
        s.ayar().edit().putBoolean("rahatsiz_etme", true).apply();
        if (odakBitti != null) s.ana.removeCallbacks(odakBitti);
        odakBitti = () -> odakBitir(true);
        s.ana.postDelayed(odakBitti, dk * 60_000L);
        return dk + " dakikalık odak başladı. Bildirimleri okumayacağım, aramalar ve hatırlatıcılar devam eder. Bitince haber veririm.";
    }
    private void odakBitir(boolean sureDoldu) {
        if (odakBitti != null) s.ana.removeCallbacks(odakBitti);
        odakBitti = null;
        s.ayar().edit().putBoolean("rahatsiz_etme", false).apply();
        if (sureDoldu) { s.yaz("BIP:4"); s.konus("Odak süresi bitti. Beş dakika mola ver, biraz su iç." + (s.bildirimler.isEmpty() ? "" : " Bu arada " + s.bildirimler.size() + " bildirim geldi.")); }
    }

    // ===================================================================== hava: yarın, yağmur, güneş
    private String havaEk(String c) {
        boolean yarin = c.contains("yarın");
        boolean gunes = c.matches(".*(güneş ne zaman|gün batımı|gün doğumu|hava ne zaman karar|hava ne zaman ağar|akşam ezanı).*");
        boolean yagmur = c.matches(".*(şemsiye|yağmur yağacak|yağmur var mı|kar yağacak|yağış var mı).*");
        boolean havaYarin = yarin && c.matches(".*(hava|derece|sıcaklık|soğuk|sıcak).*");
        if (!gunes && !yagmur && !havaYarin) return null;
        GozlukServis.arkada(() -> {
            String cevap = gunes ? gunesMetni(yarin ? 1 : 0) : havaMetni(yarin ? 1 : 0, yagmur);
            String son = cevap == null ? "Hava bilgisini alamadım. Konum izni açık mı?" : cevap;
            s.ana.post(() -> { s.gecmisEkle(c, son); s.konus(son); });
        });
        return "";
    }
    private JSONObject havaAl() throws Exception {
        double[] k = s.konum();
        if (k == null) return null;
        HttpURLConnection b = (HttpURLConnection) new URL(String.format(Locale.ROOT, "https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f"
                + "&current=temperature_2m,weather_code&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset"
                + "&timezone=auto&forecast_days=2", k[0], k[1])).openConnection();
        b.setConnectTimeout(8000); b.setReadTimeout(10000);
        return new JSONObject(new String(GozlukServis.oku(b.getInputStream()), StandardCharsets.UTF_8));
    }
    /** Arka planda çağır. gun: 0 bugün, 1 yarın. */
    String havaMetni(int gun, boolean yagmurOdakli) {
        try {
            JSONObject j = havaAl(); if (j == null) return null;
            JSONObject g = j.getJSONObject("daily");
            int ihtimal = g.getJSONArray("precipitation_probability_max").optInt(gun, 0);
            String gunAd = gun == 0 ? "Bugün" : "Yarın";
            if (yagmurOdakli) return gunAd + " yağış ihtimali yüzde " + ihtimal + ". " + (ihtimal >= 50 ? "Şemsiyeni al." : ihtimal >= 25 ? "Küçük bir şemsiye iyi olabilir." : "Şemsiyeye gerek yok.");
            String bas = gun == 0 && j.has("current") ? "Şu an " + Math.round(j.getJSONObject("current").getDouble("temperature_2m")) + " derece, "
                    + GozlukServis.havaAdi(j.getJSONObject("current").getInt("weather_code")) + ". " : gunAd + " " + GozlukServis.havaAdi(g.getJSONArray("weather_code").getInt(gun)) + ". ";
            return bas + (gun == 0 ? "Bugün en yüksek " : "En yüksek ") + Math.round(g.getJSONArray("temperature_2m_max").getDouble(gun)) + ", en düşük "
                    + Math.round(g.getJSONArray("temperature_2m_min").getDouble(gun)) + " derece" + (ihtimal >= 30 ? ", yağış ihtimali yüzde " + ihtimal : "") + ".";
        } catch (Exception e) { return null; }
    }
    private String gunesMetni(int gun) {
        try {
            JSONObject j = havaAl(); if (j == null) return null;
            String dogus = j.getJSONObject("daily").getJSONArray("sunrise").getString(gun), batis = j.getJSONObject("daily").getJSONArray("sunset").getString(gun);
            return (gun == 0 ? "Bugün" : "Yarın") + " güneş " + dogus.substring(11, 16) + "'da doğuyor, " + batis.substring(11, 16) + "'da batıyor.";
        } catch (Exception e) { return null; }
    }

    // ===================================================================== park yeri
    private String park(String c) {
        boolean kaydet = c.matches(".*(park ettim|park yerini kaydet|park yerimi kaydet|arabayı buraya bıraktım|arabamı buraya|burayı kaydet|bu konumu kaydet|bu yeri kaydet).*");
        boolean bul = c.matches(".*(arabam nerede|arabam nerde|arabama|park yerim|arabayı nereye|aracım nerede|kaydettiğim yer nerede|kaydettiğim yere).*");
        if (!kaydet && !bul) return null;
        if (kaydet) {
            tazeKonum(l -> {
                if (l == null) { s.konus("Konumu alamadım. Konum izni açık mı?"); return; }
                s.ayar().edit().putString("park", l.getLatitude() + "," + l.getLongitude() + "," + System.currentTimeMillis() + "," + Math.round(l.getAccuracy())).apply();
                s.konus("Burayı kaydettim" + (l.getAccuracy() > 60 ? ", ama konum " + Math.round(l.getAccuracy()) + " metre hassasiyetinde." : ".") + " Arabam nerede diye sorabilirsin.");
                GozlukServis.arkada(() -> { String adr = adres(l.getLatitude(), l.getLongitude()); if (adr != null) s.notEkle("Park yeri: " + adr); });
            });
            return "";
        }
        String[] p = s.ayar().getString("park", "").split(",");
        if (p.length < 3) return "Kayıtlı bir park yeri yok. Park ettiğinde arabamı park ettim de.";
        double en = Double.parseDouble(p[0]), boy = Double.parseDouble(p[1]); long ne = Long.parseLong(p[2]);
        if (c.matches(".*(götür|yol tarifi|haritada).*")) { haritaAc("google.navigation:q=" + en + "," + boy + "&mode=w", "geo:" + en + "," + boy + "?q=" + en + "," + boy); return "Park yerine yürüyüş tarifini açtım."; }
        tazeKonum(l -> {
            String zaman = sure(System.currentTimeMillis() - ne).replaceAll(" \\d+ saniye$", "");
            if (l == null) { s.konus("Şu anki konumunu alamadım. Park yerini " + zaman + " önce kaydetmiştin."); return; }
            float[] sonuc = new float[2];
            Location.distanceBetween(l.getLatitude(), l.getLongitude(), en, boy, sonuc);
            float mesafe = sonuc[0];
            String yon = yonAdi(sonuc[1]);
            s.konus(mesafe < 25 ? "Arabana çok yakınsın, buralarda olmalı." : "Araban " + yon + " yönünde, yaklaşık " + mesafeYaz(mesafe) + " uzakta. " + zaman.trim() + " önce kaydettin. Yol tarifi için arabama götür de.");
        });
        return "";
    }
    static String yonAdi(float derece) {
        String[] y = {"kuzey", "kuzeydoğu", "doğu", "güneydoğu", "güney", "güneybatı", "batı", "kuzeybatı"};
        return y[(int) Math.round(((derece % 360) + 360) % 360 / 45.0) % 8];
    }
    static String mesafeYaz(float m) { return m < 1000 ? (Math.round(m / 10) * 10) + " metre" : yaz(Math.round(m / 100) / 10.0) + " kilometre"; }

    interface KonumGeri { void al(Location l); }
    /** GPS'ten taze konum (en fazla 12 sn), olmazsa son bilinen. Ana iş parçacığında döner. */
    void tazeKonum(KonumGeri geri) {
        LocationManager lm = s.getSystemService(LocationManager.class);
        boolean ince = izinli(android.Manifest.permission.ACCESS_FINE_LOCATION);
        if (!ince && !izinli(android.Manifest.permission.ACCESS_COARSE_LOCATION)) { geri.al(null); return; }
        String saglayici = ince && lm.isProviderEnabled(LocationManager.GPS_PROVIDER) ? LocationManager.GPS_PROVIDER : LocationManager.NETWORK_PROVIDER;
        Location son = null;
        try { for (String p : lm.getProviders(true)) { Location l = lm.getLastKnownLocation(p); if (l != null && (son == null || l.getTime() > son.getTime())) son = l; } } catch (SecurityException ignored) { }
        Location sonBilinen = son;
        if (sonBilinen != null && System.currentTimeMillis() - sonBilinen.getTime() < 20_000 && sonBilinen.getAccuracy() < 30) { geri.al(sonBilinen); return; }
        final boolean[] bitti = {false};
        Runnable zamanAsimi = () -> { if (!bitti[0]) { bitti[0] = true; geri.al(sonBilinen); } };
        s.ana.postDelayed(zamanAsimi, 12_000);
        try {
            if (Build.VERSION.SDK_INT >= 30) {
                lm.getCurrentLocation(saglayici, null, s.getMainExecutor(), l -> { if (!bitti[0]) { bitti[0] = true; s.ana.removeCallbacks(zamanAsimi); geri.al(l != null ? l : sonBilinen); } });
            } else {
                lm.requestSingleUpdate(saglayici, new android.location.LocationListener() {
                    @Override public void onLocationChanged(Location l) { if (!bitti[0]) { bitti[0] = true; s.ana.removeCallbacks(zamanAsimi); geri.al(l); } }
                    @Override public void onStatusChanged(String p, int st, android.os.Bundle e) { }
                    @Override public void onProviderEnabled(String p) { }
                    @Override public void onProviderDisabled(String p) { }
                }, s.getMainLooper());
            }
        } catch (Exception e) { s.ana.removeCallbacks(zamanAsimi); if (!bitti[0]) { bitti[0] = true; geri.al(sonBilinen); } }
    }
    String adres(double en, double boy) {
        if (!Geocoder.isPresent()) return null;
        try { List<Address> a = new Geocoder(s, TR).getFromLocation(en, boy, 1); return a == null || a.isEmpty() ? null : a.get(0).getAddressLine(0); }
        catch (Exception e) { return null; }
    }

    // ===================================================================== yol tarifi ve yakındaki yerler
    private String yol(String c, String asil) {
        Matcher m = Pattern.compile("^(?:beni\\s+)?(.+?)\\s+(?:için\\s+)?(?:yol tarifi(?: al| ver)?|nasıl giderim|nasıl gidilir|nasıl gideceğim|götür|yönlendir|navigasyon(?:u aç)?|navigasyonu başlat)$").matcher(c);
        if (m.find()) {
            String yer = m.group(1);
            if (yer.contains("'")) yer = yer.substring(0, yer.indexOf('\''));
            else if (yer.matches(".*[aeıioöuü](ya|ye|na|ne)$")) yer = yer.substring(0, yer.length() - 2);
            yer = yer.replaceAll("\\b(yürüyerek|yürüyüşle|arabayla|bisikletle|toplu taşımayla|otobüsle|metroyla)\\b", "").trim();
            if (yer.isEmpty() || yer.matches("(arabam|araba|park yeri|park yerim)")) return null;
            String mod = c.matches(".*(yürüyerek|yürüyüşle).*") ? "w" : c.matches(".*bisiklet.*") ? "b" : c.matches(".*(toplu taşıma|otobüs|metro).*") ? "r" : "d";
            String q = URLEncoder.encode(yer, StandardCharsets.UTF_8);
            boolean ok = "r".equals(mod) ? haritaAc("https://www.google.com/maps/dir/?api=1&travelmode=transit&destination=" + q, null)
                    : haritaAc("google.navigation:q=" + q + "&mode=" + mod, "geo:0,0?q=" + q);
            return ok ? yer + " için yol tarifini başlattım. Yönlendirmeler telefondan sesli gelecek." : "Harita uygulaması bulunamadı.";
        }
        m = Pattern.compile("^(?:en yakın|yakındaki|yakınlarda|buralarda)\\s+(.+?)(?:\\s+(?:nerede|nerde|var mı|hangisi|bul|göster))?$").matcher(c);
        if (m.find()) {
            String ne = m.group(1).trim();
            return haritaAc("geo:0,0?q=" + URLEncoder.encode(ne, StandardCharsets.UTF_8), null) ? "Yakındaki " + ne + " yerlerini haritada açtım." : "Harita uygulaması bulunamadı.";
        }
        return null;
    }
    private boolean haritaAc(String uri, String yedek) {
        try { s.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(uri)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true; }
        catch (ActivityNotFoundException e) {
            if (yedek == null) return false;
            try { s.startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(yedek)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); return true; } catch (Exception e2) { return false; }
        } catch (Exception e) { return false; }
    }

    // ===================================================================== rehber, arama, SMS
    /** "annemi" / "ali'ye" / "ayşe" -> {ad, numara} */
    String[] kisiBul(String ham) {
        if (!izinli(android.Manifest.permission.READ_CONTACTS)) return null;
        String temel = ham.trim().replaceAll("\\b(bir|lütfen|hemen|şimdi)\\b", "").trim();
        List<String> adaylar = new ArrayList<>();
        if (temel.contains("'")) adaylar.add(temel.substring(0, temel.indexOf('\'')).trim());
        String duz = temel.replace("'", "");
        adaylar.add(duz);
        for (String ek : new String[]{"nı", "ni", "nu", "nü", "yı", "yi", "yu", "yü", "ya", "ye", "na", "ne", "ı", "i", "u", "ü", "a", "e"})
            if (duz.endsWith(ek) && duz.length() - ek.length() >= 2) adaylar.add(duz.substring(0, duz.length() - ek.length()));
        String[] en = null; int puan = 0;
        try (Cursor k = s.getContentResolver().query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                new String[]{ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER, ContactsContract.CommonDataKinds.Phone.IS_SUPER_PRIMARY}, null, null, null)) {
            while (k != null && k.moveToNext()) {
                String ad = k.getString(0), no = k.getString(1);
                if (ad == null || no == null) continue;
                String a = ad.toLowerCase(TR).trim(), ilk = a.split("\\s+")[0];
                for (int i = 0; i < adaylar.size(); i++) {
                    String d = adaylar.get(i); if (d.length() < 2) continue;
                    int p = a.equals(d) ? 100 : ilk.equals(d) ? 80 : a.startsWith(d + " ") ? 70 : d.length() >= 4 && a.contains(d) ? 40 : 0;
                    if (p == 0) continue;
                    p -= i; if (k.getInt(2) == 1) p += 2;
                    if (p > puan) { puan = p; en = new String[]{ad, no}; }
                }
            }
        } catch (Exception ignored) { }
        return en;
    }
    private String ara(String c) {
        Matcher m = Pattern.compile("^(.+?)\\s+(ara|arar mısın|arayabilir misin|aransın|telefon et|telefonla ara)$").matcher(c);
        if (!m.find()) return null;
        String kim = m.group(1).replaceAll("^(şimdi|hemen|lütfen)\\s+", "");
        if (kim.matches(".*(internette|google'da|webde|haritada|yol|şarkı|telefonumu|telefonu).*")) return null;
        String[] k = kisiBul(kim);
        if (k == null) return izinli(android.Manifest.permission.READ_CONTACTS) || kim.split("\\s+").length > 2 ? null : "Rehber izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        if (!izinli(android.Manifest.permission.CALL_PHONE)) return "Arama izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        s.ertele(() -> {
            try { s.startActivity(new Intent(Intent.ACTION_CALL, Uri.parse("tel:" + Uri.encode(k[1]))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
            catch (Exception e) { s.konus("Arayamadım."); }
        }, 3500);
        return k[0] + " aranıyor. Vazgeçmek için dokun.";
    }
    private String sms(String c, String asil) {
        Matcher m = Pattern.compile("^(.+?)\\s+(?:mesaj|sms)\\s+(?:at|gönder|yaz|yolla|çek)\\s*:?\\s*(.*)$").matcher(c);
        if (!m.find()) return null;
        String kimHam = m.group(1).replaceAll("^(şimdi|hemen|lütfen)\\s+", "");
        String metin = m.group(2).trim();
        if (!metin.isEmpty()) {   // asıl yazımıyla al
            int i = asil.toLowerCase(TR).lastIndexOf(metin);
            if (i >= 0) metin = asil.substring(i, i + metin.length());
        }
        if (metin.isEmpty()) return "Ne yazayım? Örneğin: Ali'ye mesaj at geliyorum.";
        String[] k = kisiBul(kimHam);
        if (k == null) return izinli(android.Manifest.permission.READ_CONTACTS) ? "Rehberde " + kimHam + " bulamadım." : "Rehber izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        if (!izinli(android.Manifest.permission.SEND_SMS)) return "SMS izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        String son = metin;
        s.onayla(() -> s.konus(smsGonder(k[1], son) ? "Gönderildi." : "Gönderemedim."));
        return k[0] + " kişisine SMS: " + metin + ". Göndermek için iki kez dokun.";
    }
    @SuppressWarnings("deprecation")
    private boolean smsGonder(String no, String metin) {
        try {
            SmsManager sm = Build.VERSION.SDK_INT >= 31 ? s.getSystemService(SmsManager.class) : SmsManager.getDefault();
            ArrayList<String> parcalar = sm.divideMessage(metin);
            sm.sendMultipartTextMessage(no, null, parcalar, null, null);
            return true;
        } catch (Exception e) { return false; }
    }
    private String cevapsiz(String c) {
        if (!c.matches(".*(kim aradı|cevapsız arama|kimler aradı|beni arayan|arayan oldu mu|son arama).*")) return null;
        if (!izinli(android.Manifest.permission.READ_CALL_LOG)) return "Arama geçmişi izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        StringBuilder b = new StringBuilder(); int n = 0;
        try (Cursor k = s.getContentResolver().query(CallLog.Calls.CONTENT_URI, new String[]{CallLog.Calls.CACHED_NAME, CallLog.Calls.NUMBER, CallLog.Calls.DATE},
                CallLog.Calls.TYPE + "=? AND " + CallLog.Calls.DATE + ">?", new String[]{String.valueOf(CallLog.Calls.MISSED_TYPE), String.valueOf(System.currentTimeMillis() - 86_400_000L)},
                CallLog.Calls.DATE + " DESC")) {
            while (k != null && k.moveToNext()) {
                n++;
                if (n <= 4) { String ad = k.getString(0); b.append(ad == null || ad.isEmpty() ? "bilinmeyen numara" : ad).append(", ")
                        .append(new SimpleDateFormat("HH:mm", TR).format(new Date(k.getLong(2)))).append(". "); }
            }
        } catch (Exception e) { return "Arama geçmişini okuyamadım."; }
        return n == 0 ? "Son 24 saatte cevapsız arama yok." : "Son 24 saatte " + n + " cevapsız arama var. " + b;
    }

    // ===================================================================== konum paylaş, acil durum
    private String konumPaylas(String c) {
        Matcher m = Pattern.compile("^(?:konumumu|yerimi|nerede olduğumu)\\s+(.+?)\\s+(?:gönder|at|yolla|paylaş)$").matcher(c);
        if (!m.find()) return null;
        String[] k = kisiBul(m.group(1));
        if (k == null) return izinli(android.Manifest.permission.READ_CONTACTS) ? "Rehberde " + m.group(1) + " bulamadım." : "Rehber izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        if (!izinli(android.Manifest.permission.SEND_SMS)) return "SMS izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        s.onayla(() -> tazeKonum(l -> {
            if (l == null) { s.konus("Konumu alamadım."); return; }
            s.konus(smsGonder(k[1], "Konumum: https://maps.google.com/?q=" + l.getLatitude() + "," + l.getLongitude()) ? "Konumun gönderildi." : "Gönderemedim.");
        }));
        return "Konumun " + k[0] + " kişisine SMS ile gidecek. Onaylamak için iki kez dokun.";
    }
    private String acil(String c) {
        if (!c.matches(".*(acil durum|imdat|yardım çağır|yardım lazım|kaza geçirdim|kendimi kötü hissediyorum ara).*")) return null;
        String kisi = s.ayar().getString("acil_kisi", "").trim();
        if (kisi.isEmpty()) return "Acil durum kişisi ayarlı değil. Remi Gözlük uygulamasında Ayarlar'dan ekle. Gerekirse 112'yi ara de.";
        String[] k = kisi.matches("[+\\d][\\d ()-]{5,}") ? new String[]{kisi, kisi} : kisiBul(kisi.toLowerCase(TR));
        if (k == null) return "Acil durum kişisini rehberde bulamadım.";
        boolean smsAcik = s.acik("acil_sms", true), araAcik = s.acik("acil_ara", true);
        if (!smsAcik && !araAcik) return "Acil durumda ne yapacağım kapalı. Remi Gözlük'te Ayarlar, Acil durum bölümünden konum gönderme ya da aramayı aç. Gerekirse 112'yi ara de.";
        s.onayla(() -> {
            Runnable arama = () -> {
                if (!araAcik) return;
                try { s.startActivity(new Intent(izinli(android.Manifest.permission.CALL_PHONE) ? Intent.ACTION_CALL : Intent.ACTION_DIAL, Uri.parse("tel:" + Uri.encode(k[1]))).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); }
                catch (Exception ignored) { }
            };
            if (!smsAcik) { s.konus("Şimdi " + k[0] + " kişisini arıyorum."); s.ana.postDelayed(arama, 2500); return; }
            tazeKonum(l -> {
                String metin = "ACİL: Remi Gözlük'ten yardım istendi." + (l == null ? "" : " Konum: https://maps.google.com/?q=" + l.getLatitude() + "," + l.getLongitude());
                boolean gitti = izinli(android.Manifest.permission.SEND_SMS) && smsGonder(k[1], metin);
                s.konus((gitti ? "Konumun " + k[0] + " kişisine gönderildi." : "Konum mesajı gönderilemedi, SMS izni yok.") + (araAcik ? " Şimdi arıyorum." : ""));
                s.ana.postDelayed(arama, 3500);
            });
        }, 15_000);
        s.yaz("BIP:4");
        return "Acil durum. " + k[0] + " kişisine " + (smsAcik && araAcik ? "konumunu gönderip arayacağım" : smsAcik ? "konumunu göndereceğim" : "arayacağım") + ". Onaylamak için iki kez dokun.";
    }

    // ===================================================================== telefon: fener, zil, adım, uygulama
    private String fener(String c) {
        if (!c.matches(".*(fener|flaş|el feneri).*")) return null;
        boolean ac = !c.matches(".*(kapat|söndür).*");
        try {
            CameraManager cm = s.getSystemService(CameraManager.class);
            for (String id : cm.getCameraIdList()) {
                Boolean var = cm.getCameraCharacteristics(id).get(CameraCharacteristics.FLASH_INFO_AVAILABLE);
                if (var != null && var) { cm.setTorchMode(id, ac); return ac ? "Fener açık." : "Fener kapandı."; }
            }
            return "Bu telefonda fener yok.";
        } catch (Exception e) { return "Feneri açamadım."; }
    }
    private String zilModu(String c) {
        if (!c.matches(".*(telefonu|telefonun|zil).*(sessize|titreşime|sesini aç|sesli moda|normale|zil sesini aç).*|.*zili (kapat|aç).*")) return null;
        AudioManager am = s.getSystemService(AudioManager.class);
        try {
            if (c.matches(".*(sessize|titreşime|zili kapat).*")) { am.setRingerMode(AudioManager.RINGER_MODE_VIBRATE); return "Telefon titreşimde."; }
            am.setRingerMode(AudioManager.RINGER_MODE_NORMAL); return "Telefonun zili açık.";
        } catch (SecurityException e) { return "Bunun için telefonda rahatsız etmeyin erişimi gerekiyor."; }
    }
    private String adim(String c) {
        if (!c.matches(".*(kaç adım|adım sayım|adımım|ne kadar yürüdüm|bugün kaç adım).*")) return null;
        if (Build.VERSION.SDK_INT >= 29 && !izinli(android.Manifest.permission.ACTIVITY_RECOGNITION)) return "Hareket izni yok. Remi Gözlük uygulamasında Ayarlar, İzinler'den açabilirsin.";
        adimKaydol();
        int bugun = bugunkuAdim();
        if (bugun < 0) return "Bu telefonda adım sayar yok ya da henüz ölçüm gelmedi.";
        return "Bugün yaklaşık " + yaz(bugun) + " adım attın" + (bugun >= 10000 ? ", harika!" : bugun >= 6000 ? "." : ". Biraz yürüyüşe ne dersin?") + " Yaklaşık " + yaz(Math.round(bugun * 0.75 / 100) / 10.0) + " kilometre.";
    }
    void adimKaydol() {
        if (adimDinle != null) return;
        if (Build.VERSION.SDK_INT >= 29 && !izinli(android.Manifest.permission.ACTIVITY_RECOGNITION)) return;
        SensorManager sm = s.getSystemService(SensorManager.class);
        Sensor sayac = sm.getDefaultSensor(Sensor.TYPE_STEP_COUNTER);
        if (sayac == null) return;
        adimDinle = new SensorEventListener() {
            @Override public void onSensorChanged(SensorEvent e) {
                long toplam = (long) e.values[0];
                String gun = new SimpleDateFormat("yyyyMMdd", Locale.ROOT).format(new Date());
                android.content.SharedPreferences a = s.ayar();
                if (!gun.equals(a.getString("adim_gun", "")) || toplam < a.getLong("adim_bas", 0)) a.edit().putString("adim_gun", gun).putLong("adim_bas", toplam).apply();
                a.edit().putLong("adim_son", toplam).apply();
            }
            @Override public void onAccuracyChanged(Sensor x, int y) { }
        };
        sm.registerListener(adimDinle, sayac, SensorManager.SENSOR_DELAY_NORMAL, 60_000_000);
    }
    int bugunkuAdim() {
        android.content.SharedPreferences a = s.ayar();
        if (!a.contains("adim_son")) return -1;
        String gun = new SimpleDateFormat("yyyyMMdd", Locale.ROOT).format(new Date());
        if (!gun.equals(a.getString("adim_gun", ""))) return 0;
        return (int) Math.max(0, a.getLong("adim_son", 0) - a.getLong("adim_bas", 0));
    }
    private String uygulamaAc(String c) {
        Matcher m = Pattern.compile("^(.+?)(?:'?(?:y?[ıiuü]|n[ıiuü]))?\\s+(?:uygulamasını\\s+)?(?:aç|başlat)$").matcher(c);
        if (!m.find()) return null;
        String ad = m.group(1).replaceAll("\\s+uygulaması$", "").replace("'", "").trim();
        if (ad.length() < 2 || ad.matches("(müzik|müziği|şarkı|ses|sesi|fener|ışık|zil|çeviri.*|rahatsız etme|sessiz mod|odak.*)")) return null;
        PackageManager pm = s.getPackageManager();
        List<ResolveInfo> l = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
        ResolveInfo en = null; int puan = 0;
        for (ResolveInfo r : l) {
            String etiket = r.loadLabel(pm).toString().toLowerCase(TR);
            int p = etiket.equals(ad) ? 3 : etiket.startsWith(ad) ? 2 : ad.length() >= 4 && etiket.contains(ad) ? 1 : 0;
            if (p > puan) { puan = p; en = r; }
        }
        if (en == null) return null;
        try {
            s.startActivity(pm.getLaunchIntentForPackage(en.activityInfo.packageName).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
            return en.loadLabel(pm) + " açıldı.";
        } catch (Exception e) { return "Açamadım."; }
    }
    private String medyaSar(String c) {
        Matcher m = Pattern.compile("(\\d+|on|yirmi|otuz|bir|iki|beş)\\s*(saniye|dakika)\\s*(ileri|geri)").matcher(c);
        if (!m.find()) return null;
        MediaController mc = s.calan();
        if (mc == null || mc.getPlaybackState() == null) return "Çalan bir şey yok.";
        long ms = GozlukServis.sayi(m.group(1)) * ("dakika".equals(m.group(2)) ? 60_000L : 1000L);
        PlaybackState ps = mc.getPlaybackState();
        long simdi = ps.getPosition() + (ps.getState() == PlaybackState.STATE_PLAYING ? (long) ((android.os.SystemClock.elapsedRealtime() - ps.getLastPositionUpdateTime()) * ps.getPlaybackSpeed()) : 0);
        mc.getTransportControls().seekTo(Math.max(0, simdi + ("geri".equals(m.group(3)) ? -ms : ms)));
        s.yaz("BIP:2");
        return "";
    }

    // ===================================================================== bildirim özeti (Remi)
    private void bildirimOzeti() {
        if (s.bildirimler.isEmpty()) { s.konus("Yeni bildirim yok."); return; }
        StringBuilder b = new StringBuilder();
        for (GozlukServis.Bildirim x : s.bildirimler) b.append("- ").append(x.uygulama).append(", ").append(x.kim).append(": ").append(x.metin).append('\n');
        s.remiyeSor("Bildirimleri özetle", "Aşağıdaki telefon bildirimlerini sesli asistan olarak en fazla üç kısa cümleyle özetle; önemli olanı öne al, liste kullanma.\n\n" + b, null);
    }

    // ===================================================================== Remi'ye bağlam
    /** Remi'ye giden soruya eklenen kısa bağlam: tarih-saat, şehir ve (ayar açıksa) son birkaç konuşma. */
    String baglam() {
        StringBuilder b = new StringBuilder();
        b.append("Şu an: ").append(new SimpleDateFormat("d MMMM yyyy EEEE HH:mm", TR).format(new Date())).append(". ");
        String sehir = s.ayar().getString("sehir", "");
        if (!sehir.isEmpty()) b.append("Kullanıcının konumu: ").append(sehir).append(". ");
        if (s.acik("baglam", true)) {
            try {
                JSONArray l = new JSONArray(s.ayar().getString("gecmis", "[]"));
                StringBuilder g = new StringBuilder();
                for (int i = Math.max(0, l.length() - 3); i < l.length(); i++) {
                    JSONObject o = l.getJSONObject(i);
                    if (System.currentTimeMillis() - o.getLong("t") > 10 * 60_000L) continue;
                    g.append("Kullanıcı: ").append(GozlukServis.kirp(o.getString("s"), 200)).append("\nSen: ").append(GozlukServis.kirp(o.getString("c"), 300)).append('\n');
                }
                if (g.length() > 0) b.append("Az önceki konuşma (devam sorusu olabilir):\n").append(g);
            } catch (Exception ignored) { }
        }
        return b.toString();
    }

    // ===================================================================== her dakika
    void dakikalik() {
        dakikaSayac++;
        Calendar c = Calendar.getInstance(); int sa = c.get(Calendar.HOUR_OF_DAY);
        String gun = new SimpleDateFormat("yyyyMMdd", Locale.ROOT).format(c.getTime());
        // sabah özeti: günün ilk bağlantısında (05:00-11:59) bir kez
        if (s.bagliMi() && sa >= 5 && sa < 12 && s.acik("sabah_ozeti", true) && !gun.equals(s.ayar().getString("ozet_gun", ""))
                && System.currentTimeMillis() - s.bagliZaman > 20_000) {
            s.ayar().edit().putString("ozet_gun", gun).apply();
            brifing(true);
        }
        // mola / su hatırlatması: bağlıyken saatte bir, 09-22 arası
        if (s.bagliMi() && s.acik("mola_hatirlat", false) && sa >= 9 && sa < 22 && System.currentTimeMillis() - s.ayar().getLong("son_mola", 0) > 60 * 60_000L
                && System.currentTimeMillis() - s.bagliZaman > 30 * 60_000L) {
            s.ayar().edit().putLong("son_mola", System.currentTimeMillis()).apply();
            String[] m = {"Bir bardak su içme zamanı.", "Bir saattir buradasın, kalkıp biraz esne.", "Gözlerini dinlendir: yirmi saniye uzağa bak.", "Omuzlarını gevşet, derin bir nefes al."};
            s.konus(m[(int) (System.currentTimeMillis() / 3_600_000L % m.length)]);
        }
        // telefon pili
        BatteryManager bm = s.getSystemService(BatteryManager.class);
        int tel = bm.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY);
        if (s.bagliMi() && s.acik("tel_pil_uyari", true) && tel > 0 && tel <= 15 && !bm.isCharging() && !s.ayar().getBoolean("tel_pil_uyarildi", false)) {
            s.ayar().edit().putBoolean("tel_pil_uyarildi", true).apply();
            s.konus("Telefonun pili yüzde " + tel + ". Şarja takmayı unutma.");
        }
        if (tel > 25 && s.ayar().getBoolean("tel_pil_uyarildi", false)) s.ayar().edit().putBoolean("tel_pil_uyarildi", false).apply();
        // şehir (Remi'nin bağlamı için) saatte bir
        if (dakikaSayac % 60 == 1) GozlukServis.arkada(() -> {
            double[] k = s.konum();
            if (k == null || !Geocoder.isPresent()) return;
            try { List<Address> a = new Geocoder(s, TR).getFromLocation(k[0], k[1], 1);
                if (a != null && !a.isEmpty()) { Address x = a.get(0);
                    String sehir = (x.getSubAdminArea() != null ? x.getSubAdminArea() + ", " : "") + (x.getAdminArea() != null ? x.getAdminArea() : "");
                    if (!sehir.isEmpty()) s.ayar().edit().putString("sehir", sehir).apply(); } } catch (Exception ignored) { }
        });
        adimKaydol();
    }
}
