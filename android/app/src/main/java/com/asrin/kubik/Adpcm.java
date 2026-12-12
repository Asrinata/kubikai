package com.asrin.kubik;

/**
 * Remi Gözlük ses paketleri: 16 kHz mono IMA-ADPCM. Paket = [sıra][tahmin lo][tahmin hi][indeks][240 bayt = 480 örnek].
 * Her paket kendi başlangıç durumunu taşır, kaybolan paket sesi kaydırmaz. Diğer ucu gozluk/RemiGozluk/RemiGozluk.ino.
 */
final class Adpcm {
    static final int PAKET_ORNEK = 480;
    private static final int[] ADIM = {7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,88,97,107,118,
        130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,
        1878,2066,2272,2499,2749,3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,12635,13899,15289,
        16818,18500,20350,22385,24623,27086,29794,32767};
    private static final int[] INDEKS = {-1,-1,-1,-1,2,4,6,8,-1,-1,-1,-1,2,4,6,8};

    private int tahmin, indeks;

    private static int sinirla(int v, int a, int b) { return v < a ? a : (v > b ? b : v); }

    private int kodla(int ornek) {
        int adim = ADIM[indeks], fark = ornek - tahmin, kod = 0;
        if (fark < 0) { kod = 8; fark = -fark; }
        int degisim = adim >> 3;
        if (fark >= adim) { kod |= 4; fark -= adim; degisim += adim; } adim >>= 1;
        if (fark >= adim) { kod |= 2; fark -= adim; degisim += adim; } adim >>= 1;
        if (fark >= adim) { kod |= 1; degisim += adim; }
        tahmin = sinirla(tahmin + ((kod & 8) != 0 ? -degisim : degisim), -32768, 32767);
        indeks = sinirla(indeks + INDEKS[kod], 0, 88);
        return kod;
    }

    private int coz(int kod) {
        int adim = ADIM[indeks], degisim = adim >> 3;
        if ((kod & 4) != 0) degisim += adim; if ((kod & 2) != 0) degisim += adim >> 1; if ((kod & 1) != 0) degisim += adim >> 2;
        tahmin = sinirla(tahmin + ((kod & 8) != 0 ? -degisim : degisim), -32768, 32767);
        indeks = sinirla(indeks + INDEKS[kod], 0, 88);
        return tahmin;
    }

    /** PCM'i (16 kHz) gözlüğe gidecek paketlere böler. */
    static java.util.List<byte[]> paketle(short[] pcm) {
        java.util.List<byte[]> liste = new java.util.ArrayList<>();
        Adpcm d = new Adpcm(); int sira = 0;
        for (int bas = 0; bas < pcm.length; bas += PAKET_ORNEK) {
            int n = Math.min(PAKET_ORNEK, pcm.length - bas); n -= n & 1;
            if (n <= 0) break;
            byte[] p = new byte[4 + n / 2];
            p[0] = (byte) sira++; p[1] = (byte) d.tahmin; p[2] = (byte) (d.tahmin >> 8); p[3] = (byte) d.indeks;
            for (int i = 0; i < n; i += 2) p[4 + i / 2] = (byte) (d.kodla(pcm[bas + i]) | (d.kodla(pcm[bas + i + 1]) << 4));
            liste.add(p);
        }
        return liste;
    }

    /** Gözlükten gelen bir paketi PCM'e çevirir (başlıktaki durumdan başlar). */
    static short[] coz(byte[] p) {
        if (p == null || p.length < 5) return new short[0];
        Adpcm d = new Adpcm();
        d.tahmin = (short) ((p[1] & 0xFF) | (p[2] << 8)); d.indeks = sinirla(p[3] & 0xFF, 0, 88);
        short[] o = new short[(p.length - 4) * 2];
        for (int i = 4, k = 0; i < p.length; i++) { o[k++] = (short) d.coz(p[i] & 0x0F); o[k++] = (short) d.coz((p[i] >> 4) & 0x0F); }
        return o;
    }

    /** 16 bit mono WAV -> 16 kHz PCM (gerekirse doğrusal yeniden örnekleme). Tanımazsa null. */
    static short[] wavOku(byte[] b) {
        if (b == null || b.length < 44 || b[0] != 'R' || b[1] != 'I' || b[2] != 'F' || b[3] != 'F') return null;
        int oran = 0, kanal = 1, bit = 16, veriBas = -1, veriBoy = 0;
        for (int i = 12; i + 8 <= b.length; ) {
            String ad = new String(b, i, 4, java.nio.charset.StandardCharsets.US_ASCII);
            int boy = (b[i + 4] & 0xFF) | (b[i + 5] & 0xFF) << 8 | (b[i + 6] & 0xFF) << 16 | (b[i + 7] & 0xFF) << 24;
            if ("fmt ".equals(ad)) {
                kanal = (b[i + 10] & 0xFF) | (b[i + 11] & 0xFF) << 8;
                oran = (b[i + 12] & 0xFF) | (b[i + 13] & 0xFF) << 8 | (b[i + 14] & 0xFF) << 16 | (b[i + 15] & 0xFF) << 24;
                bit = (b[i + 22] & 0xFF) | (b[i + 23] & 0xFF) << 8;
            } else if ("data".equals(ad)) { veriBas = i + 8; veriBoy = (boy < 0 || veriBas + boy > b.length) ? b.length - veriBas : boy; break; }
            if (boy < 0) return null;
            i += 8 + boy + (boy & 1);
        }
        if (veriBas < 0 || bit != 16 || oran <= 0 || kanal < 1) return null;
        int n = veriBoy / (2 * kanal);
        short[] mono = new short[n];
        for (int i = 0; i < n; i++) {
            int j = veriBas + i * 2 * kanal;
            mono[i] = (short) ((b[j] & 0xFF) | (b[j + 1] << 8));
        }
        return yenidenOrnekle(mono, oran, 16000);
    }

    static short[] yenidenOrnekle(short[] x, int kaynak, int hedef) {
        if (kaynak == hedef || x.length == 0) return x;
        int n = (int) ((long) x.length * hedef / kaynak);
        short[] y = new short[n];
        double oran = (double) kaynak / hedef;
        for (int i = 0; i < n; i++) {
            double t = i * oran; int a = (int) t; double f = t - a;
            int b2 = Math.min(a + 1, x.length - 1);
            y[i] = (short) Math.round(x[a] * (1 - f) + x[b2] * f);
        }
        return y;
    }

    /** 16 kHz PCM -> WAV (sunucudaki konuşma tanıma için). */
    static byte[] wavYaz(short[] pcm) {
        java.nio.ByteBuffer b = java.nio.ByteBuffer.allocate(44 + pcm.length * 2).order(java.nio.ByteOrder.LITTLE_ENDIAN);
        b.put("RIFF".getBytes()).putInt(36 + pcm.length * 2).put("WAVE".getBytes()).put("fmt ".getBytes()).putInt(16)
         .putShort((short) 1).putShort((short) 1).putInt(16000).putInt(32000).putShort((short) 2).putShort((short) 16)
         .put("data".getBytes()).putInt(pcm.length * 2);
        for (short s : pcm) b.putShort(s);
        return b.array();
    }
}
