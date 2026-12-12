# Görsel (render) aracı

Çerçeve varyantlarının görsellerini (stiller.jpg vb.) üreten küçük three.js sayfası.

1. Parçaları STL olarak çıkar (`kasa` klasöründe, örnek: varyant 22):
   ```
   for p in cerceve sag sol yazi nokta; do
     openscad -D 'part="yok"' -D "rp=\"$p\"" -D stil=22 -o gorsel/s22_$p.stl render.scad
   done
   ```
2. `cd gorsel && npm install`
3. Render al:
   ```
   node cek.js '[["g22.png","on=s22_&w=900&h=560&kam=-24,9,400&fov=27"]]'
   ```
   `kam` = yatay açı, dikey açı, uzaklık. `renk=%23ffffff` ile çerçeve rengini değiştirebilirsin.

Playwright'ın Chromium'u gerekiyor (`npm install` sonrası bir kez `npx playwright install chromium`).
