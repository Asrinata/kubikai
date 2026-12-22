package com.asrin.kubik;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

/** Yeni kartın KONTROL satırları (KAMERA_PLAN.md bölüm 5 "Yeni kartla eklenenler"). */
public class GozlukSatirTest {
    @Test public void kaydir() {
        assertArrayEquals(new int[]{1, 90}, GozlukSatir.kaydir("KAYDIR:ILERI|90"));
        assertArrayEquals(new int[]{-1, 0}, GozlukSatir.kaydir("KAYDIR:GERI|0"));
        assertArrayEquals(new int[]{1, 100}, GozlukSatir.kaydir("KAYDIR:ILERI|100"));
        assertNull(GozlukSatir.kaydir("KAYDIR:YUKARI|50"));
        assertNull(GozlukSatir.kaydir("KAYDIR:ILERI"));
        assertNull(GozlukSatir.kaydir("KAYDIR:ILERI|"));
        assertNull(GozlukSatir.kaydir("KAYDIR:ILERI|abc"));
        assertNull(GozlukSatir.kaydir("KAYDIR:ILERI|101"));
        assertNull(GozlukSatir.kaydir("KAYDIR:GERI|-5"));
        assertNull(GozlukSatir.kaydir("KAYDIR:ILERI|5|7"));
        assertNull(GozlukSatir.kaydir("DOKUN:2"));
        assertNull(GozlukSatir.kaydir(null));
    }
    @Test public void takili() {
        assertEquals(Boolean.TRUE, GozlukSatir.takili("TAKILI:1"));
        assertEquals(Boolean.FALSE, GozlukSatir.takili("TAKILI:0"));
        assertNull(GozlukSatir.takili("TAKILI:2"));
        assertNull(GozlukSatir.takili("TAKILI:"));
        assertNull(GozlukSatir.takili(null));
    }
    @Test public void kayit_nedenleri() {
        assertEquals("ARAMA", GozlukSatir.kayitNedeni("KAYIT:BITTI|ARAMA"));
        assertEquals("HATA", GozlukSatir.kayitNedeni("KAYIT:BITTI|HATA"));
        assertEquals("birak", GozlukSatir.kayitNedeni("KAYIT:BITTI|birak"));
        assertEquals("", GozlukSatir.kayitNedeni("KAYIT:BITTI"));
        assertNull(GozlukSatir.kayitNedeni("KAYIT:BASLA"));
        assertTrue(GozlukSatir.kayitCumlesi("ARAMA").contains("görüşme"));
        assertTrue(GozlukSatir.kayitCumlesi("HATA").contains("mikrofon"));
        assertEquals("", GozlukSatir.kayitCumlesi("FOTO"));
        // eski gözlüğün nedenleri ve nedensiz bitiş: normal akış (yazıya çevir)
        assertNull(GozlukSatir.kayitCumlesi("birak"));
        assertNull(GozlukSatir.kayitCumlesi("sure"));
        assertNull(GozlukSatir.kayitCumlesi(""));
        assertNull(GozlukSatir.kayitCumlesi(null));
    }
    @Test public void foto_arama_yeniden_denenmez() {
        assertTrue(FotoBirlestirici.yenidenDenenmez("ARAMA"));
        assertTrue(FotoBirlestirici.hataCumlesi("ARAMA").contains("görüşme"));
        assertFalse(FotoBirlestirici.hataCumlesi("ARAMA").contains("(ARAMA)"));
    }
    @Test public void kapaniyor_pil() {
        assertEquals("PIL", GozlukSatir.kapaniyor("KAPANIYOR:PIL"));
        assertEquals("UYKU", GozlukSatir.kapaniyor("KAPANIYOR:UYKU"));
        assertNull(GozlukSatir.kapaniyor("KAPANIYOR:"));
        assertNull(GozlukSatir.kapaniyor("KAPAN"));
        assertNull(GozlukSatir.kapaniyor("PIL:3400|5|k1"));
        assertNull(GozlukSatir.kapaniyor(null));
        assertTrue(GozlukSatir.PIL_BITTI.contains("pili bitti"));
    }
}
