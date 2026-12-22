package com.asrin.kubik;

import static org.junit.Assert.assertArrayEquals;
import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import org.junit.Test;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.Random;

/** Gözlük fotoğraf protokolü (KAMERA_PLAN.md bölüm 5) birleştirme testleri. */
public class FotoBirlestiriciTest {
    /** MTU 247 → parça verisi en fazla 242 bayt. */
    private static final int VERI = 242;

    private static byte[] ornek(int n, long tohum) { byte[] b = new byte[n]; new Random(tohum).nextBytes(b); if (n >= 2) { b[0] = (byte) 0xFF; b[1] = (byte) 0xD8; } return b; }

    /** Gözlüğün yapacağı gibi: 2 bayt sıra no (LE) + veri. */
    private static List<byte[]> parcala(byte[] foto, int boy) {
        List<byte[]> l = new ArrayList<>();
        for (int i = 0, no = 0; i < foto.length; i += boy, no++) {
            int n = Math.min(boy, foto.length - i);
            byte[] p = new byte[n + 2];
            p[0] = (byte) (no & 0xFF); p[1] = (byte) ((no >> 8) & 0xFF);
            System.arraycopy(foto, i, p, 2, n);
            l.add(p);
        }
        return l;
    }
    private static String baslikSatiri(byte[] foto) { return "FOTO+ " + foto.length + " " + Long.toHexString(FotoBirlestirici.crc32(foto)); }

    @Test public void sirayla_gelen_fotograf_tamam() {
        byte[] foto = ornek(41_234, 1);
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        assertNotNull(f);
        assertEquals(41_234, f.beklenen);
        for (byte[] p : parcala(foto, VERI)) assertTrue(f.parca(p));
        assertTrue(f.dolu());
        assertEquals(FotoBirlestirici.Sonuc.TAMAM, f.bitir());
        assertArrayEquals(foto, f.jpeg());
        assertTrue(f.eksikler().isEmpty());
    }

    @Test public void karisik_sira_ve_tekrar_eden_parca() {
        byte[] foto = ornek(10_000, 2);
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        List<byte[]> l = parcala(foto, VERI);
        Collections.shuffle(l, new Random(7));
        for (byte[] p : l) f.parca(p);
        f.parca(l.get(3));                     // aynı parça ikinci kez
        assertEquals(1, f.tekrarSayisi());
        assertEquals(10_000, f.alinan());
        assertEquals(FotoBirlestirici.Sonuc.TAMAM, f.bitir());
        assertArrayEquals(foto, f.jpeg());
    }

    @Test public void aradaki_eksik_parca_bulunur() {
        byte[] foto = ornek(5_000, 3);
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        List<byte[]> l = parcala(foto, VERI);
        for (int i = 0; i < l.size(); i++) if (i != 4 && i != 9) f.parca(l.get(i));
        assertFalse(f.dolu());
        assertEquals(FotoBirlestirici.Sonuc.EKSIK, f.bitir());
        assertEquals(Arrays.asList(4, 9), f.eksikler());
    }

    @Test public void sondaki_eksik_parcalar_tahmin_edilir() {
        byte[] foto = ornek(2_000, 4);         // 242'lik 8 parça + 64 baytlık son parça = 9 parça
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        List<byte[]> l = parcala(foto, VERI);
        assertEquals(9, l.size());
        for (int i = 0; i < 7; i++) f.parca(l.get(i));
        assertEquals(FotoBirlestirici.Sonuc.EKSIK, f.bitir());
        assertEquals(Arrays.asList(7, 8), f.eksikler());
    }

    @Test public void hic_parca_gelmezse_eksik() {
        FotoBirlestirici f = FotoBirlestirici.baslik("FOTO+ 1000 deadbeef");
        assertEquals(FotoBirlestirici.Sonuc.EKSIK, f.bitir());
        assertFalse(f.eksikler().isEmpty());
    }

    @Test public void crc_tutmazsa_bozuk() {
        byte[] foto = ornek(3_000, 5);
        FotoBirlestirici f = FotoBirlestirici.baslik("FOTO+ " + foto.length + " " + Long.toHexString(FotoBirlestirici.crc32(foto) ^ 1));
        for (byte[] p : parcala(foto, VERI)) f.parca(p);
        assertEquals(FotoBirlestirici.Sonuc.BOZUK, f.bitir());
    }

    @Test public void beklenenden_fazla_veri_bozuk() {
        byte[] foto = ornek(1_000, 6);
        FotoBirlestirici f = FotoBirlestirici.baslik("FOTO+ 900 " + Long.toHexString(FotoBirlestirici.crc32(foto)));
        for (byte[] p : parcala(foto, VERI)) f.parca(p);
        assertEquals(FotoBirlestirici.Sonuc.BOZUK, f.bitir());
    }

    @Test public void degisken_parca_boyu_ve_256_ustu_sira_no() {
        byte[] foto = ornek(300 * 20 + 7, 8);  // küçük MTU: 20 baytlık parçalar, sıra no 255'i geçer (üst bayt kullanılır)
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        List<byte[]> l = parcala(foto, 20);
        assertTrue(l.size() > 256);
        for (byte[] p : l) f.parca(p);
        assertEquals(FotoBirlestirici.Sonuc.TAMAM, f.bitir());
        assertArrayEquals(foto, f.jpeg());
    }

    @Test public void baslik_bicimleri() {
        assertNotNull(FotoBirlestirici.baslik("FOTO+ 100 0xDEADBEEF"));
        assertEquals(0xDEADBEEFL, FotoBirlestirici.baslik("FOTO+  100   DEADBEEF ").crc);
        assertNotNull(FotoBirlestirici.baslik("FOTO+ 100 0"));
        assertNull(FotoBirlestirici.baslik("FOTO+"));
        assertNull(FotoBirlestirici.baslik("FOTO+ 100"));
        assertNull(FotoBirlestirici.baslik("FOTO+ yuz deadbeef"));
        assertNull(FotoBirlestirici.baslik("FOTO+ 0 deadbeef"));
        assertNull(FotoBirlestirici.baslik("FOTO+ -5 deadbeef"));
        assertNull(FotoBirlestirici.baslik("FOTO+ 100 123456789"));         // 9 hane: 32 biti aşar
        assertNull(FotoBirlestirici.baslik("FOTO+ 99999999 deadbeef"));     // sınırdan büyük
        assertNull(FotoBirlestirici.baslik("FOTO. 100 deadbeef"));
        assertNull(FotoBirlestirici.baslik(null));
    }

    @Test public void gecersiz_paket_reddedilir() {
        FotoBirlestirici f = FotoBirlestirici.baslik("FOTO+ 10 0");
        assertFalse(f.parca(null));
        assertFalse(f.parca(new byte[]{1}));
        assertTrue(f.parca(new byte[]{0, 0}));  // boş veri: geçerli ama bayt eklemez
        assertEquals(0, f.alinan());
    }

    @Test public void hata_nedeni_ve_istek() {
        assertEquals("kamera", FotoBirlestirici.hataNedeni("FOTO! kamera"));
        assertEquals("bilinmiyor", FotoBirlestirici.hataNedeni("FOTO!"));
        assertEquals("FOTO", FotoBirlestirici.istek("VGA"));
        assertEquals("FOTO", FotoBirlestirici.istek(null));
        assertEquals("FOTO:QVGA", FotoBirlestirici.istek("QVGA"));
        assertEquals("FOTO:SVGA", FotoBirlestirici.istek("SVGA"));
    }

    @Test public void crc_zlib_ile_ayni_ve_8_haneli_kucuk_hex() {
        // IEEE 802.3 / zlib CRC-32 bilinen değeri: crc32("123456789") = cbf43926 (python: zlib.crc32(b"123456789"))
        assertEquals(0xcbf43926L, FotoBirlestirici.crc32("123456789".getBytes(java.nio.charset.StandardCharsets.US_ASCII)));
        // gözlüğün yazdığı biçim: 8 hane, küçük harf, baştaki sıfırlar korunur
        byte[] foto = ornek(777, 11);
        String hex = String.format("%08x", FotoBirlestirici.crc32(foto));
        FotoBirlestirici f = FotoBirlestirici.baslik("FOTO+ 777 " + hex);
        for (byte[] p : parcala(foto, VERI)) f.parca(p);
        assertEquals(FotoBirlestirici.Sonuc.TAMAM, f.bitir());
        assertEquals(0x0000abcdL, FotoBirlestirici.baslik("FOTO+ 10 0000abcd").crc);
    }

    @Test public void her_mtu_icin_parca_boyu_sabit_varsayilmaz() {
        // MTU 23 → 18, 185 → 180, 247 → 242, 517 → 512 bayt veri
        for (int boy : new int[]{18, 180, 242, 512}) for (int n : new int[]{1, boy - 1, boy, boy + 1, 48_313}) {
            byte[] foto = ornek(n, boy * 31L + n);
            FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
            for (byte[] p : parcala(foto, boy)) f.parca(p);
            assertEquals("boy " + boy + " n " + n, FotoBirlestirici.Sonuc.TAMAM, f.bitir());
            assertArrayEquals(foto, f.jpeg());
        }
    }

    @Test public void tek_fotografta_karisik_parca_boylari() {
        byte[] foto = ornek(5_000, 12);
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        int i = 0, no = 0; int[] boylar = {242, 100, 18, 242, 7};
        while (i < foto.length) {
            int n = Math.min(boylar[no % boylar.length], foto.length - i);
            byte[] p = new byte[n + 2]; p[0] = (byte) no; p[1] = (byte) (no >> 8);
            System.arraycopy(foto, i, p, 2, n); f.parca(p); i += n; no++;
        }
        assertEquals(FotoBirlestirici.Sonuc.TAMAM, f.bitir());
        assertArrayEquals(foto, f.jpeg());
    }

    @Test public void ayni_sira_no_farkli_veriyle_gelirse_bozuk() {
        byte[] foto = ornek(1_000, 13);
        FotoBirlestirici f = FotoBirlestirici.baslik(baslikSatiri(foto));
        List<byte[]> l = parcala(foto, VERI);
        for (byte[] p : l) f.parca(p);
        byte[] sahte = l.get(1).clone(); sahte[5] ^= 0x55;
        f.parca(sahte);
        assertEquals(FotoBirlestirici.Sonuc.BOZUK, f.bitir());
    }

    @Test public void foto_hata_nedenleri() {
        for (String n : new String[]{"ABONE", "BOYUT", "PIL", "BELLEK", "KAMERA", "CEKIM", "ZAMAN", "ARAMA"}) {
            String c = FotoBirlestirici.hataCumlesi(n);
            assertTrue(n, c.endsWith(".") && !c.contains("(" + n + ")"));
        }
        assertTrue(FotoBirlestirici.hataCumlesi("YENI").contains("YENI"));
        assertTrue(FotoBirlestirici.yenidenDenenmez("PIL"));
        assertTrue(FotoBirlestirici.yenidenDenenmez("ABONE"));
        assertFalse(FotoBirlestirici.yenidenDenenmez("ZAMAN"));
        assertFalse(FotoBirlestirici.yenidenDenenmez("CEKIM"));
        assertFalse(FotoBirlestirici.yenidenDenenmez("KAMERA"));
    }
}
