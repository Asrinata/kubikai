// =====================================================================
//  Remi Gözlük v2 (kameralı) – 3D baskı kasası (kalın asetat tarzı çerçeve)
//  Sağ sap (v2): ESP32-CAM + taşıyıcı PCB (PAM8302, HT7333...) + INMP441 + TTP223 + hoparlör
//  Kamera kapsülü: sağ sapın dışına, menteşe yanına vidalanır; OV2640 (75 mm FPC) + mahremiyet LED'i
//  Sol sap (v1, değişmedi): 3.7V LiPo + TP4056 (Type-C) + mini sürgülü anahtar
//  Çerçeve: 30 varyant; camlar kanala (yuvaya) geçer, cam ölçüsü parametre (cam*)
//  Kapaklar tırnaklı (snap-fit): bastırınca "tık" diye oturur.
//  Menteşe pimi: 1.75mm filament parçası; eritme yok, kaburgalı delikte sıkı durur, itince çıkar.
//
//  Çıktı almak için:  openscad -D 'part="cerceve"' -o cerceve.stl gozluk.scad
//  part: "montaj", "cerceve", "sag_sap", "sag_kapak", "kamera_kapsul", "sol_sap", "sol_kapak",
//        "remi_nokta", "cam" (2D, SVG), "pcb_sinir" (2D, SVG), "acik_sag", "acik_sol"
//  Çakışma kontrolleri: part="k_..." (bkz. en alt, kontrol.sh)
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

// ---------- sol sap parça ölçüleri (gelince kumpasla ölç, burayı düzelt) ----------
bat  = [34, 20.5, 5.2];   // LiPo yuvası: 180mAh (402030 / 502030 gibi) rahat sığar; boşluğu süngerle doldur
tp   = [28.5, 17.5, 1.0]; // TP4056 Type-C (pcb)
ribsL = [cx0 + 34.6, cx0 + cavLen - 29.3];
tpY = 11;  // TP4056 merkez yüksekliği (USB-C deliği)
tabsL = [[10,"bot"],[60,"top"],[60,"bot"],[78,"top"],[78,"bot"],[98,"top"],[98,"bot"]];

// ---------- cam (gözlük camı) yuvası ----------
// Cam, çerçevenin içindeki kanala (yuvaya) arkadan bastırılarak geçer. Ölçüler parametre:
camKal   = 2.0;    // cam kalınlığı (prototip: 2 mm pleksi; optikçi organik cam genelde 1.8-2.2)
camKanal = 0.8;    // kanal derinliği: camın açıklık kenarından çerçeveye girdiği pay
camPay   = 0.15;   // cam kesim payı (cam, kanal dibinden bu kadar küçük kesilir)
camOn    = 1.2;    // ön dudak kalınlığı (camın önündeki çerçeve)
camArka  = 0.35;   // arka dudak: camı tutan çıkıntı (büyütürsen daha sıkı, küçültürsen kolay takılır)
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
Fd = 6;                          // çerçeve derinliği (cam yuvası: cam* parametreleri)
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
// kisa=true: ESP32-CAM'in yanından geçen kısa tırnak (kartın üstünde kalır)
function tabD(k) = k ? 2.1 : tabDepth;
function tabZr(k) = k ? T-lidT-1.3 : zr;
module tab_canon(k=false){
  z0 = T-lidT-tabD(k);  r = tabZr(k);
  translate([-tabW/2, -clr-tabTk, z0]) cube([tabW, tabTk, tabD(k)+0.01]);
  rotate([90,0,90]) linear_extrude(tabW-0.6, center=true)
    polygon([[-clr-0.01, r-0.8], [-clr+ridge, r-0.05], [-clr+ridge, r+0.15], [-clr-0.01, r+0.5]]);
}
module groove_canon(k=false){ translate([-(tabW+0.8)/2, -0.01, tabZr(k)-0.5]) cube([tabW+0.8, 0.46, 1.0]); }

// ---------- sol sap gövdesi (v1, değişmedi) ----------
module temple(side){
  tabs = tabsL;
  ribs = ribsL;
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
    {   // (v1 sağ sap kaldırıldı; sağ sap artık temple_R2)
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

// ---------- sol kapak ----------
module lid(side){
  tabs = tabsL;
  difference(){
    union(){
      translate([0,0,T-lidT]) rslab(lidT, 0, 0.9) offset(delta=-0.05) body2d();
      for (s = tabs) tab_place(s) tab_canon();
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
// burun pedleri: çerçeveyle tek parça, rim arkasında gizli, burna doğru açılı
module pad2d(s, sh=0){
  translate([-s*sh,0]) hull(){ translate([s*6.2,-4]) circle(1.4); translate([s*9.4,-14]) circle(1.4); }
}
module nosepads(){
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
  offset(r=-2.5) offset(r=2.5) union(){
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
    translate([-6, kopruY]) square([12, aile ? min(lensH/2, topY-1.5-kopruY) : lensH/2]);             // köprü (altı kemer olur)
    menteseler();
    if (stil==5) for (s=[-1,1]) hull(){                        // kedi göz kanadı
      translate([s*(xEnd-4), topY+3]) circle(5);
      translate([s*(lensCX+lensW/2-6), topY-10]) circle(6);
    }
  }
}
module frame(){
  difference(){
    union(){
      rslab(Fd, 1.6, 0.8) frame2d();
      nosepads();
      for (m=[0,1]) mirror([m,0,0]) intersection(){
        place_R() lug_local();
        translate([-200,-200,0]) cube([400,400,100]);
      }
    }
    translate([0,0,-1]) linear_extrude(Fd+2) lens2d(0);            // görünen açıklık
    cam_yuvasi();                                                   // kanal + arkadan geçme pahı
    translate([-(xh-3), wireYf-0.8, Fd-1.6]) cube([2*(xh-3), 1.6, 1.7]);   // kablo kanalı
  }
}

// ---------- cam yuvası (çerçevede) ----------
module cam_yuvasi(){
  z1 = camOn + camKal + 0.2;
  translate([0,0,camOn]) linear_extrude(camKal+0.2) lens2d(camKanal);            // kanal
  n = 4;                                                                         // arkadan geçme pahı
  for (i=[0:n-1]) translate([0,0,z1 + (Fd-z1)*i/n - 0.005])
    linear_extrude((Fd-z1)/n + 0.01) lens2d(camArka + (camKanal-camArka)*i/(n-1));
  translate([0,0,Fd-0.01]) linear_extrude(20) lens2d(camKanal);                  // arkası (burun pedleri dahil) açık
}
module cam2d(){ lens2d(camKanal - camPay); }   // kesilecek camlar (önden bakış, ikisi yerinde)

// =====================================================================
//  SAĞ SAP v2  (ESP32-CAM)
//  Sap koordinatları: x menteşeden kulağa, y yukarı (0 = menteşe altı, H = üst çizgi, kaşla hizalı),
//  z dış yüzden (0) içe, kapağa (T). Kapak başa bakan iç yüzde.
// =====================================================================
// ESP32-CAM (AI-Thinker) — taşıyıcı PCB'ye pinleriyle düz lehimli, SD yuvası PCB'ye bakar
esp     = [40.5, 27];     // kart (x boyu, y yüksekliği)
espSD   = 1.9;            // SD yuvası yüksekliği (kart bunun üstüne oturur)
espPcb  = 1.0;            // ESP32-CAM PCB kalınlığı
espUst  = 3.1;            // ESP32-S modülü (kalkan) yüksekliği
tasT    = 0.8;            // taşıyıcı PCB kalınlığı (KAMERA_PLAN: 0.8 mm)
espX0   = 18.5;           // ESP32-CAM ön ucu (kamera soketi bu uçta, öne bakar)
espY1   = H - wall - clr; espY0 = espY1 - esp[1];
espX1   = espX0 + esp[0];
espZ0   = wall + tasT + espSD;                 // ESP32-CAM PCB alt yüzü
espZ1   = espZ0 + espPcb + espUst;             // kalkan üstü (kapak iç yüzü T-lidT = 8.4)
yAlt    = espY0 - wall - clr;                  // ESP bölgesinde sapın alt çizgisi (-7)
rb2     = 6;                                   // alt şişkinlik köşe yarıçapı
botR2   = 4;                                   // sağ sap arka alt köşe (hoparlör köşeye kadar girsin)
// taşıyıcı PCB (önerilen en büyük dış hat; KiCad dış hattı gelince tasX0/tasX1/tasDelik güncelle)
tasX0 = 15;  tasX1 = 82.5;  tasBos = 0.3;
tasDelik = [[81.0, 5], [81.0, 18]];            // M2 değil: kasadaki Ø1.9 pimlere oturan Ø2.2 delikler
// taşıyıcı üstündeki ve sapın arkasındaki parçalar
pam   = [19, 17.8, 3.5];  pamX0 = 60.5;          // PAM8302 (pinleri düz lehimli)
spk   = [30, 20, 4.5];    spkX0 = 81.2;          // 8Ω 1.5W hoparlör (20x30), kapağa yapışık
micD  = 14.5; micT = 2.5; micC = [92, 11];     // INMP441 (yuvarlak modül), dış duvara yapışık, hoparlörün altında
ttp   = [11, 15, 2.3];    ttpX0 = 100.5;          // TTP223 (x, y, kalınlık), dış duvara yapışık, hoparlörün altında
ttpC  = [ttpX0 + ttp[0]/2, H/2];
spkC  = [spkX0 + spk[0]/2, H/2];
// kamera FPC yarığı (sap dış duvarında, kapsülün altında) ve kapsül vidaları
podY0 = 3.6;  podY1 = 19.4;                    // kapsül yüksekliği (sap y'sinde)
fpcX0 = 5.5;  fpcX1 = 7.3;                     // yarık
vidaX = 12;   vidaY = [7.5, 15.5];             // 2× M2x8 sac vidası (içeriden, başı boyunda)
// kapak tırnakları: [x, yer] ; "alt2" = ESP bölgesindeki düz alt, "egim" = arkaya incelen alt
tabsR2 = [[10,"top"],[30,"top",1],[50,"top",1],[66,"top",1],[77,"top",1],[28,"alt2",1],[50,"alt2",1],[92,"egim"],[0,"rear"]];

// arkaya incelen alt çizgi: şişkinliğin arka köşesi ile kutunun arka köşesine teğet
eC1 = [espX1, yAlt + rb2];  eR1 = rb2;
eC2 = [podEnd - botR2, botR2]; eR2 = botR2;
eL  = norm(eC2 - eC1);
ePhi = atan2(eC2[1]-eC1[1], eC2[0]-eC1[0]) - asin((eR2-eR1)/eL);
eN  = [sin(ePhi), -cos(ePhi)];

module body2dR(){
  fill2d() union(){
    neck2d();
    hull(){ rrect(podStart, 0, podEnd, H, botR2, topR); rrect(espX0 - rb2, yAlt, espX1 + rb2, H, rb2, topR); }
  }
}
module cav2dR(){ offset(delta=-wall) body2dR(); }
module tas2d(){ intersection(){ offset(delta=-tasBos) cav2dR(); translate([tasX0, -50]) square([tasX1-tasX0, 100]); } }

module tab_placeR(s){
  if (s[1]=="top") translate([s[0], H-wall, 0]) children();
  else if (s[1]=="alt2") translate([s[0], yAlt+wall, 0]) rotate([0,0,180]) children();
  else if (s[1]=="egim") {
    p0 = eC1 + (eR1-wall)*eN;  t = (s[0]-p0[0])/cos(ePhi);
    translate([p0[0] + t*cos(ePhi), p0[1] + t*sin(ePhi), 0]) rotate([0,0,180+ePhi]) children();
  }
  else translate([cx0+cavLen, 13.5, 0]) rotate([0,0,-90]) children();
}

module temple_R2(){
  difference(){
    union(){
      difference(){
        union(){
          rslab(T-lidT, 1.8, 0) body2dR();
          tail3d();
          translate([0, H-neckH, zk]) rotate([-90,0,0]) cylinder(r=kR, h=ySplit-0.15-(H-neckH));
          translate([0, H-neckH, 0]) cube([neckX0+1, ySplit-0.15-(H-neckH), 2*kR]);
        }
        translate([0,0,wall]) linear_extrude(T) cav2dR();
      }
      // taşıyıcı PCB pimleri
      for (p = tasDelik) translate([p[0], p[1], wall-0.01]) cylinder(d=1.9, h=tasT+0.7, $fn=20);
      // INMP441 / TTP223 konum çerçeveleri (alçak, 0.8 mm)
      translate([micC[0], micC[1], wall-0.01]) difference(){ cylinder(d=micD+1.6, h=0.8); translate([0,0,-1]) cylinder(d=micD+0.4, h=3); translate([-micD,-1.5,-1]) cube([2*micD,3,3]); }
      // vida yatakları (boyun içinde, dış duvara yapışık)
      for (y = vidaY) translate([vidaX, y, wall-0.01]) cylinder(d=4.4, h=1.2);
    }
    // pim deliği
    translate([0, H-neckH-0.01, zk]) rotate([-90,0,0]) pim_delik(pinD, neckH+0.02);
    // sol saptan gelen + / GND kablosu (boyun ön duvarı)
    translate([neckX0-1, wireY, wireZ]) rotate([0,90,0]) cylinder(d=wireD, h=wall+3);
    // kapak tırnak yuvaları
    for (s = tabsR2) tab_placeR(s) groove_canon(len(s)>2);
    // tırnakla açma çentiği (ESP bölgesinin düz altında)
    translate([45-3, yAlt-1, T-lidT-0.8]) cube([6, wall+1.01, 1]);
    // kamera FPC + LED kablosu yarığı (dış duvar, kapsülün altında kalır)
    translate([fpcX0, podY0+1.2, -0.1]) cube([fpcX1-fpcX0, podY1-podY0-2.4, wall+0.3]);
    // kapsül vidaları (Ø2.3 geçiş, baş içeride)
    for (y = vidaY) translate([vidaX, y, -0.1]) cylinder(d=2.3, h=wall+2, $fn=20);
    // mikrofon deliği (INMP441 portu)
    translate([micC[0], micC[1], -0.1]) cylinder(d=1.0, h=wall+0.3);
    translate([micC[0], micC[1], -0.01]) cylinder(d1=2.4, d2=1.0, h=0.7);
    // dokunmatik nokta (dışta hafif çukur, duvar inceliyor)
    translate([ttpC[0], ttpC[1], -0.1]) cylinder(d=10, h=0.5);
  }
}

module lid_R2(){
  difference(){
    union(){
      translate([0,0,T-lidT]) rslab(lidT, 0, 0.9) offset(delta=-0.05) body2dR();
      for (s = tabsR2) tab_placeR(s) tab_canon(len(s)>2);
      // ışık lifini flaş LED'in üstünde tutan ped
      if (isikTip=="lif") { zp = espZ0+espPcb+flasH+isikD+0.1;
        translate([flas[0], flas[1], zp]) difference(){ cylinder(d=4, h=T-lidT-zp+0.01); translate([-3,-(isikD+0.3)/2,-0.01]) cube([6, isikD+0.3, 0.5]); } }
    }
    // hoparlör ızgarası
    for (i=[-6:6], j=[-4:4]) {
      dx = i*2.2 + (j%2==0 ? 0 : 1.1);  dy = j*1.9;
      if (pow(dx/12.5,2) + pow(dy/7.8,2) <= 1)
        translate([spkC[0]+dx, spkC[1]+dy, T-lidT-1]) cylinder(d=1.3, h=lidT+2, $fn=12);
    }
  }
}

// =====================================================================
//  KAMERA KAPSÜLÜ (ayrı parça, sağ sapın dış yüzüne 2 vidayla)
//  "Menteşe-göreli" koordinatlar: X dışa (çerçevenin dış kenarı X = zk), Y = sap y'si,
//  Z arkaya (çerçeve ön yüzü Z = -zh). Kamera ekseni çerçeveye diktir (sapın 6° açılmasından bağımsız).
//  Lens ön yüzü çerçeve ön yüzüyle aynı düzlemde (0.3 mm önde): çerçeve görüşü kapatmaz.
// =====================================================================
module T2R(){ rotate([0, splay-90, 0]) translate([0,0,-zk]) children(); }   // sap → menteşe-göreli
module R2T(){ translate([0,0,zk]) rotate([0, 90-splay, 0]) children(); }   // menteşe-göreli → sap

kamTip = 66;   // 66 (OV2640 standart), 120, 160 (geniş açı). Hepsi 24 pin, 75 mm FPC'li modül.
// Gizlilik ışığı: ESP32-CAM'in flaş LED'i (GPIO4, düşük PWM). LED sapın içinde, kapağa bakıyor;
// ışığı 1 mm PMMA ışık lifi (ucu 45° kesik, LED'in üstüne yatık yapışık) kapsülün önündeki pencereye taşır.
isikTip = "lif";   // "lif" ya da "led3" (3 mm LED, GPIO4'e paralel kablolu)
isikD   = 1.0;     // ışık lifi çapı
flas    = [espX0 + 3.5, espY0 + 3.0];          // flaş LED'in yeri (tahmin; PCB oturumu kesinleştirecek)
flasH   = 1.0;                                 // flaş LED yüksekliği (kart üstünden)
progX   = 64;  progY = 0.2;                    // 1×5 programlama başlığı (5V GND U0R U0T IO0), PAM8302'nin altı
//       [kart kenarı, lens çapı, lensin tutucudan çıkıntısı, tutucu+kart derinliği]
KAM = kamTip==160 ? [9.0, 8.6, 6.0, 4.0]
    : kamTip==120 ? [8.5, 8.0, 3.5, 4.0]
    :               [8.5, 6.6, 1.2, 4.0];
kamG  = KAM[0] + 0.4;                     // cep
kamZf = -(Fd + 3) - 0.3;                  // lens ön yüzü (zh = Fd + 3)
kamFw = max(KAM[2], 1.0);                 // ön duvar = lens çıkıntısı (lens ucu yüzeyle aynı)
kamX  = zk + 0.6 + 1.0 + 0.8 + kamG/2;    // eksen: çerçeve dış kenarından 0.6 boşluk + 1.0 duvar + 0.8 FPC kıvrımı
kamY  = podY1 - 1 - kamG/2;
ledY  = podY0 + 1 + 1.6;                  // gizlilik ışığı penceresi ekseni (lensin altında)
ledX  = kamX;
blokX0 = zk + 0.6;  blokX1 = kamX + kamG/2 + 1.0;
blokL  = kamFw + KAM[3] + 1.6;            // ön bloğun derinliği (arkada FPC kıvrımı için 1.6)

module kapsul_rel(){
  difference(){
    intersection(){
      hull(){
        // ön blok (önü 0.8 pahlı)
        translate([0,0,kamZf]) linear_extrude(0.01) offset(delta=-0.8) rrect(blokX0, podY0, blokX1, podY1, 2.5, 2.5);
        translate([0,0,kamZf+0.8]) linear_extrude(blokL-0.8) rrect(blokX0, podY0, blokX1, podY1, 2.5, 2.5);
        // sapa oturan yüz: arkaya doğru incelip sapın dış yüzünde biter
        T2R() translate([2.5, podY0, -1.0]) cube([1, podY1-podY0, 1.0]);
        T2R() translate([24, 8, -0.6]) cube([1.5, 7, 0.6]);
      }
      T2R() translate([-50, -10, -50]) cube([100, 50, 50]);       // z_sap <= 0 : sapın dışı
    }
    // çerçeve ve menteşe için boşluk (açıkken ve katlarken)
    translate([-20, -10, -30]) cube([20 + zk + 0.6, 50, 31]);       // X < zk+0.6, Z < 1
    translate([0, -10, 0]) rotate([-90,0,0]) cylinder(r=kR+0.7, h=50);
    // iç boşluk: kamera cebi + FPC'nin sapa indiği yarık
    hull(){
      translate([kamX-kamG/2-0.8, podY0+1, kamZf+kamFw]) cube([kamG+0.8, podY1-podY0-2, KAM[3]+0.6]);
      T2R() translate([fpcX0, podY0+1.2, -2.6]) cube([fpcX1-fpcX0, podY1-podY0-2.4, 2.7]);
    }
    // lens deliği (önde 0.6 pah)
    translate([kamX, kamY, kamZf-1]) cylinder(d=KAM[1]+0.3, h=kamFw+1.02, $fn=48);
    translate([kamX, kamY, kamZf-0.01]) cylinder(d1=KAM[1]+1.5, d2=KAM[1]+0.3, h=0.6, $fn=48);
    // gizlilik ışığı penceresi
    if (isikTip=="lif") {     // 1 mm ışık lifi: önde yüzeyle aynı, arkada huni
      translate([ledX, ledY, kamZf-1]) cylinder(d=isikD+0.2, h=kamFw+1.02, $fn=24);
      translate([ledX, ledY, kamZf+kamFw-0.01]) cylinder(d1=isikD+0.2, d2=isikD+1.6, h=0.8, $fn=24);
      translate([ledX, ledY, kamZf-0.01]) cylinder(d1=isikD+0.8, d2=isikD+0.2, h=0.3, $fn=24);
    } else {                  // 3 mm LED (GPIO4'e paralel, ayrı kablolu)
      translate([ledX, ledY, kamZf-1]) cylinder(d=2.0, h=3, $fn=24);
      translate([ledX, ledY, kamZf+0.8]) cylinder(d=3.2, h=blokL, $fn=24);
    }
    // vida pilot delikleri (M2 sac vidası)
    for (y = vidaY) T2R() translate([vidaX, y, -6.6]) cylinder(d=1.6, h=6.7, $fn=16);
  }
  // kamera ile LED arasındaki ayraç (kamera aşağı kaymasın)
  translate([kamX-kamG/2-0.8, ledY+1.7, kamZf+kamFw]) cube([kamG+0.8, kamY-kamG/2-ledY-1.7, KAM[3]*0.6]);
}
module kapsul(){ R2T() kapsul_rel(); }

// kamera modülü (temsili) ve FPC yolu
module kamera_rel(){
  color("#111827") translate([kamX-KAM[0]/2, kamY-KAM[0]/2, kamZf+kamFw+KAM[3]-1.0]) cube([KAM[0], KAM[0], 1.0]);
  color("#1f2937") translate([kamX-4, kamY-4, kamZf+kamFw]) cube([8, 8, KAM[3]-1.0]);
  color("#0ea5e9") translate([kamX, kamY, kamZf]) cylinder(d=KAM[1], h=kamFw, $fn=40);
  if (isikTip!="lif") color("#ef4444") translate([ledX, ledY, kamZf+0.85]) { cylinder(d=3, h=4.4, $fn=24); translate([0,0,-0.01]) cylinder(d=1.9, h=0.6); }
}
fpcW = 8; fpcT = 0.3;     // kamera ucundaki FPC eni (soket ucu ~12 mm; yarık 14 mm)
module fpc_rel(){   // kartın iç kenarından çıkar, geriye kıvrılır, yarığa iner
  y0 = kamY - fpcW/2 + 0.5;
  zb = kamZf+kamFw+KAM[3];
  hull(){ translate([kamX-KAM[0]/2-0.6, y0, zb-1.0]) cube([0.6, fpcW-1, 0.3]); translate([kamX-KAM[0]/2-0.8, y0, zb-0.6]) cube([fpcT, fpcW-1, 1.0]); }
  hull(){ translate([kamX-KAM[0]/2-0.8, y0, zb-0.6]) cube([fpcT, fpcW-1, 0.5]);
          T2R() translate([fpcX0+0.3, (podY0+podY1)/2-fpcW/2+0.5, -1.9]) cube([0.5, fpcW-1, fpcT]); }
}
module fpc_sap(){   // sap içinde: yarıktan ESP32-CAM soketine (fazlası boyunda Z katlanır, çizilmedi)
  y0 = (podY0+podY1)/2 - fpcW/2 + 0.5;  ys = (espY0+espY1)/2 - fpcW/2 + 0.5;
  hull(){ translate([fpcX0+0.3, y0, -1.9]) cube([0.5, fpcW-1, fpcT]); translate([fpcX0+0.4, y0, wall+1.2]) cube([fpcT, fpcW-1, 0.1]); }
  hull(){ translate([fpcX0+0.4, y0, wall+1.2]) cube([fpcT, fpcW-1, 0.1]); translate([fpcX0+3, y0, espZ0+espPcb+0.9]) cube([0.3, fpcW-1, fpcT]); }
  hull(){ translate([fpcX0+3, y0, espZ0+espPcb+0.9]) cube([0.3, fpcW-1, fpcT]); translate([espX0+0.3, ys, espZ0+espPcb+0.4]) cube([0.5, fpcW-1, fpcT]); }
}

module isik_lifi(){   // kapsül penceresinden flaş LED'in üstüne (temsili, Ø isikD)
  zf = espZ0+espPcb+flasH+isikD/2;  ys = podY0+2.2;
  module n(p) translate(p) sphere(d=isikD, $fn=8);
  hull(){ R2T() n([ledX, ledY, kamZf+kamFw+0.9]); n([fpcX0+0.9, ys, -0.6]); }
  hull(){ n([fpcX0+0.9, ys, -0.6]); n([fpcX0+0.9, ys, wall+2.5]); }
  hull(){ n([fpcX0+0.9, ys, wall+2.5]); n([fpcX0+6, ys-2, zf+0.6]); }
  hull(){ n([fpcX0+6, ys-2, zf+0.6]); n([flas[0]-3, flas[1], zf]); }
  hull(){ n([flas[0]-3, flas[1], zf]); n([flas[0]+0.6, flas[1], zf]); }
}
// ---------- sağ sap parçalarının temsili ----------
module esp_cam(){
  color("#2563eb") translate([espX0+12, espY0+6, wall+tasT]) cube([15, 14.5, espSD]);                 // SD yuvası
  color("#111827") translate([espX0, espY0, espZ0]) cube([esp[0], esp[1], espPcb]);                     // kart
  color("#9ca3af") translate([espX0+6, espY0+1.5, espZ0+espPcb]) cube([esp[0]-6.5, esp[1]-3, espUst]); // ESP32-S modülü
  color("#f5f5f4") translate([espX0+0.8, espY0+6.5, espZ0+espPcb]) cube([4, 14, 1.2]);                 // kamera soketi
  color("#fef9c3") translate([flas[0]-1, flas[1]-1, espZ0+espPcb]) cube([2, 2, flasH]);               // flaş LED (GPIO4)
  color("#fde047") for (y=[espY0+1.27, espY1-1.27]) for (i=[0:7]) translate([espX0+3+i*2.54, y, wall-0.01]) cylinder(d=0.9, h=espSD+tasT+0.02, $fn=8); // pinler
}
module comps_R(){
  color("#15803d") translate([0,0,wall]) linear_extrude(tasT) difference(){ tas2d(); for (p=tasDelik) translate(p) circle(d=2.2); }
  esp_cam();
  color("#7c3aed") translate([pamX0, espY1-pam[1], wall+tasT]) cube(pam);
  color("#fbbf24") for (i=[0:4]) translate([progX+i*2.54, progY, wall+tasT-0.01]) difference(){ cylinder(d=1.8, h=0.05, $fn=16); cylinder(d=1.0, h=1, $fn=12); } // programlama başlığı delikleri
  color("#1e3a8a") translate([micC[0], micC[1], wall]) cylinder(d=micD, h=micT);
  color("#dc2626") translate([ttpX0, ttpC[1]-ttp[1]/2, wall]) cube(ttp);
  color("#9ca3af") translate([spkX0, spkC[1]-spk[1]/2, T-lidT-spk[2]]) cube(spk);
}

// ---------- sol sap parçalarının temsili ----------
module comps_L(){
  color("#a3a3a3") translate([cx0+0.3, H/2-bat[1]/2, wall]) cube(bat);
  color("#2563eb") translate([cx0+cavLen-tp[0], tpY-tp[1]/2, wall]) cube(tp);
  color("#e5e7eb") translate([cx0+cavLen-7.5, tpY-4.5, wall+1]) cube([7.5, 9, 3.2]);
  color("#f59e0b") translate([8, H-wall-3.5, wall+2.5]) cube([7, 3.5, 2.2]);
}
module sag_tum(){ color("#34373d") temple_R2(); color("#3a3a3e") lid_R2(); comps_R(); fpc_sap(); if (isikTip=="lif") color("#f472b6") isik_lifi();
  color("#34373d") kapsul(); R2T(){ kamera_rel(); color("#f59e0b") fpc_rel(); } }

// sapın menteşe etrafında katlanması (0 = açık); çerçeve koordinatlarında
module katla(a){ translate([xh, topY-H, zh]) rotate([0, -a, 0]) translate([-xh, -(topY-H), -zh]) children(); }

// =====================================================================
if (part=="montaj") rotate([90,0,0]) {
  color("#34373d") frame();
  place_R() sag_tum();
  mirror([1,0,0]) place_R(){ color("#34373d") temple("L"); color("#3a3a3e") lid("L"); comps_L();
    color("#ff5a3c") translate([logoX, H/2, 0.1]) translate([dotOff[0], dotOff[1], -0.01]) cylinder(r=dotR-0.05, h=0.8); }
}
if (part=="acik_sag"){   // kapağı açık sağ sap (içi görünsün)
  color("#34373d") temple_R2(); comps_R(); fpc_sap(); if (isikTip=="lif") color("#f472b6") isik_lifi();
  color("#34373d") kapsul(); R2T(){ kamera_rel(); color("#f59e0b") fpc_rel(); }
  translate([0,-36,T]) mirror([0,0,1]) color("#3a3a3e") lid_R2();
}
if (part=="gorus") rotate([90,0,0]) {   // montaj + kameranın görüş konisi (yarı saydam): çerçeve konide değil
  color("#34373d") frame();
  place_R() sag_tum();
  mirror([1,0,0]) place_R(){ color("#34373d") temple("L"); color("#3a3a3e") lid("L"); }
  // koni: lens merkezinden öne; yatay yarı açı gorusA/2 (sapın 6° açısından bağımsız, çerçeveye dik)
  translate([xh, topY-H, zh]) translate([kamX, kamY, kamZf]) rotate([180,0,0])
    color([1, 0.85, 0.2, 0.35]) cylinder(r1=0.5, r2=30*tan(gorusA/2), h=30, $fn=64);
}
gorusA = kamTip;
if (part=="acik_sol"){
  color("#34373d") temple("L"); comps_L();
  translate([0,-30,T]) mirror([0,0,1]) color("#3a3a3e") lid("L");
}
if (part=="cerceve")   frame();
if (part=="sag_sap")   temple_R2();
if (part=="sag_kapak") translate([0,0,T]) mirror([0,0,1]) lid_R2();
if (part=="kamera_kapsul") translate([0,0,-kamZf]) kapsul_rel();   // lens yüzü tablaya
if (part=="sol_sap")   mirror([1,0,0]) temple("L");          // sol sap sağın ayna görüntüsü
if (part=="sol_kapak") mirror([1,0,0]) translate([0,0,T]) mirror([0,0,1]) lid("L");
if (part=="remi_nokta") cylinder(r=dotR-0.05, h=0.8, $fn=32);   // kırmızı filamentle bas
if (part=="cam")       cam2d();                                  // 2D → cam.svg (lazer kesim)
if (part=="pcb_sinir") difference(){ tas2d(); for (p=tasDelik) translate(p) circle(d=2.2); }  // 2D, sap koordinatı

// ---------- çakışma kontrolleri: boş çıktı = çakışma yok (kontrol.sh) ----------
module tum_R_kati(){ temple_R2(); lid_R2(); kapsul(); }
if (part=="k_esp_sap")     intersection(){ esp_cam_govde(); union(){ temple_R2(); lid_R2(); } }
if (part=="k_tas_sap")     intersection(){ translate([0,0,wall]) linear_extrude(tasT) difference(){ tas2d(); for (p=tasDelik) translate(p) circle(d=2.2); } union(){ temple_R2(); lid_R2(); } }
if (part=="k_parca_sap")   intersection(){ parcalar_R(); union(){ temple_R2(); lid_R2(); } }
if (part=="k_parca_parca") { for (i=[0:4], j=[0:4]) if (i<j) intersection(){ parca_R(i); parca_R(j); } }
if (part=="k_kapak_sap")   intersection(){ temple_R2(); lid_R2(); }
if (part=="k_kapsul_sap")  intersection(){ kapsul(); union(){ temple_R2(); lid_R2(); } }
if (part=="k_kamera")      intersection(){ R2T() kamera_rel(); union(){ kapsul(); temple_R2(); } }
if (part=="k_fpc")         intersection(){ union(){ fpc_sap(); R2T() fpc_rel(); } union(){ kapsul(); temple_R2(); lid_R2(); esp_cam_govde(); translate([0,0,wall]) linear_extrude(tasT) tas2d(); } }
if (part=="k_lif")         intersection(){ isik_lifi(); union(){ kapsul(); temple_R2(); lid_R2(); esp_cam_govde(); translate([0,0,wall]) linear_extrude(tasT) tas2d(); } }
if (part=="k_cerceve_sag") intersection(){ frame(); place_R() tum_R_kati(); }
if (part=="k_katla")       intersection(){ frame(); katla(kat) place_R() kapsul(); }
if (part=="k_katla_sap")   intersection(){ frame(); katla(kat) place_R() temple_R2(); }   // v1 menteşesi: iç durdurucu sapı tutar (bkz. README)
if (part=="k_cam")         intersection(){ frame(); translate([0,0,camOn+0.1]) linear_extrude(camKal) cam2d(); }
kat = 0;
module esp_cam_govde(){   // pinsiz (pinler taşıyıcıdan geçer)
  translate([espX0+12, espY0+6, wall+tasT]) cube([15, 14.5, espSD]);
  translate([espX0, espY0, espZ0]) cube([esp[0], esp[1], espPcb]);
  translate([espX0+6, espY0+1.5, espZ0+espPcb]) cube([esp[0]-6.5, esp[1]-3, espUst]);
  translate([espX0+0.8, espY0+6.5, espZ0+espPcb]) cube([4, 14, 1.2]);
}
module parca_R(i){
  if (i==0) union(){ esp_cam_govde(); translate([0,0,wall]) linear_extrude(tasT) tas2d(); }
  if (i==1) translate([pamX0, espY1-pam[1], wall+tasT]) cube(pam);
  if (i==2) translate([micC[0], micC[1], wall]) cylinder(d=micD, h=micT);
  if (i==3) translate([ttpX0, ttpC[1]-ttp[1]/2, wall]) cube(ttp);
  if (i==4) translate([spkX0, spkC[1]-spk[1]/2, T-lidT-spk[2]]) cube(spk);
}
module parcalar_R(){ for (i=[1:4]) parca_R(i); }
