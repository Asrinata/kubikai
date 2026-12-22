package com.asrin.kubik;

import java.io.ByteArrayOutputStream;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.TreeMap;
import java.util.zip.CRC32;

/**
 * Gözlükten BLE ile gelen fotoğrafı birleştirir (gozluk/KAMERA_PLAN.md bölüm 5).
 *
 * KONTROL: "FOTO+ &lt;bayt&gt; &lt;crc32 hex&gt;" → 0005'ten parçalar (2 bayt sıra no, küçük uçlu + veri) → KONTROL: "FOTO." ya da "FOTO! &lt;neden&gt;".
 * Android'e bağımlılığı yok; birim testleri JVM'de çalışır (app/src/test).
 */
final class FotoBirlestirici {
    /** Gözlükten gelebilecek en büyük fotoğraf. SVGA JPEG ~100 KB; bunun çok üstü bozuk başlıktır. */
    static final int EN_BUYUK = 2 * 1024 * 1024;

    enum Sonuc { TAMAM, EKSIK, BOZUK }

    final int beklenen;
    final long crc;
    private final TreeMap<Integer, byte[]> parcalar = new TreeMap<>();
    private int alinan, tekrar;
    private boolean celiskili;   // aynı sıra no farklı veriyle ikinci kez geldi

    FotoBirlestirici(int beklenen, long crc) { this.beklenen = beklenen; this.crc = crc & 0xFFFFFFFFL; }

    /** "FOTO+ 41234 9a3f00c1" satırını çözer; biçim bozuksa null. "0x" öneki ve büyük harf de kabul edilir. */
    static FotoBirlestirici baslik(String satir) {
        if (satir == null) return null;
        String s = satir.trim();
        if (!s.startsWith("FOTO+")) return null;
        String[] p = s.substring(5).trim().split("\\s+");
        if (p.length < 2) return null;
        try {
            int bayt = Integer.parseInt(p[0]);
            String h = p[1].toLowerCase(Locale.ROOT);
            if (h.startsWith("0x")) h = h.substring(2);
            if (h.isEmpty() || h.length() > 8) return null;
            long c = Long.parseLong(h, 16);
            if (bayt <= 0 || bayt > EN_BUYUK) return null;
            return new FotoBirlestirici(bayt, c);
        } catch (NumberFormatException e) { return null; }
    }

    /** 0005'ten gelen bir bildirim. Aynı sıra no ikinci kez gelirse yok sayılır. false: geçersiz paket. */
    boolean parca(byte[] v) {
        if (v == null || v.length < 2) return false;
        int no = (v[0] & 0xFF) | ((v[1] & 0xFF) << 8);
        if (parcalar.containsKey(no)) {   // aynı veri: zararsız tekrar; farklı veri: fotoğraf bozuk (plan: telefon atar)
            tekrar++;
            if (!java.util.Arrays.equals(parcalar.get(no), java.util.Arrays.copyOfRange(v, 2, v.length))) celiskili = true;
            return true;
        }
        byte[] veri = new byte[v.length - 2];
        System.arraycopy(v, 2, veri, 0, veri.length);
        parcalar.put(no, veri);
        alinan += veri.length;
        return true;
    }

    int alinan() { return alinan; }
    int parcaSayisi() { return parcalar.size(); }
    int tekrarSayisi() { return tekrar; }
    /** Beklenen kadar (ya da fazla) bayt geldi mi? "FOTO." kaybolsa da bitirmek için. */
    boolean dolu() { return alinan >= beklenen; }

    /** Eksik sıra numaraları: aradaki boşluklar, sonda eksik varsa en büyük parça boyuna göre tahmin edilen sondakiler. */
    List<Integer> eksikler() {
        List<Integer> e = new ArrayList<>();
        int enBuyukNo = parcalar.isEmpty() ? -1 : parcalar.lastKey();
        for (int i = 0; i <= enBuyukNo; i++) if (!parcalar.containsKey(i)) e.add(i);
        if (alinan < beklenen) {
            int boy = 0;
            for (byte[] b : parcalar.values()) boy = Math.max(boy, b.length);
            int kalan = beklenen - alinan - e.size() * boy;
            if (boy > 0 && kalan > 0) for (int i = 0, n = (kalan + boy - 1) / boy; i < n; i++) e.add(enBuyukNo + 1 + i);
            else if (boy == 0) e.add(0);
        }
        return e;
    }

    /** FOTO. geldi (ya da beklenen bayt doldu): sonuç. */
    Sonuc bitir() {
        if (celiskili) return Sonuc.BOZUK;
        if (parcalar.isEmpty() || !eksikler().isEmpty()) return alinan > beklenen ? Sonuc.BOZUK : Sonuc.EKSIK;
        if (alinan != beklenen) return Sonuc.BOZUK;
        return crc32(jpeg()) == crc ? Sonuc.TAMAM : Sonuc.BOZUK;
    }

    /** Parçalar sıra numarasına göre art arda. */
    byte[] jpeg() {
        ByteArrayOutputStream o = new ByteArrayOutputStream(Math.max(alinan, 16));
        for (Map.Entry<Integer, byte[]> p : parcalar.entrySet()) o.write(p.getValue(), 0, p.getValue().length);
        return o.toByteArray();
    }

    static long crc32(byte[] b) { CRC32 c = new CRC32(); c.update(b, 0, b.length); return c.getValue(); }

    /** "FOTO! neden" satırından neden; yoksa "bilinmiyor". */
    static String hataNedeni(String satir) {
        String n = satir == null || satir.length() <= 5 ? "" : satir.substring(5).trim();
        return n.isEmpty() ? "bilinmiyor" : n;
    }

    /** FOTO! nedenleri (KAMERA_PLAN.md bölüm 5). Bunlarda yeniden istemek işe yaramaz. */
    static boolean yenidenDenenmez(String neden) {
        return "ABONE".equals(neden) || "PIL".equals(neden) || "ARAMA".equals(neden) || "BOYUT".equals(neden) || "BELLEK".equals(neden);
    }
    /** Kullanıcıya söylenecek cümle. */
    static String hataCumlesi(String neden) {
        switch (neden == null ? "" : neden) {
            case "ABONE": return "Gözlük fotoğrafı gönderemedi çünkü telefon fotoğraf kanalına bağlanamadı. Gözlüğü yeniden bağlamayı dene.";
            case "BOYUT": return "Gözlük bu çözünürlüğü desteklemiyor. Uygulamada kamera çözünürlüğünü değiştir.";
            case "PIL": return "Gözlüğün pili fotoğraf çekmek için fazla düşük. Önce şarj et.";
            case "BELLEK": return "Gözlüğün belleği fotoğraf için yetmedi. Daha düşük çözünürlük seç.";
            case "KAMERA": return "Gözlüğün kamerası açılamadı. Biraz sonra tekrar dene; sürerse gözlüğü kapatıp aç.";
            case "CEKIM": return "Gözlük fotoğrafı çekemedi. Tekrar dene.";
            case "ARAMA": return "Telefon görüşmesi sürerken fotoğraf çekilemiyor. Görüşme bitince tekrar dene.";
            case "ZAMAN": return "Fotoğraf gözlükten zamanında gelmedi. Telefonu gözlüğe yaklaştırıp tekrar dene.";
            default: return "Gözlük fotoğraf çekemedi (" + neden + ").";
        }
    }

    /** Uygulamanın gözlüğe yazacağı istek: VGA varsayılan olduğu için düz "FOTO". */
    static String istek(String cozunurluk) {
        if ("QVGA".equals(cozunurluk) || "SVGA".equals(cozunurluk)) return "FOTO:" + cozunurluk;
        return "FOTO";
    }
}
