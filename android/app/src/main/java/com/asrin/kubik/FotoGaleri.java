package com.asrin.kubik;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.util.Base64;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;

/**
 * Gözlükle çekilen fotoğraflar: yalnız "Fotoğrafları telefonda sakla" açıksa, uygulamanın kendi klasöründe
 * (başka uygulamalar ve galeri görmez). Liste "fotolar" ayarında: [{ad, t, tur, soru, cevap}], en yeni sonda.
 */
final class FotoGaleri {
    static final int EN_FAZLA = 60;
    private FotoGaleri() { }

    static File klasor(Context c) { File f = new File(c.getFilesDir(), "gozluk_foto"); if (!f.isDirectory()) f.mkdirs(); return f; }
    private static SharedPreferences ayar(Context c) { return c.getSharedPreferences(GozlukServis.AYARLAR, Context.MODE_PRIVATE); }
    private static boolean gecerliAd(String ad) { return ad != null && ad.matches("^g\\d+\\.jpg$"); }

    /** Kaydeder, adını döner; yazamazsa null. En eskiler EN_FAZLA'yı aşınca silinir. */
    static synchronized String kaydet(Context c, byte[] jpeg, String tur, String soru) {
        long t = System.currentTimeMillis();
        String ad = "g" + t + ".jpg";
        try (FileOutputStream o = new FileOutputStream(new File(klasor(c), ad))) { o.write(jpeg); }
        catch (Exception e) { return null; }
        try {
            JSONArray l = new JSONArray(ayar(c).getString("fotolar", "[]"));
            l.put(new JSONObject().put("ad", ad).put("t", t).put("tur", tur).put("soru", soru).put("cevap", ""));
            JSONArray kes = new JSONArray();
            for (int i = 0; i < l.length(); i++) {
                if (i < l.length() - EN_FAZLA) new File(klasor(c), l.getJSONObject(i).optString("ad", "x")).delete();
                else kes.put(l.get(i));
            }
            ayar(c).edit().putString("fotolar", kes.toString()).apply();
        } catch (Exception ignored) { }
        return ad;
    }
    static synchronized void cevapYaz(Context c, String ad, String cevap) {
        if (ad == null) return;
        try {
            JSONArray l = new JSONArray(ayar(c).getString("fotolar", "[]"));
            for (int i = 0; i < l.length(); i++) if (ad.equals(l.getJSONObject(i).optString("ad"))) l.getJSONObject(i).put("cevap", cevap);
            ayar(c).edit().putString("fotolar", l.toString()).apply();
        } catch (Exception ignored) { }
    }
    static String liste(Context c) { return ayar(c).getString("fotolar", "[]"); }
    static synchronized void sil(Context c, String ad) {
        if (!gecerliAd(ad)) return;
        new File(klasor(c), ad).delete();
        try {
            JSONArray l = new JSONArray(ayar(c).getString("fotolar", "[]")), yeni = new JSONArray();
            for (int i = 0; i < l.length(); i++) if (!ad.equals(l.getJSONObject(i).optString("ad"))) yeni.put(l.get(i));
            ayar(c).edit().putString("fotolar", yeni.toString()).apply();
        } catch (Exception ignored) { }
    }
    static synchronized void hepsiniSil(Context c) {
        File[] l = klasor(c).listFiles();
        if (l != null) for (File f : l) f.delete();
        ayar(c).edit().putString("fotolar", "[]").apply();
    }
    /** Sayfada göstermek için data: adresi; kucuk ise ~320 px'e küçültülmüş. */
    static String veri(Context c, String ad, boolean kucuk) {
        if (!gecerliAd(ad)) return "";
        File f = new File(klasor(c), ad);
        if (!f.isFile()) return "";
        try {
            byte[] b;
            if (kucuk) {
                BitmapFactory.Options o = new BitmapFactory.Options(); o.inJustDecodeBounds = true;
                BitmapFactory.decodeFile(f.getPath(), o);
                o.inJustDecodeBounds = false; o.inSampleSize = 1;
                while (o.outWidth / (o.inSampleSize * 2) >= 320) o.inSampleSize *= 2;
                Bitmap bm = BitmapFactory.decodeFile(f.getPath(), o);
                if (bm == null) return "";
                ByteArrayOutputStream t = new ByteArrayOutputStream(); bm.compress(Bitmap.CompressFormat.JPEG, 75, t); bm.recycle();
                b = t.toByteArray();
            } else b = java.nio.file.Files.readAllBytes(f.toPath());
            return "data:image/jpeg;base64," + Base64.encodeToString(b, Base64.NO_WRAP);
        } catch (Exception e) { return ""; }
    }
}
