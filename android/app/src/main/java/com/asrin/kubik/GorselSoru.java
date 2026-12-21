package com.asrin.kubik;

/**
 * Kameralı gözlüğün sesli komutları ve Remi'ye fotoğrafla birlikte giden istem. Android'e bağımlı değil (birim testli).
 * Türler: "gor" (ne görüyorsun), "oku" (yazıyı oku), "bune" (bu ne), "cek" (fotoğraf çek).
 */
final class GorselSoru {
    private GorselSoru() { }

    /** Küçük harfe çevrilmiş, noktalaması atılmış cümle → tür; kamera komutu değilse null. */
    static String tur(String s) {
        if (s == null) return null;
        s = s.trim();
        if (s.matches("(?U).*\\b(fotoğraf|foto|resim|fotoğrafını|resmini)\\s+(çek|çeker misin|al)\\b.*") || s.matches("^(fotoğraf|foto|resim)$")) return "cek";
        if (s.matches("^((bunu|şunu|onu|yazıyı|bu yazıyı|şu yazıyı|tabelayı|menüyü|etiketi|bu tabelayı|bu menüyü|bu etiketi|bu sayfayı)\\s+)(bana\\s+)?(oku|okur musun|okusana|okuyabilir misin)(\\s+bakalım)?$")
                || s.matches("(?U).*\\b(ne yazıyor|neler yazıyor|ne yazıyo)\\b.*")) return "oku";
        if (s.matches("^(bu|şu|bunun|şunun)\\s+(ne|nedir|ne acaba|ne ki|neymiş|ne işe yarar)$")) return "bune";
        if (s.matches("(?U).*\\b(ne görüyorsun|neler görüyorsun|ne görüyon|neye bakıyorum|önümde ne var|etrafımda ne var|karşımda ne var|bak bakalım|bakar mısın|etrafı anlat|gördüğünü anlat)\\b.*")) return "gor";
        return null;
    }

    /** Türün karşılık geldiği "Neler yapabilir" özelliği (ozellikler.js sırası): 89 fotoğraf, 91 ne görüyorsun, 92 okuma. */
    static int ozellik(String tur) { return "cek".equals(tur) ? 89 : "oku".equals(tur) ? 92 : 91; }

    /** Uygulamadaki listede görünen kısa soru. */
    static String baslik(String tur) {
        switch (tur == null ? "" : tur) {
            case "oku": return "Bunu oku";
            case "bune": return "Bu ne?";
            case "cek": return "Fotoğraf çek";
            default: return "Ne görüyorsun?";
        }
    }

    /** Remi'ye fotoğrafla birlikte gidecek mesaj. */
    static String istem(String tur, String soru) {
        String gorev;
        switch (tur == null ? "" : tur) {
            case "oku": gorev = "Fotoğraftaki yazıyı oku. Kısaysa olduğu gibi oku. Uzunsa (menü, belge, ilan) önce ne olduğunu söyle, sonra en önemli kısmını oku. "
                    + "Yazı okunmuyorsa bunu söyle ve biraz daha yakından çekmesini öner."; break;
            case "bune": gorev = "Fotoğrafın ortasındaki nesne ya da şey ne? Bir iki cümleyle söyle; işe yarar bir bilgi varsa ekle."; break;
            case "cek": gorev = "Fotoğrafta ne olduğunu tek cümleyle söyle."; break;
            default: gorev = "Ne gördüğünü en fazla üç cümleyle anlat; en önemli olanı önce söyle.";
        }
        return "Bu fotoğraf kullanıcının akıllı gözlüğündeki kameradan, tam baktığı yönden az önce çekildi. "
                + "Cevabın sesli okunacak: kısa ve doğal Türkçe; liste, tablo, emoji, bağlantı kullanma. "
                + "Fotoğrafta olmayan bir şeyi uydurma, emin değilsen söyle. Fotoğraftaki kişilerin kim olduğunu tahmin etme.\n"
                + gorev + (soru == null || soru.trim().isEmpty() ? "" : "\nKullanıcının sözü: " + soru.trim());
    }
}
