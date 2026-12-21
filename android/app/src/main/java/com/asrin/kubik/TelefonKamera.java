package com.asrin.kubik;

import android.content.Context;
import android.content.pm.PackageManager;
import android.graphics.ImageFormat;
import android.hardware.camera2.CameraCaptureSession;
import android.hardware.camera2.CameraCharacteristics;
import android.hardware.camera2.CameraDevice;
import android.hardware.camera2.CameraManager;
import android.hardware.camera2.CaptureRequest;
import android.hardware.camera2.params.StreamConfigurationMap;
import android.media.Image;
import android.media.ImageReader;
import android.os.Handler;
import android.os.HandlerThread;
import android.util.Size;

import java.nio.ByteBuffer;
import java.util.Arrays;

/**
 * Deneme gözlüğünün kamerası: telefonun arka kamerasıyla ekransız tek fotoğraf (gözlük kamerası yerine).
 * Önizleme ekrana değil küçük bir YUV okuyucuya akar; pozlama oturunca (~0.8 sn) JPEG çekilir.
 * Uygulama ön plandayken çalışır (deneme gözlüğü zaten uygulama açıkken kullanılır).
 */
final class TelefonKamera {
    interface Sonuc { void bitti(byte[] jpeg, String hata); }

    /** QVGA/VGA/SVGA → gözlükle aynı boyuta en yakın JPEG boyutu. */
    static void cek(Context c, String cozunurluk, Sonuc sonuc) {
        Handler ana = new Handler(c.getMainLooper());
        if (c.checkSelfPermission(android.Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) { sonuc.bitti(null, "izin"); return; }
        int hedefG = "QVGA".equals(cozunurluk) ? 320 : "SVGA".equals(cozunurluk) ? 800 : 640;
        HandlerThread is = new HandlerThread("telefon-kamera"); is.start();
        Handler arka = new Handler(is.getLooper());
        CameraManager cm = c.getSystemService(CameraManager.class);
        final boolean[] bitti = {false};
        final Object[] kaynak = new Object[3];   // kamera, jpeg okuyucu, önizleme okuyucu
        Runnable kapat = () -> {
            try { if (kaynak[0] != null) ((CameraDevice) kaynak[0]).close(); } catch (Exception ignored) { }
            try { if (kaynak[1] != null) ((ImageReader) kaynak[1]).close(); } catch (Exception ignored) { }
            try { if (kaynak[2] != null) ((ImageReader) kaynak[2]).close(); } catch (Exception ignored) { }
            is.quitSafely();
        };
        java.util.function.BiConsumer<byte[], String> bitir = (j, h) -> {
            synchronized (bitti) { if (bitti[0]) return; bitti[0] = true; }
            arka.post(kapat);
            ana.post(() -> sonuc.bitti(j, h));
        };
        arka.postDelayed(() -> bitir.accept(null, "zaman"), 8000);
        try {
            String secili = null; int yon = 90;
            for (String id : cm.getCameraIdList()) {
                CameraCharacteristics k = cm.getCameraCharacteristics(id);
                Integer y = k.get(CameraCharacteristics.LENS_FACING);
                if (y != null && y == CameraCharacteristics.LENS_FACING_BACK) { secili = id; Integer o = k.get(CameraCharacteristics.SENSOR_ORIENTATION); yon = o == null ? 90 : o; break; }
            }
            if (secili == null && cm.getCameraIdList().length > 0) secili = cm.getCameraIdList()[0];
            if (secili == null) { bitir.accept(null, "yok"); return; }
            StreamConfigurationMap h = cm.getCameraCharacteristics(secili).get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP);
            Size jb = enYakin(h == null ? null : h.getOutputSizes(ImageFormat.JPEG), hedefG);
            Size ob = enYakin(h == null ? null : h.getOutputSizes(ImageFormat.YUV_420_888), 320);
            ImageReader jpeg = ImageReader.newInstance(jb.getWidth(), jb.getHeight(), ImageFormat.JPEG, 1);
            ImageReader onizleme = ImageReader.newInstance(ob.getWidth(), ob.getHeight(), ImageFormat.YUV_420_888, 2);
            kaynak[1] = jpeg; kaynak[2] = onizleme;
            onizleme.setOnImageAvailableListener(r -> { Image i = r.acquireLatestImage(); if (i != null) i.close(); }, arka);
            jpeg.setOnImageAvailableListener(r -> {
                Image i = r.acquireLatestImage();
                if (i == null) return;
                ByteBuffer b = i.getPlanes()[0].getBuffer(); byte[] veri = new byte[b.remaining()]; b.get(veri); i.close();
                bitir.accept(veri, null);
            }, arka);
            int jpegYonu = yon;
            cm.openCamera(secili, new CameraDevice.StateCallback() {
                @Override public void onOpened(CameraDevice d) {
                    kaynak[0] = d;
                    try {
                        d.createCaptureSession(Arrays.asList(onizleme.getSurface(), jpeg.getSurface()), new CameraCaptureSession.StateCallback() {
                            @Override public void onConfigured(CameraCaptureSession s) {
                                try {
                                    CaptureRequest.Builder o = d.createCaptureRequest(CameraDevice.TEMPLATE_PREVIEW);
                                    o.addTarget(onizleme.getSurface());
                                    o.set(CaptureRequest.CONTROL_MODE, CaptureRequest.CONTROL_MODE_AUTO);
                                    s.setRepeatingRequest(o.build(), null, arka);
                                    arka.postDelayed(() -> {
                                        try {
                                            CaptureRequest.Builder f = d.createCaptureRequest(CameraDevice.TEMPLATE_STILL_CAPTURE);
                                            f.addTarget(jpeg.getSurface());
                                            f.set(CaptureRequest.CONTROL_MODE, CaptureRequest.CONTROL_MODE_AUTO);
                                            f.set(CaptureRequest.JPEG_ORIENTATION, jpegYonu);
                                            f.set(CaptureRequest.JPEG_QUALITY, (byte) 85);
                                            s.capture(f.build(), null, arka);
                                        } catch (Exception e) { bitir.accept(null, "cekim"); }
                                    }, 800);
                                } catch (Exception e) { bitir.accept(null, "cekim"); }
                            }
                            @Override public void onConfigureFailed(CameraCaptureSession s) { bitir.accept(null, "oturum"); }
                        }, arka);
                    } catch (Exception e) { bitir.accept(null, "oturum"); }
                }
                @Override public void onDisconnected(CameraDevice d) { kaynak[0] = d; bitir.accept(null, "kesildi"); }
                @Override public void onError(CameraDevice d, int hata) { kaynak[0] = d; bitir.accept(null, "acilamadi"); }
            }, arka);
        } catch (SecurityException e) { bitir.accept(null, "izin"); }
        catch (Exception e) { bitir.accept(null, "acilamadi"); }
    }

    /** Genişliği hedefe en yakın 4:3'e yakın boyut (yoksa en yakın genişlik). */
    private static Size enYakin(Size[] l, int hedefG) {
        if (l == null || l.length == 0) return new Size(hedefG, hedefG * 3 / 4);
        Size en = l[0]; long enFark = Long.MAX_VALUE;
        for (Size s : l) {
            long fark = Math.abs(s.getWidth() - hedefG) * 4L + (Math.abs(s.getWidth() * 3 - s.getHeight() * 4) > s.getWidth() / 10 ? 2000 : 0);
            if (fark < enFark) { enFark = fark; en = s; }
        }
        return en;
    }
}
