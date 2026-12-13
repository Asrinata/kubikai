// =====================================================================
//  Ekransız akıllı gözlük – 3D baskı kasası (kalın asetat tarzı çerçeve)
//  Sağ sap : ESP32-C3 Super Mini + TTP223 + INMP441 + PAM8302 + hoparlör
//  Sol sap : 3.7V 180mAh LiPo + TP4056 (Type-C) + mini sürgülü anahtar
//  Kapaklar tırnaklı (snap-fit): bastırınca "tık" diye oturur.
//  Menteşe pimi: 1.75mm filament parçası; eritme yok, kaburgalı delikte sıkı durur, itince çıkar.
//
//  Çıktı almak için:  openscad -D 'part="cerceve"' -o cerceve.stl gozluk.scad
//  part: "montaj", "cerceve", "sag_sap", "sag_kapak", "sol_sap", "sol_kapak"
// =====================================================================

part = "montaj";
$fn  = 40;

// ---------- genel ----------
wall = 1.2;          // duvar kalınlığı
lidT = 1.2;          // kapak kalınlığı
clr  = 0.2;          // baskı toleransı
D    = 7.2;          // sap iç derinliği
T    = wall + D + lidT;   // sap toplam kalınlığı (9.6)
H    = 23;           // arka kutu (pod) yüksekliği
neckH = H;           // sap ön kısmı da tam yükseklik (kalın sap görünümü)
podStart = 16;       // kutunun menteşeden uzaklığı
cavLen = 95.7;       // kutu iç uzunluğu
cx0    = podStart + wall;
podEnd = cx0 + cavLen + wall;
botR = 7; topR = 3;  // kutu köşe yarıçapları

// ---------- menteşe ----------
kR = 2.6;  zk = kR;  // menteşe silindiri yarıçapı / dış yüzeye uzaklığı
pinD = 1.95;  pinDf = 2.0;   // pim deliği (sap: serbest döner / çerçeve: ezilen kaburgalı)
pinSik = 1.6;                // çerçeve deliğindeki 3 kaburganın iç çapı: 1.75 filament sıkı geçer, eritmeden tutar
module pim_delik(d, h, sik=0){   // z ekseninde; sik>0 ise ezilen kaburgalar, iki uçta pah (itip çıkarmak için)
  difference(){
    union(){
      cylinder(d=d, h=h);
      cylinder(d1=d+1, d2=d, h=0.6);
      translate([0,0,h-0.6]) cylinder(d1=d, d2=d+1, h=0.6);
    }
    if (sik>0) for (a=[0,120,240]) rotate(a) translate([sik/2, -0.3, 1.6]) cube([1, 0.6, h-3.2]);
  }
}
neckX0 = 3.0;
ySplit = H/2;        // altta sap menteşesi, üstte çerçeve menteşesi
wireY = H - 2.9;  wireZ = 7.2;  wireD = 2.2;   // kablo geçiş deliği

// ---------- kapak tırnakları ----------
tabW = 6; tabTk = 0.8; tabDepth = 3.6; ridge = 0.25;
zr = T - lidT - 2.8;  // tırnak çıkıntısı yüksekliği

// ---------- parça ölçüleri (gelince kumpasla ölç, burayı düzelt) ----------
mc   = [22.5, 18, 4.2];   // ESP32-C3 Super Mini
ttp  = [15, 11, 2.6];     // TTP223
micD = 14.5; micT = 2.8;  // INMP441
pam  = [20, 16, 5];       // PAM8302 modülü
spk  = [30, 20, 4.5];     // 8Ω 1.5W hoparlör (20x30)
bat  = [34, 20.5, 5.2];   // LiPo yuvası: 180mAh (402030 / 502030 gibi) rahat sığar; boşluğu süngerle doldur
tp   = [28.5, 17.5, 1.0]; // TP4056 Type-C (pcb)

// sağ sap yerleşim
micX = cx0 + 7.5;  micY = H - wall - 7.3;
mcX0 = cx0 + 17;  pamX0 = cx0 + 41.5;  spkX0 = cx0 + 63.5;
ribsR = [cx0 + 15.5, cx0 + 40.2, cx0 + 62.2];
touchC = [mcX0 + mc[0]/2, H/2];
spkC   = [spkX0 + spk[0]/2, H/2];
// sol sap yerleşim
ribsL = [cx0 + 34.6, cx0 + cavLen - 29.3];
tpY = 11;  // TP4056 merkez yüksekliği (USB-C deliği)

tabsR = [[10,"top"],[10,"bot"],[26,"top"],[26,"bot"],[68,"top"],[68,"bot"],[0,"rear"]];
tabsL = [[10,"bot"],[60,"top"],[60,"bot"],[78,"top"],[78,"bot"],[98,"top"],[98,"bot"]];

// ---------- çerçeve ----------
// stil: Varyant 1-30 (görseller: stiller.jpg, stiller_aile.jpg)
// Seçilenler: 1 (varsayılan) · 22 · 26 · 29  → stl/cerceve.stl, cerceve_v22.stl, cerceve_v26.stl, cerceve_v29.stl
//   openscad -D 'part="cerceve"' -D stil=3 -o cerceve.stl gozluk.scad
stil = 1;
//        lensW lensH bridge rim  ty   browH  (ty: kaş üstü - cam üstü, browH: kaş bandı)
STILLER = [[0],
  ["Varyant 1",      52, 40, 18, 5,   7.5, 8.5],
  ["Varyant 2",    51, 38, 19, 5.5, 7,   9  ],
  ["Varyant 3",      47, 45, 20, 3.5, 12,  5  ],
  ["Varyant 4",    51, 44, 17, 6.5, 7.5, 9  ],
  ["Varyant 5",      54, 38, 17, 5.5, 7,   8  ],
  ["Varyant 6",         56, 46, 16, 3,   12,  5  ],
  ["Varyant 7",       52, 44, 18, 3.5, 12,  5  ],
  ["Varyant 8",      50, 44, 18, 5,   7.5, 8.5],
  ["Varyant 9",     55, 44, 15, 5,   7,   8.5],
  ["Varyant 10",54, 32, 18, 3,  8,   7  ],
// 11-30: kalın çerçeve (11-20) ve kaşlı (21-30) varyantları
//   ... rTI rTO rBI rBO (cam köşe yarıçapları: üst-iç, üst-dış, alt-iç, alt-dış) lift (dış üst köşe kalkışı)
//       alt (alt kenar kalınlığı; < rim ise kaşlı) kalk (kaşın dış uçta yükselmesi) kY (köprü alt yüksekliği)
//   ad                   W   H   br  rim  ty   brH  rTI rTO rBI rBO lift alt  kalk kY
  ["Varyant 11",        52, 40, 18, 5,   7.5, 8.5, 7,  6,  12, 15, 0,   5,   4,   7 ],
  ["Varyant 12",              52, 40, 18, 3.5, 7.5, 8,   7,  6,  12, 15, 0,   3.5, 0,   7 ],
  ["Varyant 13",             55, 45, 16, 5.5, 7.5, 9,   8,  7,  13, 17, 0,   5.5, 0,   7 ],
  ["Varyant 14",           52, 40, 18, 5,   7.5, 8.5, 12, 10, 16, 18, 0,   5,   0,   7 ],
  ["Varyant 15",            52, 40, 18, 5,   7.5, 8.5, 3,  3,  8,  12, 0,   5,   0,   7 ],
  ["Varyant 16",       55, 34, 17, 5,   7.5, 8.5, 6,  5,  11, 13, 0,   5,   0,   6 ],
  ["Varyant 17",     52, 40, 18, 5,   7.5, 8.5, 7,  6,  12, 15, 0,   5,   0,   13],
  ["Varyant 18",         52, 40, 18, 5,   8,   11,  7,  6,  12, 15, 0,   5,   2,   7 ],
  ["Varyant 19",          48, 43, 18, 5,   7.5, 8.5, 7,  6,  12, 14, 0,   5,   0,   8 ],
  ["Varyant 20",              53, 39, 17, 5,   8,   9,   8,  3,  12, 15, 1.5, 5,   6,   7 ],
  ["Varyant 21",       51, 38, 19, 5.5, 7,   9,   9,  7,  15, 17, 0,   1.6, 0,   7 ],
  ["Varyant 22",         51, 38, 19, 5.5, 7,   9,   9,  7,  15, 17, 0,   3,   0,   7 ],
  ["Varyant 23",          47, 44, 20, 5.5, 7,   9,   22, 22, 22, 22, 0,   2,   0,   9 ],
  ["Varyant 24",              51, 40, 18, 6,   7,   9.5, 4,  4,  8,  9,  0,   2.2, 0,   7 ],
  ["Varyant 25",        51, 38, 19, 5.5, 7,   9,   9,  7,  15, 17, 0,   2.2, 4.5, 7 ],
  ["Varyant 26",       54, 34, 18, 5.5, 7,   9,   7,  6,  13, 15, 0,   2,   0,   7 ],
  ["Varyant 27",         51, 38, 19, 7,   8,   11,  9,  7,  15, 17, 0,   2.2, 1.5, 7 ],
  ["Varyant 28",     51, 38, 19, 5.5, 7,   9,   9,  7,  15, 17, 0,   2.2, 0,   13],
  ["Varyant 29",          52, 40, 18, 5.5, 7.5, 8.5, 7,  6,  12, 15, 0,   2.8, 2,   7 ],
  ["Varyant 30",             49, 41, 19, 5.5, 7,   9,   5,  5,  20, 20, 0,   2,   0,   8 ]];
SS = STILLER[stil];
cift = stil==3 || stil==6 || stil==7;   // çift köprü: kaş bandı camdan ayrı (kablo bantta)
lensW = SS[1]; lensH = SS[2]; bridge = SS[3]; rim = SS[4]; browH = SS[6];
aile = stil > 10;
rimAlt = aile ? SS[12] : (stil==2 ? 2.2 : rim);   // alt kenar kalınlığı
kalk   = aile ? SS[13] : 0;                        // kaşın dış uçta yükselmesi
kopruY = aile ? SS[14] : 7;                        // köprü alt kenarı
Fd = 6; ledge = 1.2;              // çerçeve derinliği / cam yuvası basamağı
lensCX = bridge/2 + lensW/2;
topY = lensH/2 + SS[5];
splay = 6;                        // sapların dışa açılma açısı
zh = Fd + 3;
xh = lensCX + lensW/2 + rim + T - zk - 1;
xEnd = xh + zk;
wireYf = topY - H + wireY;

// ---------- logo: Remi ("remı" + kırmızı nokta) ----------
// Yazı 0.5mm kazınır; i'nin noktası 0.8mm yuva: içine kırmızı basılmış nokta (part="remi_nokta") ya da kırmızı oje.
logoX = 27; logoS = 8.5;               // logonun sap üstündeki yeri / yazı boyu
logoFont = "Caladea";                  // bilgisayarında Georgia varsa "Georgia" yap (sitedeki logo o)
dotR = 2.6/22*logoS; dotOff = [19.3/22*logoS, 14.8/22*logoS - 0.35*logoS];
module logo_yazi(){ translate([0,-0.35*logoS]) text("remı", size=logoS*0.72, font=logoFont, halign="center", valign="baseline"); }
module logo_nokta(g=0){ translate(dotOff) circle(dotR+g, $fn=32); }

// =====================================================================
module rrect(x0,y0,x1,y1,rb,rt){
  hull(){
    translate([x0+rb,y0+rb]) circle(rb);  translate([x1-rb,y0+rb]) circle(rb);
    translate([x0+rt,y1-rt]) circle(rt);  translate([x1-rt,y1-rt]) circle(rt);
  }
}
module fill2d(){ offset(r=-4) offset(r=4) children(); }
// kenarları yuvarlatılmış ekstrüzyon
module rslab(h, rb=0, rt=0, n=4){
  if (rb>0) for(i=[0:n-1]){ z0=rb*i/n; z1=rb*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,z0]) linear_extrude(z1-z0+0.01) offset(delta=-(rb-sqrt(rb*rb-(rb-zm)*(rb-zm)))) children(); }
  translate([0,0,rb]) linear_extrude(h-rb-rt) children();
  if (rt>0) for(i=[0:n-1]){ z0=rt*i/n; z1=rt*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,h-rt+z0-0.01]) linear_extrude(z1-z0+0.01) offset(delta=-(rt-sqrt(rt*rt-zm*zm))) children(); }
}

// ---------- sap profilleri ----------
module pod2d(){ rrect(podStart,0,podEnd,H,botR,topR); }
module neck2d(){ rrect(neckX0,H-neckH,podStart+8,H,2.5,2.5); }
module body2d(){ fill2d() union(){ pod2d(); neck2d(); } }
module cav2d(){ offset(delta=-wall) body2d(); }
// kulak arkası: kutudan sonra hem inceliyor hem kalınlığı azalıyor, yumuşak kıvrım
// [x, y, yarıçap, kalınlık]
tailPts = [[podEnd-6, H-5,   5.0, 8.4],
           [podEnd+6, H-4.6, 4.6, 6.8],
           [127,      H-4.1, 4.1, 5.6],
           [133.5,    H-5.2, 3.9, 5.1],
           [139,      H-8.8, 3.7, 4.8],
           [142.8,    H-14,  3.5, 4.6],
           [144.8,    H-20.5,3.35,4.5],
           [145.3,    H-27,  3.2, 4.4]];
module rdisk(r, t, rr=1.2){
  rotate_extrude($fn=36) hull(){
    square([0.01, t]);
    translate([r-rr, rr]) circle(rr, $fn=16);
    translate([r-rr, t-rr]) circle(rr, $fn=16);
  }
}
module tail3d(){
  for (i=[0:len(tailPts)-2]) hull(){
    a = tailPts[i]; b = tailPts[i+1];
    translate([a[0],a[1],0]) rdisk(a[2], a[3]);
    translate([b[0],b[1],0]) rdisk(b[2], b[3]);
  }
}

// tırnak konumlandırma (kanonik: duvar iç yüzü y=0, dışarı +y)
module tab_place(s){
  if (s[1]=="top") translate([s[0], H-wall, 0]) children();
  else if (s[1]=="bot") translate([s[0], (s[0]<podStart ? H-neckH+wall : wall), 0]) rotate([0,0,180]) children();
  else translate([cx0+cavLen, 13.5, 0]) rotate([0,0,-90]) children();
}
module tab_canon(){
  z0 = T-lidT-tabDepth;
  translate([-tabW/2, -clr-tabTk, z0]) cube([tabW, tabTk, tabDepth+0.01]);
  rotate([90,0,90]) linear_extrude(tabW-0.6, center=true)
    polygon([[-clr-0.01, zr-0.8], [-clr+ridge, zr-0.05], [-clr+ridge, zr+0.15], [-clr-0.01, zr+0.5]]);
}
module groove_canon(){ translate([-(tabW+0.8)/2, -0.01, zr-0.5]) cube([tabW+0.8, 0.46, 1.0]); }

// ---------- sap gövdesi ----------
module temple(side){
  tabs = side=="R" ? tabsR : tabsL;
  ribs = side=="R" ? ribsR : ribsL;
  difference(){
    union(){
      difference(){
        union(){
          rslab(T-lidT, 1.8, 0) body2d();
          tail3d();
          // sap menteşesi (alt)
          translate([0, H-neckH, zk]) rotate([-90,0,0]) cylinder(r=kR, h=ySplit-0.15-(H-neckH));
          translate([0, H-neckH, 0]) cube([neckX0+1, ySplit-0.15-(H-neckH), 2*kR]);
        }
        translate([0,0,wall]) linear_extrude(T) cav2d();
      }
      // yerleştirme kaburgaları (üstte kablo çentiği var)
      intersection(){
        for (rx = ribs) difference(){
          translate([rx, 0, wall-0.01]) cube([0.8, H, D-0.8]);
          translate([rx-1, H-wall-3.5, 0]) cube([3, 10, 20]);
        }
        translate([0,0,wall-0.1]) linear_extrude(T) cav2d();
      }
    }
    // pim deliği
    translate([0, H-neckH-0.01, zk]) rotate([-90,0,0]) pim_delik(pinD, neckH+0.02);
    // kablo geçişi (boyun ön duvarı)
    translate([neckX0-1, wireY, wireZ]) rotate([0,90,0]) cylinder(d=wireD, h=wall+3);
    // kapak tırnak yuvaları
    for (s = tabs) tab_place(s) groove_canon();
    // tırnakla açma çentiği
    translate([45-3, -1, T-lidT-0.8]) cube([6, wall+1.01, 1]);
    if (side=="R"){
      // mikrofon deliği
      translate([micX, micY, -0.1]) cylinder(d=1.0, h=wall+0.3);
      translate([micX, micY, -0.01]) cylinder(d1=2.4, d2=1.0, h=0.7);
      // dokunmatik nokta (dışta hafif çukur, duvar inceliyor)
      translate([touchC[0], touchC[1], -0.1]) cylinder(d=10, h=0.5);
    } else {
      // TP4056 USB-C şarj girişi (arka duvar)
      hull() for (dy=[-2.9,2.9]) translate([cx0+cavLen-1, tpY+dy, wall+2.6]) rotate([0,90,0]) cylinder(r=2.05, h=wall+3);
      // Remi logosu (dış yüzey)
      translate([logoX, H/2, -0.1]) {
        linear_extrude(0.6) logo_yazi();
        linear_extrude(0.9) logo_nokta(0.1);
      }
      // açma/kapama anahtarı yarığı (boyun üstü)
      translate([11-2.4, H-wall-0.5, wall+3.6-1.1]) cube([4.8, wall+1, 2.2]);
    }
  }
}

// ---------- kapak ----------
module lid(side){
  tabs = side=="R" ? tabsR : tabsL;
  difference(){
    union(){
      translate([0,0,T-lidT]) rslab(lidT, 0, 0.9) offset(delta=-0.05) body2d();
      for (s = tabs) tab_place(s) tab_canon();
    }
    if (side=="R")  // hoparlör ızgarası
      for (i=[-6:6], j=[-4:4]) {
        dx = i*2.2 + (j%2==0 ? 0 : 1.1);  dy = j*1.9;
        if (pow(dx/12.5,2) + pow(dy/7.8,2) <= 1)
          translate([spkC[0]+dx, spkC[1]+dy, T-lidT-1]) cylinder(d=1.3, h=lidT+2, $fn=12);
      }
  }
}

// ---------- çerçeve tarafı menteşe parçası (sap koordinatlarında) ----------
Lf = 12;
module lug_local(){
  difference(){
    union(){
      translate([-Lf, ySplit+0.15, 0]) cube([Lf, H-ySplit-0.15, T]);
      translate([0, ySplit+0.15, zk]) rotate([-90,0,0]) cylinder(r=kR, h=H-ySplit-0.15);
      translate([-Lf, H-neckH, 0]) cube([Lf-kR-0.4, ySplit+0.15-(H-neckH), T]);
      // açılma durdurucu (iç taraf)
      translate([-Lf, H-neckH, zk+kR+0.4]) cube([Lf+neckX0-0.2, neckH, T-(zk+kR+0.4)]);
    }
    translate([0, H-neckH-1, zk]) rotate([-90,0,0]) cylinder(r=kR+0.4, h=ySplit-0.15-(H-neckH)+1);
    translate([0, H-neckH-0.01, zk]) rotate([-90,0,0]) pim_delik(pinDf, neckH+0.02, pinSik);
    translate([-3.8, wireY, wireZ]) rotate([0,90,0]) cylinder(d=wireD, h=10);
  }
}
module place_R(){ translate([xh, topY-H, zh]) rotate([0, splay-90, 0]) translate([0,0,-zk]) children(); }

module lens1(){   // +x = dış taraf
  w=lensW/2; h=lensH/2;
  if (aile) hull(){
    translate([-w+SS[7], h-SS[7]]) circle(SS[7]);   translate([ w-SS[8], h-SS[8]+SS[11]]) circle(SS[8]);
    translate([-w+SS[9],-h+SS[9]]) circle(SS[9]);   translate([ w-SS[10],-h+SS[10]]) circle(SS[10]);
  }
  else if (stil==1) hull(){
    translate([-w+7,  h-7])  circle(7);   translate([ w-6,  h-6])  circle(6);
    translate([-w+13, -h+12]) circle(12); translate([ w-17, -h+15]) circle(15);
  }
  else if (stil==2) hull(){
    translate([-w+9, h-9]) circle(9);     translate([ w-7, h-7]) circle(7);
    translate([-w+15,-h+15]) circle(15);  translate([ w-17,-h+17]) circle(17);
  }
  else if (stil==3) scale([1, lensH/lensW]) circle(w, $fn=96);
  else if (stil==4) rrect(-w,-h,w,h,8,5);
  else if (stil==5) hull(){
    translate([-w+9, h-9]) circle(9);     translate([ w-2.5, h+1]) circle(2.5);
    translate([-w+14,-h+13]) circle(13);  translate([ w-13,-h+12]) circle(12);
  }
  else if (stil==6) hull(){              // damla: alt uç burna yakın, dış taraf yukarıda kıvrılır
    translate([-w+4, h-4]) circle(4);     translate([ w-9, h-9]) circle(9);
    translate([-w+23,-h+22]) circle(22);  translate([ w-12, -h+26]) circle(12);
  }
  else if (stil==7) offset(r=2.5) offset(delta=-2.5) scale([w, h]) circle(1, $fn=6);
  else if (stil==8) offset(r=2) offset(delta=-2) scale([w/cos(22.5), h/cos(22.5)]) rotate(22.5) circle(1, $fn=8);
  else if (stil==9) hull(){
    translate([-w+3, h-3]) circle(3);     translate([ w-3, h-3]) circle(3);
    translate([-w+16,-h+16]) circle(16);  translate([ w-18,-h+18]) circle(18);
  }
  else rrect(-w,-h,w,h,7,5);
}
module lens2d(g=0){
  for (s=[-1,1]) translate([s*lensCX,0]) mirror([s<0?1:0,0]) offset(r=g) lens1();
}
// burun: köprünün altında tepesi yuvarlak, aşağı açılan kemer; pedler çerçeveyle tek parça,
// kemerin iki yanında arkaya doğru eğimle uzanır (asetat gözlüklerdeki gibi)
burunTip = "ped";               // "ped": kollu oval burun pedleri (metal köprülü klasik gözlükler gibi) / "kemer": tek parça kemer
burunTepe = 5;                   // kemer tepesinin yarıçapı (tepe genişliği = 2 × bu)
pedD      = 4.5;                 // pedlerin çerçeve arkasından derinliği
module burun_acik2d(){ if (burunTip=="kemer") burun_kemer2d(); }
module burun_kemer2d(){           // yanları cam kenarını izler, aşağı doğru açılır
  rn = bridge/2 - burunTepe;     // burun yanındaki çerçeve kalınlığı
  offset(r=-1.5) offset(r=1.5) union(){
    translate([0, kopruY-burunTepe]) circle(burunTepe, $fn=48);
    difference(){
      polygon([[-bridge/2, kopruY-burunTepe], [bridge/2, kopruY-burunTepe],
               [12, -lensH/2-rim-6], [-12, -lensH/2-rim-6]]);
      lens2d(rn);
    }
  }
}
module ped2d(s, ic=0){           // s: taraf; ic: kemer kenarından içeri ne kadar boş kalsın
  difference(){
    intersection(){
      offset(r=3.4) burun_acik2d();
      translate([s>0 ? 0 : -50, -lensH/2+3]) square([50, kopruY-5+lensH/2-3]);
    }
    offset(r=ic) burun_acik2d();
    lens2d(1.2);
  }
}
module nosepads(){
  for (s=[-1,1]) hull(){
    translate([0,0,Fd-0.5]) linear_extrude(0.5) ped2d(s, 0);
    translate([0,0,Fd+pedD-0.5]) linear_extrude(0.5) ped2d(s, 1.8);
  }
}
// kollu oval pedler: köprünün yanından arkaya uzanan ince kol, ucunda burna bakan eğik oval ped
pedK = [6.6, -3.5];              // kolun çerçeveden çıktığı yer (x, y)
pedU = [[6.3, -5.5], [8.6, -15]];// pedin üst ve alt ucu (x, y)
pedZ = [Fd-0.2, Fd+6.5];         // pedin derinlik aralığı: çerçeveye yapışık başlar, desteksiz basılır
pedA = 1.3;                      // arkaya doğru dışa açılma (burun yüze doğru genişler)
module kollu_pedler(){
  for (s=[-1,1]) {
    hull()                                                    // ped: yuvarlak köşeli ince oval
      for (u=pedU, z=pedZ) translate([s*(u[0] + (z==pedZ[1] ? pedA : 0)), u[1], z]) sphere(r=0.85, $fn=16);
    hull(){                                                   // kol
      translate([s*pedK[0], pedK[1], Fd-0.6]) sphere(r=0.95, $fn=16);
      translate([s*(pedU[0][0]+0.6), (pedU[0][1]+pedU[1][1])/2+2, pedZ[0]+0.6]) sphere(r=0.85, $fn=16);
    }
  }
}
// eski ayrı pedler (çift köprülü varyantlar için)
module pad2d(s, sh=0){
  translate([-s*sh,0]) hull(){ translate([s*6.2,-4]) circle(1.4); translate([s*9.4,-14]) circle(1.4); }
}
module nosepads_eski(){
  for (s=[-1,1]) hull(){
    translate([0,0,Fd-0.5]) linear_extrude(0.5) pad2d(s, 0);
    translate([0,0,Fd+4]) linear_extrude(0.5) offset(r=-0.3) pad2d(s, 1.2);
  }
}
module frame2d(){
  module menteseler() for (s=[-1,1]) hull(){                   // menteşe blokları, rime eğimle bağlanır
    translate([s*(xEnd-7),0]) rrect(-7, topY-H, 7, topY, 3, 3);
    translate([s*(xEnd-12), topY-H-9]) circle(2.5);
  }
  kas = [-xEnd, topY-browH, xEnd, topY];
  if (cift) {                                                  // çift köprü: bant camdan boşlukla ayrılır
    offset(r=-2.5) offset(r=2.5) union(){
      lens2d(rim);
      translate([-5, 0]) square([10, topY-browH+1]);           // köprü
      menteseler();
    }
    rrect(kas[0], kas[1], kas[2], kas[3], 2.4, 2.4);
    translate([-3, topY-browH-4]) square([6, 5]);              // orta bağ
  } else
  offset(r=1.2) offset(delta=-1.2) difference(){ offset(r=-2.5) offset(r=2.5) union(){
    if (rimAlt < rim) {                                        // kaşlı: üst kalın, alt ince tel
      lens2d(rimAlt);
      intersection(){ lens2d(rim); translate([-300,-3]) square([600,300]); }
    } else lens2d(rim);
    if (stil==5 || kalk > 0) for (s=[-1,1]) hull(){            // kaş dışa doğru yükselir
      translate([0, kas[1]]) square([0.1, browH]);
      translate([s*(xEnd-5), topY+(stil==5 ? 3 : kalk)-(stil==5 ? 0 : 5)]) circle(5);
      translate([s*(xEnd-3), kas[1]+3]) circle(3);
    } else
    rrect(kas[0], kas[1], kas[2], kas[3], 3, 3);               // kaş
    if (burunTip=="kemer")
      translate([-bridge/2, -lensH/2]) square([bridge, topY-1.5+lensH/2]);   // köprü dolgusu (altına kemer oyulur)
    else
      translate([-6, kopruY]) square([12, aile ? min(lensH/2, topY-1.5-kopruY) : lensH/2]);   // köprü (altı kemer olur)
    menteseler();
    if (stil==5) for (s=[-1,1]) hull(){                        // kedi göz kanadı
      translate([s*(xEnd-4), topY+3]) circle(5);
      translate([s*(lensCX+lensW/2-6), topY-10]) circle(6);
    }
  }
    burun_acik2d();
  }
}

module frame(){
  if (!cift && burunTip=="ped") kollu_pedler();
  difference(){
    union(){
      rslab(Fd, 1.6, 0.8) frame2d();
      if (cift) nosepads_eski(); else if (burunTip=="kemer") nosepads();
      for (m=[0,1]) mirror([m,0,0]) intersection(){
        place_R() lug_local();
        translate([-200,-200,0]) cube([400,400,100]);
      }
    }
    translate([0,0,-1]) linear_extrude(Fd+2) lens2d(0);
    translate([0,0,ledge]) linear_extrude(Fd+20) lens2d(1.0);      // cam yuvası (arkadan)
    translate([-(xh-3), wireYf-0.8, Fd-1.6]) cube([2*(xh-3), 1.6, 1.7]);   // kablo kanalı
  }
}

// ---------- montaj görünümü için parçaların temsili ----------
module comps(side){
  if (side=="R"){
    color("#1e3a8a") translate([micX, micY, wall]) cylinder(d=micD, h=micT);
    color("#dc2626") translate([touchC[0]-ttp[0]/2, touchC[1]-ttp[1]/2, wall]) cube(ttp);
    color("#111827") translate([mcX0, H/2-mc[1]/2, wall+ttp[2]]) cube(mc);
    color("#7c3aed") translate([pamX0, H/2-pam[1]/2, wall]) cube(pam);
    color("#9ca3af") translate([spkX0, H/2-spk[1]/2, T-lidT-spk[2]]) cube(spk);
  } else {
    color("#a3a3a3") translate([cx0+0.3, H/2-bat[1]/2, wall]) cube(bat);
    color("#2563eb") translate([cx0+cavLen-tp[0], tpY-tp[1]/2, wall]) cube(tp);
    color("#e5e7eb") translate([cx0+cavLen-7.5, tpY-4.5, wall+1]) cube([7.5, 9, 3.2]);
    color("#f59e0b") translate([8, H-wall-3.5, wall+2.5]) cube([7, 3.5, 2.2]);
  }
}

// =====================================================================
if (part=="montaj") rotate([90,0,0]) {
  color("#34373d") frame();
  place_R(){ color("#34373d") temple("R"); color("#3a3a3e") lid("R"); comps("R"); }
  mirror([1,0,0]) place_R(){ color("#34373d") temple("L"); color("#3a3a3e") lid("L"); comps("L");
    color("#ff5a3c") translate([logoX, H/2, 0.1]) translate([dotOff[0], dotOff[1], -0.01]) cylinder(r=dotR-0.05, h=0.8); }
}
if (part=="acik_sag"){   // kapağı açık sağ sap (içi görünsün)
  color("#34373d") temple("R"); comps("R");
  translate([0,-30,T]) mirror([0,0,1]) color("#3a3a3e") lid("R");
}
if (part=="acik_sol"){
  color("#34373d") temple("L"); comps("L");
  translate([0,-30,T]) mirror([0,0,1]) color("#3a3a3e") lid("L");
}
if (part=="cerceve")   frame();
if (part=="sag_sap")   temple("R");
if (part=="sol_sap")   mirror([1,0,0]) temple("L");          // sol sap sağın ayna görüntüsü
if (part=="sag_kapak") translate([0,0,T]) mirror([0,0,1]) lid("R");
if (part=="remi_nokta") cylinder(r=dotR-0.05, h=0.8, $fn=32);   // kırmızı filamentle bas
if (part=="sol_kapak") mirror([1,0,0]) translate([0,0,T]) mirror([0,0,1]) lid("L");
