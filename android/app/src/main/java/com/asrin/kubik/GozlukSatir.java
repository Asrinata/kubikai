package com.asrin.kubik;

/**
 * Yeni kartın (ESP32-PICO, müzik + arama) eklediği KONTROL satırlarını çözer. Android'e bağımlı değil (birim testli).
 * Ayrıntı: gozluk/KAMERA_PLAN.md bölüm 5 "Yeni kartla eklenenler", gozluk/RemiGozlukCam/README.md "BLE'ye eklenenler".
 * Eski gözlük bu satırları hiç göndermez; tanınmayan satır null döner ve eski akış değişmez.
 */
final class GozlukSatir {
    private GozlukSatir() { }

    /** Kulaklık eşleşmesi için gözlüğün görünür kaldığı süre (firmware ESLESME_MS). */
    static final long ESLESME_MS = 120_000;

    /** "KAYDIR:ILERI|90" → {+1, 90}; "KAYDIR:GERI|70" → {-1, 70}. Ses gözlükte zaten değişti, telefon SES: yazmaz. */
    static int[] kaydir(String s) {
        if (s == null || !s.startsWith("KAYDIR:")) return null;
        String[] p = s.substring(7).split("\\|", -1);
        if (p.length != 2) return null;
        int yon = "ILERI".equals(p[0]) ? 1 : "GERI".equals(p[0]) ? -1 : 0;
        if (yon == 0) return null;
        try { int ses = Integer.parseInt(p[1].trim()); return ses < 0 || ses > 100 ? null : new int[]{yon, ses}; }
        catch (NumberFormatException e) { return null; }
    }

    /** "TAKILI:1" → TRUE, "TAKILI:0" → FALSE, diğerleri null. */
    static Boolean takili(String s) {
        if ("TAKILI:1".equals(s)) return Boolean.TRUE;
        if ("TAKILI:0".equals(s)) return Boolean.FALSE;
        return null;
    }

    /** "KAYIT:BITTI|neden" → neden ("" yoksa). */
    static String kayitNedeni(String s) {
        if (s == null || !s.startsWith("KAYIT:BITTI")) return null;
        int i = s.indexOf('|');
        return i < 0 ? "" : s.substring(i + 1).trim();
    }

    /** Kaydın yazıya çevrilmeyeceği nedenler için söylenecek cümle; "" sessizce bırak; null normal akış. */
    static String kayitCumlesi(String neden) {
        if (neden == null) return null;
        switch (neden) {
            case "ARAMA": return "Telefon görüşmesi sürerken Remi dinleyemiyor. Görüşme bitince tekrar sor.";
            case "HATA": return "Gözlüğün mikrofonu açılamadı. Bir daha dene; sürerse gözlüğü kapatıp aç.";
            case "FOTO": return "";               // fotoğraf için kesildi
            default: return null;
        }
    }

    /** "KAPANIYOR:PIL" → "PIL": gözlük ~0,3 sn sonra uyur, bağlantı kopar. Başka satır null. */
    static String kapaniyor(String s) {
        if (s == null || !s.startsWith("KAPANIYOR:")) return null;
        String n = s.substring(10).trim();
        return n.isEmpty() ? null : n;
    }
    static final String PIL_BITTI = "Gözlüğün pili bitti, kapandı. Şarj edip dokununca açılır.";
}
