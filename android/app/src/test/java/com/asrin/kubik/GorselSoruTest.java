package com.asrin.kubik;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** Kamera sesli komutları (GozlukServis.komut'tan sonra: küçük harf, noktalama atılmış). */
public class GorselSoruTest {
    @Test public void ne_goruyorsun() {
        assertEquals("gor", GorselSoru.tur("ne görüyorsun"));
        assertEquals("gor", GorselSoru.tur("remi ne görüyorsun"));
        assertEquals("gor", GorselSoru.tur("önümde ne var"));
    }
    @Test public void fotograf_cek() {
        assertEquals("cek", GorselSoru.tur("fotoğraf çek"));
        assertEquals("cek", GorselSoru.tur("bir fotoğraf çeker misin"));
        assertEquals("cek", GorselSoru.tur("bunun fotoğrafını çek"));
        assertEquals("cek", GorselSoru.tur("resim çek"));
    }
    @Test public void bunu_oku() {
        assertEquals("oku", GorselSoru.tur("bunu oku"));
        assertEquals("oku", GorselSoru.tur("bunu bana okur musun"));
        assertEquals("oku", GorselSoru.tur("tabelayı oku"));
        assertEquals("oku", GorselSoru.tur("burada ne yazıyor"));
    }
    @Test public void bu_ne() {
        assertEquals("bune", GorselSoru.tur("bu ne"));
        assertEquals("bune", GorselSoru.tur("şu nedir"));
    }
    @Test public void kamera_disi_sozler_dokunulmaz() {
        assertNull(GorselSoru.tur("bildirimleri oku"));
        assertNull(GorselSoru.tur("notlarımı oku"));
        assertNull(GorselSoru.tur("hatırlatıcılarımı oku"));
        assertNull(GorselSoru.tur("bu ne demek"));
        assertNull(GorselSoru.tur("bugün ne var"));
        assertNull(GorselSoru.tur("saat kaç"));
        assertNull(GorselSoru.tur("müziği aç"));
        assertNull(GorselSoru.tur(null));
    }
    @Test public void istem_ve_ozellik() {
        assertEquals(92, GorselSoru.ozellik("oku"));
        assertEquals(89, GorselSoru.ozellik("cek"));
        assertEquals(91, GorselSoru.ozellik("gor"));
        assertEquals(91, GorselSoru.ozellik("bune"));
        assertTrue(GorselSoru.istem("oku", "bunu oku").contains("yazıyı oku"));
        assertTrue(GorselSoru.istem("gor", "ne görüyorsun").endsWith("Kullanıcının sözü: ne görüyorsun"));
    }
}
