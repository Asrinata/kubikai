// =====================================================================
//  Remi Gözlük – 3D baskı çerçeve ve saplar (v3: normal ince saplar, katlanan menteşe)
//  Çerçeve (varsayılan, stil=0): cam biçimi CC0 "LowPoly Glasses Pack" (OpenGameArt) glasses10 modelinden;
//    ekartman 50 mm, köprü 18 mm (parametrik). Eski 30 varyant (stil=1..30) da duruyor.
//  Sağ uç köşe: öne bakan kamera lensi (~8 mm) ve 3 mm kamera uyarı LED'i için yer (arkada cep).
//  Saplar: normal ince sap (elektroniksiz), sol sapta "remı" logosu. Elektronikli sağ sap kart kesinleşince.
//  Camlar çerçevedeki kanala (yuvaya) geçer, cam ölçüsü parametre (cam*). cam.svg = lazer kesim.
//  Menteşe: 3 boğumlu (çerçevede alt+üst, sapta orta), pim 1.75 mm filament; dış yanakta açılma durdurucu,
//  sap içe 90°'ye kadar katlanır.
//
//  openscad -D 'part="cerceve"' -o cerceve.stl gozluk.scad
//  part: "montaj", "katli", "cerceve", "sag_sap", "sol_sap", "remi_nokta", "cam" (2D/SVG), kontroller "k_..."
// =====================================================================

part = "montaj";
$fn  = 40;
clr  = 0.2;          // baskı toleransı

// ---------- ana ölçüler ----------
ekartman = 50;       // cam genişliği (A ölçüsü)
kopru    = 18;       // köprü (camlar arası, DBL)
sapBoy   = 145;      // sap boyu (menteşe pimi → uç, eğri boyunca yaklaşık)
rimN     = 4;        // çerçeve kenar kalınlığı (önden)
endW     = 4.4;       // cam kenarından sonra uç parça (menteşe tarafı) genişliği
Fd       = 5.5;      // çerçeve derinliği (önden arkaya)
splay    = 6;        // sapların dışa açılma açısı

// glasses10.001 camı (OpenGameArt "LowPoly Glasses Pack", CC0), Chaikin ile yumuşatıldı; genişlik 1, +x dış taraf
CC0_ORAN = 0.6620;
CC0_CAM = [[-0.4843,0.1642], [-0.4754,0.1798], [-0.4664,0.1932], [-0.4575,0.2044], [-0.4485,0.2134], [-0.4390,0.2206], [-0.4273,0.2275], [-0.4133,0.2341], [-0.3971,0.2404], [-0.3792,0.2463], [-0.3613,0.2520], [-0.3434,0.2573], [-0.3255,0.2624], [-0.3076,0.2671], [-0.2897,0.2715], [-0.2718,0.2754], [-0.2539,0.2789], [-0.2348,0.2823], [-0.2113,0.2865], [-0.1834,0.2914], [-0.1509,0.2970], [-0.1151,0.3031], [-0.0793,0.3088], [-0.0435,0.3142], [-0.0077,0.3190], [0.0281,0.3234], [0.0639,0.3268], [0.0997,0.3291], [0.1355,0.3306], [0.1713,0.3310], [0.2071,0.3305], [0.2429,0.3289], [0.2787,0.3264], [0.3130,0.3233], [0.3414,0.3205], [0.3638,0.3179], [0.3802,0.3158], [0.3922,0.3132], [0.4041,0.3083], [0.4161,0.3010], [0.4281,0.2913], [0.4397,0.2796], [0.4497,0.2672], [0.4582,0.2539], [0.4651,0.2398], [0.4708,0.2246], [0.4766,0.2076], [0.4823,0.1887], [0.4881,0.1681], [0.4934,0.1438], [0.4972,0.1108], [0.4994,0.0690], [0.5000,0.0185], [0.4991,-0.0362], [0.4969,-0.0812], [0.4935,-0.1165], [0.4887,-0.1420], [0.4829,-0.1597], [0.4772,-0.1752], [0.4715,-0.1884], [0.4657,-0.1994], [0.4596,-0.2085], [0.4520,-0.2170], [0.4429,-0.2249], [0.4323,-0.2322], [0.4206,-0.2390], [0.4089,-0.2454], [0.3973,-0.2514], [0.3856,-0.2570], [0.3724,-0.2625], [0.3531,-0.2688], [0.3279,-0.2760], [0.2966,-0.2841], [0.2608,-0.2925], [0.2250,-0.2999], [0.1892,-0.3062], [0.1534,-0.3114], [0.1176,-0.3158], [0.0818,-0.3196], [0.0460,-0.3230], [0.0102,-0.3258], [-0.0256,-0.3282], [-0.0614,-0.3298], [-0.0972,-0.3307], [-0.1330,-0.3310], [-0.1677,-0.3307], [-0.1979,-0.3304], [-0.2237,-0.3299], [-0.2449,-0.3294], [-0.2628,-0.3284], [-0.2807,-0.3256], [-0.2986,-0.3211], [-0.3165,-0.3148], [-0.3344,-0.3062], [-0.3523,-0.2937], [-0.3702,-0.2772], [-0.3881,-0.2567], [-0.4055,-0.2337], [-0.4206,-0.2119], [-0.4334,-0.1914], [-0.4441,-0.1721], [-0.4530,-0.1526], [-0.4620,-0.1285], [-0.4709,-0.0997], [-0.4799,-0.0663], [-0.4883,-0.0298], [-0.4944,0.0049], [-0.4983,0.0378], [-0.5000,0.0690], [-0.4994,0.0979], [-0.4966,0.1234], [-0.4916,0.1455]];

// ---------- cam (gözlük camı) yuvası ----------
camKal   = 2.0;    // cam kalınlığı (prototip: 2 mm pleksi; optikçi organik cam genelde 1.8-2.2)
camKanal = 0.8;    // kanal derinliği: camın açıklık kenarından çerçeveye girdiği pay
camPay   = 0.15;   // cam kesim payı (cam, kanal dibinden bu kadar küçük kesilir)
camOn    = 1.2;    // ön dudak kalınlığı (camın önündeki çerçeve)
camArka  = 0.35;   // arka dudak: camı tutan çıkıntı (büyütürsen sıkı, küçültürsen kolay takılır)

// ---------- menteşe ----------
Ts   = 4.6;          // sap kalınlığı (menteşede)
Hs   = 10.5;         // menteşe / sap ön yüksekliği
zk   = Ts/2;  kR = zk;     // pim ekseni sapın ortasında; boğum yarıçapı
kBos = 0.4;          // boğum çevresi boşluk
yanakT = 1.2;  yanakL = 6;  yanakBos = 0.15;   // dış yanak (açılma durdurucu)
pinD = 1.95;  pinDf = 2.0;   // pim deliği (sap: serbest döner / çerçeve: ezilen kaburgalı)
pinSik = 1.6;                // çerçeve deliğindeki 3 kaburganın iç çapı: 1.75 filament sıkı geçer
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

// ---------- kamera köşesi (sağ uç parça, öne bakar) ----------
kamD    = 8.0;       // lens deliği (lens çapı ~8)
kamOnK  = 1.0;       // lensin önündeki duvar (lens bu delikten öne çıkar)
kamCep  = 9.0;       // arkadaki modül cebi (kare kenar)
ledD    = 3.0;       // uyarı LED'i (3 mm delikli)
kutuD   = 3.2;       // çerçeve arkasındaki kamera/LED kutusunun derinliği
kamAc   = true;      // false: kamera deliği yok (düz çerçeve)

// ---------- çerçeve stilleri ----------
// stil 0: Remi (CC0 kaynaklı, varsayılan) · 1-30: eski varyantlar (stiller.jpg, stiller_aile.jpg)
stil = 0;
//        lensW lensH bridge rim  ty   browH  (ty: kaş üstü - cam üstü, browH: kaş bandı)
STILLER = [["Remi (CC0)", ekartman, ekartman*CC0_ORAN, kopru, rimN, rimN, 0],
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
cift = stil==3 || stil==6 || stil==7;
lensW = SS[1]; lensH = SS[2]; bridge = SS[3]; rim = SS[4]; browH = SS[6];
aile = stil > 10;
rimAlt = aile ? SS[12] : (stil==2 ? 2.2 : rim);
kalk   = aile ? SS[13] : 0;
kopruY = aile ? SS[14] : 7;
lensCX = bridge/2 + lensW/2;
topY = lensH/2 + SS[5];
endEk = !kamAc ? 0 : stil==10 ? 2 : (stil==9 || stil==12 || stil==15 || stil==20) ? 1 : 0;  // camı köşeye uzanan eski varyantlarda kamera cebine yer
xEnd = lensCX + lensW/2 + rim + endW + endEk;   // sapın dış yüzü (açıkken) bu x'te
xh   = xEnd - zk;                         // pim ekseni
zh   = Fd + kR + kBos;                    // pim ekseni çerçeve arkasından bu kadar geride
// kamera / LED / menteşe yükseklikleri (üstten aşağı)
kamX = xEnd + yanakT + yanakBos - 1.0 - kamD/2;
kamY = topY - 1.2 - kamD/2;
ledX = kamX;
ledY = kamY - kamD/2 - 1.0 - ledD/2;
kutuY0 = ledY - ledD/2 - 1.0;            // kutunun altı
hy   = kutuY0 - 0.4 - Hs/2;              // menteşe merkezi (y)

// =====================================================================
module rrect(x0,y0,x1,y1,rb,rt){
  hull(){
    translate([x0+rb,y0+rb]) circle(rb);  translate([x1-rb,y0+rb]) circle(rb);
    translate([x0+rt,y1-rt]) circle(rt);  translate([x1-rt,y1-rt]) circle(rt);
  }
}
// kenarları yuvarlatılmış ekstrüzyon
module rslab(h, rb=0, rt=0, n=4){
  if (rb>0) for(i=[0:n-1]){ z0=rb*i/n; z1=rb*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,z0]) linear_extrude(z1-z0+0.01) offset(delta=-(rb-sqrt(rb*rb-(rb-zm)*(rb-zm)))) children(); }
  translate([0,0,rb]) linear_extrude(h-rb-rt) children();
  if (rt>0) for(i=[0:n-1]){ z0=rt*i/n; z1=rt*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,h-rt+z0-0.01]) linear_extrude(z1-z0+0.01) offset(delta=-(rt-sqrt(rt*rt-zm*zm))) children(); }
}

// ---------- logo: Remi ("remı" + kırmızı nokta), sol sapın dış yüzünde ----------
logoX = 34; logoS = 6;                 // logonun sap üstündeki yeri / yazı boyu
logoFont = "Caladea";                  // bilgisayarında Georgia varsa "Georgia" yap
dotR = 2.6/22*logoS; dotOff = [19.3/22*logoS, 14.8/22*logoS - 0.35*logoS];
module logo_yazi(){ translate([0,-0.35*logoS]) text("remı", size=logoS*0.72, font=logoFont, halign="center", valign="baseline"); }
module logo_nokta(g=0){ translate(dotOff) circle(dotR+g, $fn=32); }

// =====================================================================
//  ÇERÇEVE (önden bakış: x sağa = takanın SAĞI +x, y yukarı, z arkaya; z=0 ön yüz, tablaya gelir)
// =====================================================================
module lens1(){   // +x = dış taraf
  w=lensW/2; h=lensH/2;
  if (stil==0) scale([lensW, lensW]) polygon(CC0_CAM);       // CC0 kaynaklı normal dikdörtgen cam
  else if (aile) hull(){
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
// uç parça (menteşe tarafı), s = +1 sağ / -1 sol
module uc2d(){ for (s=[-1,1]) mirror([s<0?1:0,0]) rrect(lensCX + lensW/2 - 3, hy - Hs/2 - 1.2, xEnd + yanakT + yanakBos, topY, 2, 2); }
module frame2d(){
  kas = [-xEnd, topY-browH, xEnd, topY];
  if (stil==0) offset(r=-2) offset(r=2) union(){
    lens2d(rim);
    hull(){ for (s=[-1,1]) translate([s*(bridge/2+2), lensH/2-4.5]) circle(2.6);   // köprü: hafif kemerli bant
            translate([0, lensH/2-3.2]) circle(2.4); }
    uc2d();
  }
  else if (cift) {
    offset(r=-2.5) offset(r=2.5) union(){ lens2d(rim); translate([-5, 0]) square([10, topY-browH+1]); uc2d(); }
    rrect(kas[0], kas[1], kas[2], kas[3], 2.4, 2.4);
    translate([-3, topY-browH-4]) square([6, 5]);
  } else
  offset(r=-2.5) offset(r=2.5) union(){
    if (rimAlt < rim) { lens2d(rimAlt); intersection(){ lens2d(rim); translate([-300,-3]) square([600,300]); } }
    else lens2d(rim);
    if (stil==5 || kalk > 0) for (s=[-1,1]) hull(){
      translate([0, kas[1]]) square([0.1, browH]);
      translate([s*(xEnd-5), topY+(stil==5 ? 3 : kalk)-(stil==5 ? 0 : 5)]) circle(5);
      translate([s*(xEnd-3), kas[1]+3]) circle(3);
    } else rrect(kas[0], kas[1], kas[2], kas[3], 3, 3);
    translate([-6, kopruY]) square([12, aile ? min(lensH/2, topY-1.5-kopruY) : lensH/2]);
    uc2d();
    if (stil==5) for (s=[-1,1]) hull(){ translate([s*(xEnd-4), topY+3]) circle(5); translate([s*(lensCX+lensW/2-6), topY-10]) circle(6); }
  }
}

// ---------- cam yuvası ----------
module cam_yuvasi(){
  z1 = camOn + camKal + 0.2;
  translate([0,0,camOn]) linear_extrude(camKal+0.2) lens2d(camKanal);            // kanal
  n = 4;                                                                         // arkadan geçme pahı
  for (i=[0:n-1]) translate([0,0,z1 + (Fd-z1)*i/n - 0.005])
    linear_extrude((Fd-z1)/n + 0.01) lens2d(camArka + (camKanal-camArka)*i/(n-1));
  translate([0,0,Fd-0.01]) linear_extrude(20) lens2d(camKanal);                  // arkası (burun pedleri dahil) açık
}
module cam2d(){ lens2d(camKanal - camPay); }   // kesilecek camlar (önden bakış, ikisi yerinde)

// ---------- kamera köşesi ----------
module kamera_kutu(){   // çerçeve arkasına eklenen kutu
  translate([0,0,Fd-0.01]) linear_extrude(kutuD+0.01)
    rrect(kamX - kamCep/2 - 1.2, kutuY0, xEnd + yanakT + yanakBos, topY - 0.6, 1.5, 1.5);
}
module kamera_bosluk(){
  translate([kamX, kamY, -1]) cylinder(d=kamD+0.3, h=kamOnK+1.01, $fn=48);                 // lens deliği
  translate([kamX, kamY, -0.01]) cylinder(d1=kamD+1.3, d2=kamD+0.3, h=0.5, $fn=48);          // ön pah
  translate([kamX-kamCep/2, kamY-kamCep/2, kamOnK]) cube([kamCep, kamCep, Fd+kutuD]);        // modül cebi (arkadan)
  translate([ledX, ledY, -1]) cylinder(d=ledD+0.15, h=1+4.4, $fn=32);                       // LED kubbesi önde görünür
  translate([ledX, ledY, 4.4]) cylinder(d=ledD+1.0, h=Fd+kutuD, $fn=32);                    // LED flanşı + bacaklar
}

// ---------- menteşe: çerçeve tarafı (sap koordinatlarında: x sap boyunca, y yukarı (0 = menteşe ortası), z dış yüzden içe) ----------
module lug_local(){
  L = kR + kBos + 1.5;
  difference(){
    union(){
      for (u=[0,1]) { y0 = u==0 ? -Hs/2 : Hs/6+0.15;  h = Hs/3-0.15;
        translate([0,y0,zk]) rotate([-90,0,0]) cylinder(r=kR, h=h);
        translate([-L, y0, -yanakBos-yanakT]) cube([L, h, zk+yanakBos+yanakT]);   // dış yarı blok
      }
      // dış yanak: açılma durdurucu, sapın dış yüzünü örter
      hull(){
        translate([-L, -Hs/2, -yanakBos-yanakT]) cube([0.1, Hs, yanakT]);
        translate([yanakL-1.5, 0, -yanakBos-yanakT]) scale([1.5, Hs/2, 1]) cylinder(r=1, h=yanakT, $fn=32);
      }
    }
    translate([0,-Hs/2-0.01,zk]) rotate([-90,0,0]) pim_delik(pinDf, Hs+0.02, pinSik);
  }
}
module place_R(){ translate([xh, hy, zh]) rotate([0, splay-90, 0]) translate([0,0,-zk]) children(); }
module place_L(){ mirror([1,0,0]) place_R() children(); }
// sapı menteşe ekseninde içe katla (a derece; negatif = dışa)
module katla(a){ translate([xh, hy, zh]) rotate([0, -a, 0]) translate([-xh, -hy, -zh]) children(); }

module frame(){
  difference(){
    union(){
      rslab(Fd, 1.6, 0.8) frame2d();
      nosepads();
      for (m=[0,1]) mirror([m,0,0]) intersection(){ place_R() lug_local(); translate([-200,-200,0]) cube([400,400,100]); }
      if (kamAc) kamera_kutu();
    }
    translate([0,0,-1]) linear_extrude(Fd+2) lens2d(0);            // görünen açıklık
    cam_yuvasi();                                                   // kanal + arkadan geçme pahı
    if (kamAc) kamera_bosluk();
  }
}

// =====================================================================
//  SAP (normal, ince, elektroniksiz). Sap koordinatı: x pimden uca, y yukarı (0 = menteşe ortası),
//  z dış yüzden (0, tablaya gelir) içe. Sol sap sağın aynasıdır; logo sol sapta.
// =====================================================================
u_ = sapBoy - 145;
//        x        y     yarı yükseklik  kalınlık
SAP = [[2,        0,    Hs/2,  Ts ],
       [28,       1.0,  4.5,   4.4],
       [60,       1.6,  3.9,   4.1],
       [95+u_,    1.8,  3.4,   3.9],
       [105+u_,   0.6,  3.2,   3.8],
       [113+u_,  -3.8,  3.0,   3.7],
       [119+u_, -10.5,  2.9,   3.6],
       [123+u_, -18,    2.8,   3.5],
       [125.5+u_,-28,   2.8,   3.5]];
module cubuk(p){ c = 0.6;   // pahlı yuvarlak kesit
  translate([p[0], p[1], 0]) hull(){ cylinder(r=p[2]-c, h=p[3], $fn=36); translate([0,0,c]) cylinder(r=p[2], h=p[3]-2*c, $fn=36); }
}
module sap_govde(){ for (i=[0:len(SAP)-2]) hull(){ cubuk(SAP[i]); cubuk(SAP[i+1]); } }
module sap(sol=false){
  difference(){
    union(){
      difference(){
        sap_govde();
        translate([-30,-30,-1]) cube([30,60,20]);                                        // pimin önü
        translate([0, -Hs/2-1, zk]) rotate([-90,0,0]) cylinder(r=kR+kBos, h=Hs/3+1.15); // alt boğum boşluğu
        translate([0, Hs/6-0.15, zk]) rotate([-90,0,0]) cylinder(r=kR+kBos, h=Hs/3+1.15); // üst boğum boşluğu
      }
      translate([0,-Hs/6+0.15,zk]) rotate([-90,0,0]) cylinder(r=kR, h=Hs/3-0.3);         // orta boğum
    }
    translate([0,-Hs/2-1,zk]) rotate([-90,0,0]) pim_delik(pinD, Hs+2);
    if (sol) translate([logoX, 1.1, -0.1]) { linear_extrude(0.6) logo_yazi(); linear_extrude(0.9) logo_nokta(0.1); }
  }
}

// =====================================================================
koyu = "#2b2d31";
module montaj_ac(aR=0, aL=0){
  color(koyu) frame();
  katla(aR) place_R() color(koyu) sap(false);
  mirror([1,0,0]) katla(aL) place_R() { color(koyu) sap(true);
    color("#ff5a3c") translate([logoX, 1.1, 0.1]) translate([dotOff[0], dotOff[1], -0.01]) cylinder(r=dotR-0.05, h=0.8); }
  if (kamAc) { color("#0ea5e9") translate([kamX, kamY, 0.2]) cylinder(d=kamD, h=kamOnK+3, $fn=40);
               color("#ef4444") translate([ledX, ledY, 0]) { sphere(d=ledD, $fn=24); cylinder(d=ledD, h=4.4, $fn=24); } }
}
if (part=="montaj") rotate([90,0,0]) montaj_ac();
if (part=="katli")  rotate([90,0,0]) montaj_ac(88, 78);
if (part=="cerceve")   frame();
if (part=="sag_sap")   sap(false);
if (part=="sol_sap")   mirror([1,0,0]) sap(true);
if (part=="remi_nokta") cylinder(r=dotR-0.05, h=0.8, $fn=32);
if (part=="cam")       cam2d();
if (part=="lens_cc0")  scale([ekartman, ekartman]) polygon(CC0_CAM);

// ---------- çakışma kontrolleri: boş çıktı = çakışma yok (kontrol.sh) ----------
kat = 0;
if (part=="k_acik")   intersection(){ frame(); place_R() sap(false); }
if (part=="k_katla")  intersection(){ frame(); katla(kat) place_R() sap(false); }
if (part=="k_cam")    intersection(){ frame(); translate([0,0,camOn+0.1]) linear_extrude(camKal) cam2d(); }
if (part=="k_kamera") intersection(){ kamera_bosluk(); translate([0,0,-1]) linear_extrude(Fd+10) lens2d(camKanal+0.6); }
if (part=="k_kutu")   intersection(){ kamera_kutu(); katla(kat) place_R() sap(false); }
