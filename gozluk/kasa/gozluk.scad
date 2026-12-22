// =====================================================================
//  Remi Gözlük – 3D baskı kasa, v4: ince görünüşlü çerçeve, içi boş kapaklı saplar, tek yuvada kamera + uyarı ışığı
//  Biçim kaynağı: yalnız cam hattı CC0 (OpenGameArt "LowPoly Glasses Pack", iPoly3D). Çerçeve, köprü, köşe ve saplar
//  bu cam hattından öteleme (offset) ve kendi çizimimizle kuruldu; hiçbir markanın gözlüğü örnek alınmadı.
//  SAĞ sap: kart + hoparlör.  SOL sap: pil.  Pil kablosu çerçevenin arkasındaki kanaldan geçer.
//  Menteşe: üstte ve altta birer kısa pim; ORTASI BOŞ, kameranın yassı kablosu dönme ekseninin hemen dışından geçer.
//
//  openscad -D 'part="cerceve"' -o cerceve.stl gozluk.scad      (hepsi: ./uret.sh)
//  Eksenler (çerçeve): x takanın sağı +, y yukarı, z arkaya; z=0 ön yüz (tablaya gelir).
//  Eksenler (sap): x pimden uca, y yukarı (0 = menteşe ortası), z dış yüzden (0, tablaya gelir) içe.
// =====================================================================
part = "montaj";
$fn  = 40;

// ---------- ELEKTRONİK (kart henüz çizilmedi: hepsi ÜST SINIR, dış hat gelince düzelt) ----------
kartB = 46;  kartH = 14.5;  kartT = 0.8;   // kart boyu / yüksekliği / kalınlığı
kartAlt = 1.4;                             // alt yüz (dışa bakan) en yüksek parça
kartUst = 3.1;                             // üst yüz (şakağa bakan) en yüksek parça: modül, USB-C (kasanın verdiği yer)
kartX0  = 6.6;                             // kartın ön kenarı, menteşe piminden
pilB = 45;  pilH = 12;  pilT = 5;          // pil (sol sap)
hopB = 15;  hopH = 11;  hopT = 3.5;        // hoparlör
hopX0 = 79;                                // hoparlörün ön kenarı
usbX = 44;  usbB = 9.4;  usbH = 3.5;       // USB-C ağzı: kartın alt kenarında, ortası / genişliği / yüksekliği
mikX = 12;  mikY = -4;  mikD = 1.2;        // mikrofon deliği (dış yüzde)
dokX = 30;  dokB = 30;  dokH = 8;  dokD = 0.2;  // kaydırmalı dokunma şeridi: ortası, boyu, yüksekliği, çukurluğu
// ---------- KAMERA (TAHMİN: elde modül yok, kumpasla ölçülecek) ----------
kamD   = 8.0;      // lens deliği                      TAHMİN
kamMod = 8.5;      // modül gövdesi (kare kenar)       TAHMİN
kamBoy = 5.5;      // modül boyu, önden arkaya         TAHMİN
fpcEn  = 8.5;      // yassı kablonun genişliği         TAHMİN (soket ucu 12.5; menteşeden geçmesi gerekmez)
fpcR   = 1.8;      // kablonun modülden menteşeye sabit bükülme yarıçapı
fpcKay = 0.8;      // kablo pim ekseninden bu kadar DIŞTA: açık ve katlı boyu eşitlenir, katlanınca buruşmaz
isikD  = 2.0;      // uyarı ışığı çubuğu (şeffaf, 2 mm)
// ---------- PİL KABLOSU KANALI ----------
kabB = 2.2;  kabT = 1.6;   // kanal genişliği / derinliği (2 damarlı, en çok 2.0 x 1.2 mm kablo)

// ---------- ana ölçüler ----------
ekartman = 50;       // cam genişliği
kopru    = 18;       // köprü (camlar arası)
sapBoy   = 145;      // sap boyu (pimden uca, eğri boyunca)
rimN     = 4;        // cam çevresindeki kenar
rimUst   = 5.6;      // camın üstündeki kenar: içinden pil kablosu kanalı geçiyor
Fd       = 5.5;      // çerçeve derinliği
Zb       = 8.3;      // uç parçaların derinliği (kamera burada)
splay    = 6;        // sapların dışa açılması
Ts = 7.5;            // sap kalınlığı
Hs = 17.5;           // sap yüksekliği (elektronik bölgesi)
dw = 1.0;            // dış ve iç yüz duvarı (dokunma için en çok 1 mm)
yw = 1.2;            // üst ve alt duvar
kapX0 = 6.4;         // kapağın başladığı yer
// ---------- cam yuvası (v3 ile aynı) ----------
camKal = 2.0; camKanal = 0.8; camPay = 0.15; camOn = 1.2; camArka = 0.35;
// ---------- menteşe ----------
zk = Ts/2;  kR = 3.0;  kBos = 0.45;        // pim ekseni sapın ortasında, boğum yarıçapı, boşluk
eg = Ts - zk + 0.4;                        // eksenin uç parça arkasından uzaklığı (katlanınca 0.4 mm boşluk)
bosY = fpcEn/2 + 0.2;                      // ortadaki kablo boşluğunun yarısı
yA = 6.65;  yB = 0.15;                     // sap boğumu bosY..yA-yB/2, çerçeve boğumu yA+yB/2..Hs/2
pinD = 1.95; pinDf = 2.0; pinSik = 1.6;    // pim: 1.75 mm filament (sapta serbest, çerçevede sıkı)

CC0_ORAN = 0.6620;
CC0_CAM = [[-0.4843,0.1642], [-0.4754,0.1798], [-0.4664,0.1932], [-0.4575,0.2044], [-0.4485,0.2134], [-0.4390,0.2206], [-0.4273,0.2275], [-0.4133,0.2341], [-0.3971,0.2404], [-0.3792,0.2463], [-0.3613,0.2520], [-0.3434,0.2573], [-0.3255,0.2624], [-0.3076,0.2671], [-0.2897,0.2715], [-0.2718,0.2754], [-0.2539,0.2789], [-0.2348,0.2823], [-0.2113,0.2865], [-0.1834,0.2914], [-0.1509,0.2970], [-0.1151,0.3031], [-0.0793,0.3088], [-0.0435,0.3142], [-0.0077,0.3190], [0.0281,0.3234], [0.0639,0.3268], [0.0997,0.3291], [0.1355,0.3306], [0.1713,0.3310], [0.2071,0.3305], [0.2429,0.3289], [0.2787,0.3264], [0.3130,0.3233], [0.3414,0.3205], [0.3638,0.3179], [0.3802,0.3158], [0.3922,0.3132], [0.4041,0.3083], [0.4161,0.3010], [0.4281,0.2913], [0.4397,0.2796], [0.4497,0.2672], [0.4582,0.2539], [0.4651,0.2398], [0.4708,0.2246], [0.4766,0.2076], [0.4823,0.1887], [0.4881,0.1681], [0.4934,0.1438], [0.4972,0.1108], [0.4994,0.0690], [0.5000,0.0185], [0.4991,-0.0362], [0.4969,-0.0812], [0.4935,-0.1165], [0.4887,-0.1420], [0.4829,-0.1597], [0.4772,-0.1752], [0.4715,-0.1884], [0.4657,-0.1994], [0.4596,-0.2085], [0.4520,-0.2170], [0.4429,-0.2249], [0.4323,-0.2322], [0.4206,-0.2390], [0.4089,-0.2454], [0.3973,-0.2514], [0.3856,-0.2570], [0.3724,-0.2625], [0.3531,-0.2688], [0.3279,-0.2760], [0.2966,-0.2841], [0.2608,-0.2925], [0.2250,-0.2999], [0.1892,-0.3062], [0.1534,-0.3114], [0.1176,-0.3158], [0.0818,-0.3196], [0.0460,-0.3230], [0.0102,-0.3258], [-0.0256,-0.3282], [-0.0614,-0.3298], [-0.0972,-0.3307], [-0.1330,-0.3310], [-0.1677,-0.3307], [-0.1979,-0.3304], [-0.2237,-0.3299], [-0.2449,-0.3294], [-0.2628,-0.3284], [-0.2807,-0.3256], [-0.2986,-0.3211], [-0.3165,-0.3148], [-0.3344,-0.3062], [-0.3523,-0.2937], [-0.3702,-0.2772], [-0.3881,-0.2567], [-0.4055,-0.2337], [-0.4206,-0.2119], [-0.4334,-0.1914], [-0.4441,-0.1721], [-0.4530,-0.1526], [-0.4620,-0.1285], [-0.4709,-0.0997], [-0.4799,-0.0663], [-0.4883,-0.0298], [-0.4944,0.0049], [-0.4983,0.0378], [-0.5000,0.0690], [-0.4994,0.0979], [-0.4966,0.1234], [-0.4916,0.1455]];

// ---------- türetilen yerler ----------
lensW = ekartman; lensH = ekartman*CC0_ORAN; lensCX = kopru/2 + lensW/2;
topE = lensH/2 + rimN;                     // uç parçanın üst kenarı (v3 ile aynı)
hy   = topE - 0.4 - Hs/2;                  // menteşe ve kamera merkezi (y)
kamX = lensCX + lensW/2 + 5.7;             // kamera merkezi (x): cep, cam kanalının hemen dışında
kamY = hy;
xh   = kamX + kamMod/2 + fpcR - fpcKay;    // pim ekseni: kablo modülden çıkıp fpcR ile geriye döner
zh   = Zb + eg;
xEnd = xh + 4.2;                           // çerçevenin dış kenarı
isikX = xh + 2.0; isikY = hy;              // ışık çubuğu: kameranın dış yanında, kartın ön kenarındaki LED hizasında
zOn  = 1.2;                                // kameranın önündeki duvar
zMod = zOn + kamBoy;                       // modülün arkası
kanY = topE - 3.3;                         // kablo kanalının uç parçadaki yüksekliği

// =====================================================================
module rslab(h, rb=0, rt=0, n=4){   // kenarları yuvarlatılmış ekstrüzyon
  if (rb>0) for(i=[0:n-1]){ z0=rb*i/n; z1=rb*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,z0]) linear_extrude(z1-z0+0.01) offset(delta=-(rb-sqrt(rb*rb-(rb-zm)*(rb-zm)))) children(); }
  translate([0,0,rb]) linear_extrude(h-rb-rt) children();
  if (rt>0) for(i=[0:n-1]){ z0=rt*i/n; z1=rt*(i+1)/n; zm=(z0+z1)/2;
    translate([0,0,h-rt+z0-0.01]) linear_extrude(z1-z0+0.01) offset(delta=-(rt-sqrt(rt*rt-zm*zm))) children(); }
}
module ikiz(){ children(); mirror([1,0,0]) children(); }
module kut(x0,x1,y0,y1,z0,z1){ translate([x0,y0,z0]) cube([x1-x0,y1-y0,z1-z0]); }

// ---------- logo (sol sap, pilin arkasındaki dolu bölüm) ----------
logoX = 73; logoY = 0.3; logoS = 7; logoFont = "Caladea";
dotR = 2.6/22*logoS; dotOff = [19.3/22*logoS, 14.8/22*logoS - 0.35*logoS];
module logo_yazi(){ translate([0,-0.35*logoS]) text("remı", size=logoS*0.72, font=logoFont, halign="center", valign="baseline"); }

// =====================================================================
//  ÇERÇEVE
// =====================================================================
module lens1(){ scale([lensW, lensW]) polygon(CC0_CAM); }
module lens2d(g=0){ ikiz() translate([lensCX,0]) offset(r=g) lens1(); }
module cam2d(){ lens2d(camKanal - camPay); }   // kesilecek camlar

// Catmull-Rom eğrisi: dış hattın denetim noktalarından yumuşak çizgi
function cr(a,b,c,d,t) = 0.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t*t*t);
function egri(P,n=8) = [for (i=[0:len(P)-2]) for (k=[0:n-1])
  cr(P[max(i-1,0)], P[i], P[i+1], P[min(i+2,len(P)-1)], k/n)];
module rrect(x0,y0,x1,y1,rr){ hull() for (x=[x0+rr,x1-rr], y=[y0+rr,y1-rr]) translate([x,y]) circle(rr); }
module frame2d(){              // cam hattının ötelemesi + kemerli köprü + yuvarlak köşeli uç parçalar
  offset(r=1.5) offset(r=-1.5) offset(r=-4) offset(r=4) union(){
    lens2d(rimN);
    intersection(){ lens2d(rimUst); translate([-100,10]) square([200,60]); }
    hull(){ ikiz() translate([kopru/2+2, lensH/2-4.3]) circle(3); translate([0, lensH/2-3.4]) circle(3); }
    ikiz() rrect(lensCX+lensW/2-3, hy-Hs/2-0.6, xEnd, topE, 4);
  }
}
module pad2d(s, sh=0){ translate([-s*sh,0]) hull(){ translate([s*6.2,-4]) circle(1.4); translate([s*9.4,-14]) circle(1.4); } }
module nosepads(){
  for (s=[-1,1]) hull(){
    translate([0,0,Fd-0.5]) linear_extrude(0.5) pad2d(s, 0);
    translate([0,0,Fd+4]) linear_extrude(0.5) offset(r=-0.3) pad2d(s, 1.2);
  }
}
module uc2d(){ intersection(){ frame2d(); ikiz() translate([lensCX+lensW/2-1, hy-Hs/2-0.2]) square([40, 60]); } }  // kalın uç parça

module cam_yuvasi(){
  z1 = camOn + camKal + 0.2;
  translate([0,0,camOn]) linear_extrude(camKal+0.2) lens2d(camKanal);            // kanal
  n = 4;                                                                         // arkadan geçme pahı
  for (i=[0:n-1]) translate([0,0,z1 + (Fd-z1)*i/n - 0.005])
    linear_extrude((Fd-z1)/n + 0.01) lens2d(camArka + (camKanal-camArka)*i/(n-1));
  translate([0,0,Fd-0.01]) linear_extrude(20) lens2d(camKanal);
}

// ---------- ortak yuva: kamera ile uyarı ışığı tek damla biçimli çukurda (yalnız sağ köşe) ----------
module yuva(){ translate([0,0,-0.01]) linear_extrude(0.5) hull(){ translate([kamX,kamY]) circle(kamD/2+0.9,$fn=64); translate([isikX,isikY]) circle(isikD/2+0.7,$fn=32); } }

// ---------- kamera cebi, kablo ve ışık yolu (sağ) ----------
cep = kamMod/2 + 0.15;
module kamera_bosluk(){
  translate([kamX, kamY, -1]) cylinder(d=kamD+0.3, h=3, $fn=48);                                // lens deliği
  kut(kamX-cep, kamX+cep, kamY-cep, kamY+cep, zOn, 20);                                         // modül cebi
  kut(kamX, xh+fpcKay+0.35, hy-bosY, hy+bosY, zMod-0.6, 20);                                           // kablonun menteşeye dönüşü
  translate([isikX, isikY, -1]) cylinder(d=isikD+0.1, h=30, $fn=24);                            // ışık çubuğu
}
module kamera_kapagi(g=0){ kut(kamX-cep+g, xh-2.8-g, kamY-cep+g, kamY+cep-g, Zb-1, Zb); }       // modülü arkadan kapatan plaka
// ---------- pil kablosu kanalı: iki menteşe arasında, çerçevenin arkasında ----------
KAN = [[0,lensH/2-3.9],[6,lensH/2-3.6],[11.5,lensH/2-2.4],[16,lensH/2-0.9]];   // köprü bölümü
kanG = camKanal + 1.0;                     // kanalın iç kenarı, cam açıklığından
module kanal2d(b){ p=(kabB-b)/2; ikiz(){
  for(i=[0:len(KAN)-2]) hull() for(q=[KAN[i],KAN[i+1]]) translate(q) circle(d=b,$fn=16);
  intersection(){ difference(){ lens2d(kanG+kabB-p); lens2d(kanG+p); } translate([15.5,9]) square([41,30]); }     // camın üstünden, cam hattına koşut
  hull(){ translate([56,kanY]) circle(d=b,$fn=16); translate([xh-1.35,kanY]) circle(d=b,$fn=16); }
  hull(){ translate([xh-1.35,kanY]) circle(d=b,$fn=16); translate([xh-1.35,hy+bosY-b/2]) circle(d=b,$fn=16); } } }
module kablo_kanali(){
  translate([0,0,Fd-kabT-0.3]) linear_extrude(kabT) kanal2d(kabB);
  translate([0,0,Fd-0.6]) linear_extrude(20) kanal2d(kabB-0.5);                                 // dudak: kablo bastırınca oturur, kendiliğinden çıkmaz
  ikiz() intersection(){ translate([0,0,Fd-0.6]) linear_extrude(20) kanal2d(kabB); translate([lensCX+lensW/2-1.5,-50,0]) cube([50,100,50]); }
  mirror([1,0,0]) kut(xh-1.35-kabB/2, xh+0.6, hy-bosY, hy+bosY, Fd-kabT, 20);                     // sol: menteşe ortasına çıkış
}

// ---------- menteşe ----------
module place_R(){ translate([xh, hy, zh]) rotate([0, splay-90, 0]) translate([0,0,-zk]) children(); }
module yer_ters(){ translate([0,0,zk]) rotate([0, 90-splay, 0]) translate([-xh,-hy,-zh]) children(); }
module katla(a){ translate([xh, hy, zh]) rotate([0, -a, 0]) translate([-xh, -hy, -zh]) children(); }
module ustalt(){ children(); mirror([0,1,0]) children(); }
yCb = yA + yB/2;  ySb = yA - yB/2;         // çerçeve boğumunun içi, sap boğumunun dışı
module boyuna(y0,y1){ translate([0,y0,zk]) rotate([-90,0,0]) linear_extrude(y1-y0) children(); }
module lug_local(){
  ustalt() difference(){
    union(){
      boyuna(yCb, Hs/2) circle(kR);
      kut(-eg-1.5, 0, yCb, Hs/2, 0.3, zk+kR);
    }
    boyuna(yCb-1, Hs/2+1) difference(){ circle(d=pinDf); for(a=[0,120,240]) rotate(a) translate([pinSik/2,-0.3]) square([1,0.6]); }
    translate([0,Hs/2-0.4,zk]) rotate([-90,0,0]) cylinder(d1=pinDf-0.2, d2=pinDf+0.8, h=0.41);
  }
}
module frame(){
  difference(){
    union(){
      rslab(Fd, 1.4, 0.6) frame2d();
      translate([0,0,Fd-1]) rslab(Zb-Fd+1, 0, 0.6) uc2d();
      nosepads();
      ikiz() intersection(){ place_R() lug_local(); translate([-200,-200,Zb-1.2]) cube([400,400,100]); }
    }
    translate([0,0,-1]) linear_extrude(Fd+2) lens2d(0);
    cam_yuvasi();
    yuva();
    kamera_bosluk();
    kablo_kanali();
  }
}

// =====================================================================
//  SAPLAR (dış biçim iki sapta aynı)
// =====================================================================
u_ = sapBoy - 145;
KUY = [[95,0.6,6.9],[104+u_,0.0,5.6],[112+u_,-3.8,5.1],[118.5+u_,-10.6,4.8],[122.5+u_,-18.2,4.6],[125+u_,-26.6,4.3]];  // x, orta y, yarı yükseklik
KUYs = concat(egri(KUY,4),[KUY[len(KUY)-1]]);
kapX1 = 96;                                // kapağın ve boşluğun sonu
kuyT = 4.8;                                // kulak arkasındaki kalınlık
module sap2d(){
  polygon([[-eg-2,-Hs/2],[-eg-2,Hs/2],[54,Hs/2],[78,8.2],[95,KUY[0][1]+KUY[0][2]],[95,KUY[0][1]-KUY[0][2]],[78,-7.8],[54,-Hs/2]]);
  for (i=[0:len(KUYs)-2]) hull() for (p=[KUYs[i],KUYs[i+1]]) translate([p[0],p[1]]) circle(p[2],$fn=48);
}
module dilim(a,b){ intersection(){ sap2d(); translate([a,-60]) square([b-a,120]); } }
module dis_govde(){
  intersection(){ rslab(Ts,0.9,0.5) sap2d(); kut(-20,98,-60,60,-1,20); }
  hull(){ intersection(){ rslab(Ts,0.9,0.5) sap2d(); kut(97.9,98,-60,60,-1,20); }
          intersection(){ rslab(kuyT,0.9,0.9) sap2d(); kut(108,108.1,-9,60,-1,20); } }
  intersection(){ rslab(kuyT,0.9,0.9) sap2d(); translate([0,0,-1]) linear_extrude(20) polygon([[108,60],[108,-9],[98,-9],[98,-60],[200,-60],[200,60]]); }
}
module on_kesim(){     // çerçeveyle eklem: dış yarı çerçevenin arkasına dayanır (açılma durdurucu), çerçeve boğumlarına yer
  yer_ters() translate([-100,-100,-100]) cube([400,300,100+Zb+0.05]);
  kut(-30,0, -30,30, zk, 30);                                   // eksenin önünde iç yarı boş
  ustalt() kut(-30, kR+kBos, yCb-yB, 30, -1, 30);               // çerçeve boğumunun yeri
}
module bogum(){        // sap boğumları + pim delikleri (kör: pim kabloya giremez)
  ustalt() boyuna(bosY, ySb) circle(kR);
}
module bogum_delik(){ ustalt(){ boyuna(bosY+0.35, ySb+0.1) circle(d=pinD); boyuna(bosY-0.1, ySb) circle(d=1.1,$fn=16); } }

// iç boşluk: x0..x1; kapak düzleminin altı
module ic2d(x0,x1){ intersection(){ offset(delta=-yw) sap2d(); translate([x0,-60]) square([x1-x0,120]); } }
module bosluk(x1){
  translate([0,0,dw]) linear_extrude(20) ic2d(kapX0, x1);
  kut(-30, kapX0+0.1, -bosY, bosY, dw, 30);                     // menteşenin ortası: kablo ve ışık yolu
}
TIR_S = [[30,5],[56,5],[75,3],[94,2.4]];                        // sağ kapak tırnakları: x, boy
TIR_L = [[30,5],[53.5,3]];                                      // sol
function tir(sol) = sol ? TIR_L : TIR_S;
function kx1(sol) = sol ? 57 : kapX1;
function by1(sol) = sol ? 55.5 : kapX1-1.2;
module kapak_yeri(sol,g=0){ translate([0,0,Ts-dw-g]) linear_extrude(10) intersection(){ offset(delta=1) sap2d(); translate([kapX0-g,-60]) square([kx1(sol)-kapX0+2*g,120]); } }
module tirnak(t, sol, g=0){   // duvarın iç yüzünü izleyen tırnak (g>0: duvardaki yuva)
  for (s=[-1,1]) intersection(){
    translate([0,0,Ts-dw-1.4-g]) linear_extrude(1.4+g+0.2) difference(){ offset(delta=-yw-0.1) sap2d(); offset(delta=-yw-0.85) sap2d(); }
    kut(t[0]-t[1]/2, t[0]+t[1]/2, s>0?0:-30, s>0?30:0, 0, 20);
  }
  for (s=[-1,1]) intersection(){                              // çıkıntı
    translate([0,0,Ts-dw-1.2-g]) linear_extrude(0.6+2*g) difference(){ offset(delta=-yw+0.3+g) sap2d(); offset(delta=-yw-0.5) sap2d(); }
    kut(t[0]-t[1]/2+0.4-g, t[0]+t[1]/2-0.4+g, s>0?0:-30, s>0?30:0, 0, 20);
  }
}
module usb_delik(){ translate([usbX, -Hs/2-2, dw+0.1+kartAlt+kartT+usbH/2-0.15]) rotate([-90,0,0]) linear_extrude(5) offset(r=1.2) square([usbB-2.4, usbH-2.4], center=true); }
module izgara(){               // hoparlör: kapakta delikler + alt duvarda, kulağa bakan yarıklar
  for (i=[-2:2], j=[-1:1]) translate([hopX0+hopB/2+i*2.4, 0.4+j*2.4, Ts-dw-1]) cylinder(d=1.3, h=5, $fn=16);
  for (i=[-2:2]) kut(hopX0+hopB/2+i*2.4-0.6, hopX0+hopB/2+i*2.4+0.6, -12, -4, dw+0.3+hopT+0.2, Ts-dw-0.2);
}
module sap(sol=false){
  difference(){
    union(){
      difference(){ dis_govde(); on_kesim(); }
      bogum();
    }
    bogum_delik();
    difference(){
      bosluk(by1(sol));
      if (!sol) {                                                             // kart ayakları ve hoparlör yuvası
        for (x=[9,24,36,51]) ustalt() kut(x-1, x+1, kartH/2-0.5, 9, 0, dw+0.1+kartAlt);
        ustalt() kut(kartX0+kartB+0.3, kartX0+kartB+1.3, 5, 9, 0, dw+3);
        difference(){ kut(hopX0-1.1, hopX0+hopB+1.1, -9, 9, 0, dw+1.8); kut(hopX0-0.15, hopX0+hopB+0.15, 0.4-hopH/2-0.15, 0.4+hopH/2+0.15, 0, 9);
                      kut(hopX0-2, hopX0+0.5, -2, 2, 0, 9); }
      } else {                                                                // pil yuvası
        for (x=[14,34,50]) ustalt() kut(x-1, x+1, pilH/2+0.2, 9, 0, dw+3);
      }
    }
    kapak_yeri(sol);
    for (t=tir(sol)) tirnak(t, sol, 0.12);
    if (!sol) {
      usb_delik();
      izgara();
      translate([mikX, mikY, -1]) cylinder(d1=mikD+0.6, d2=mikD, h=dw+1.1, $fn=20);
      translate([dokX,0,-0.01]) linear_extrude(dokD) offset(r=dokH/2-0.01) square([dokB-dokH, 0.02], center=true);
    } else {
      translate([logoX, logoY, -0.01]) { linear_extrude(0.6) logo_yazi(); linear_extrude(0.9) translate(dotOff) circle(dotR+0.1,$fn=32); }
    }
  }
}
module kapak(sol=false){       // iç yüz kapağı; şakağa bakan algılama bölgesi: her yeri dw = 1 mm
  difference(){
    union(){
      intersection(){ dis_govde(); kapak_yeri(sol,-0.08); }
      for (t=tir(sol)) tirnak(t, sol);
    }
    if (!sol) { usb_delik(); izgara(); }
    kut(sol?40:65, sol?46:71, -30, sol?-8.0:-7.3, 0, 30);              // açma çentiği
  }
}

// =====================================================================
//  YERLEŞTİRİLEN PARÇALAR (zarf olarak; görsel ve çakışma kontrolü için)
// =====================================================================
kz = dw + 0.1 + kartAlt;                   // kartın dış yüzü
module kart(){
  color("#15803d") kut(kartX0, kartX0+kartB, -kartH/2, kartH/2, kz, kz+kartT);
  color("#9ca3af") kut(kartX0+0.6, kartX0+kartB-0.6, -kartH/2+0.8, kartH/2-0.8, kz-kartAlt, kz+0.01);
  color("#d1d5db") kut(kartX0+0.6, kartX0+kartB-0.6, -kartH/2+0.7, kartH/2-0.7, kz+kartT-0.01, kz+kartT+kartUst);
}
module pil(){ color("#60a5fa") kut(8, 8+pilB, -pilH/2, pilH/2, dw+0.1, dw+0.1+pilT); }
module hoparlor(){ color("#a16207") kut(hopX0, hopX0+hopB, 0.4-hopH/2, 0.4+hopH/2, dw+0.05, dw+0.05+hopT); }
module kamera(){ color("#0ea5e9") { translate([kamX,kamY,0.3]) cylinder(d=kamD,h=2,$fn=48);
  kut(kamX-kamMod/2, kamX+kamMod/2, kamY-kamMod/2, kamY+kamMod/2, zOn+0.02, zMod-0.02); } }
module isik(){ color("#ef4444") translate([isikX,isikY,0]) cylinder(d=isikD,h=6,$fn=24); }

// kameranın yassı kablosu: çerçevede sabit, menteşede serbest eğri (uzunluğu hep aynı), sapta düz
fpcSerbest = eg + 4.5 + 0.05;              // menteşedeki serbest boy
function dn(a) = [sin(splay-a), cos(splay-a)];                       // sapın yönü (x,z), a = içe katlanma
function dd(a) = [cos(splay-a), -sin(splay-a)];                      // sapın dışa bakan yönü
function bez(A,B,C,D,t) = pow(1-t,3)*A + 3*t*pow(1-t,2)*B + 3*t*t*(1-t)*C + t*t*t*D;
function egr(a,h,n=24) = let(A=[fpcKay,-eg],D=4.5*dn(a)+fpcKay*dd(a)) [for(i=[0:n]) bez(A,A+[0,h],D-h*dn(a),D,i/n)];
function boyu(P,i=0) = i>=len(P)-1 ? 0 : norm(P[i+1]-P[i]) + boyu(P,i+1);
function hbul(a,lo=0.2,hi=4.3,k=0) = k>22 ? (lo+hi)/2 : let(m=(lo+hi)/2) boyu(egr(a,m)) < fpcSerbest ? hbul(a,m,hi,k+1) : hbul(a,lo,m,k+1);
function yaricap(a,b,c) = let(u=b-a,v=c-b,w=c-a,s=abs(u[0]*v[1]-u[1]*v[0])) s<1e-6 ? 999 : norm(u)*norm(v)*norm(w)/(2*s);
function enaz(P) = min([for(i=[1:len(P)-2]) yaricap(P[i-1],P[i],P[i+1])]);
function yol(a) = concat([[fpcKay-fpcR-kamMod/2, zMod+0.15-zh],[fpcKay-fpcR, zMod+0.15-zh]],
   [for(t=[15:15:90]) [fpcKay-fpcR+fpcR*sin(t), zMod+0.15-zh+fpcR*(1-cos(t))]], egr(a,hbul(a)), [7.1*dn(a)+0.15*dd(a)]);
module fpc(a=0){ P=yol(a); color("#f59e0b") translate([xh,hy+fpcEn/2,zh]) rotate([90,0,0]) linear_extrude(fpcEn)
  for(i=[0:len(P)-2]) hull(){ translate(P[i]) circle(d=0.2,$fn=8); translate(P[i+1]) circle(d=0.2,$fn=8); } }
module pil_kablo(){ color("#dc2626") { translate([0,0,Fd-kabT-0.2]) linear_extrude(1.2) kanal2d(1.9); } }

// =====================================================================
koyu = "#2b2d31";
module sag_dolu(kap=true){ color(koyu) sap(false); if (kap) color("#3a3d42") kapak(false); }
module sol_dolu(kap=true){ color(koyu) sap(true);  if (kap) color("#3a3d42") kapak(true);
  color("#ff5a3c") translate([logoX, logoY, 0.02]) translate(dotOff) cylinder(r=dotR-0.05, h=0.8); }
module montaj_ac(aR=0, aL=0){
  color(koyu) frame(); color("#3a3d42") kamera_kapagi(0.1); kamera(); isik();
  katla(aR) place_R() sag_dolu();
  mirror([1,0,0]) katla(aL) place_R() sol_dolu();
}
aSag = 90; aSol = 76;                      // katlı duruş: önce sağ, üstüne sol
if (part=="montaj") rotate([90,0,0]) montaj_ac();
if (part=="katli")  rotate([90,0,0]) montaj_ac(aSag, aSol);
if (part=="sag_ic") { sag_dolu(false); kart(); hoparlor(); translate([0,-26,1]) rotate([180,0,0]) translate([0,0,-Ts]) color("#3a3d42") kapak(false); }
if (part=="sol_ic") { sol_dolu(false); pil(); }
if (part=="arka")   rotate([90,0,0]) { color(koyu) frame(); kamera(); isik(); fpc(0); pil_kablo(); }
if (part=="mentese") rotate([90,0,0]) { color(koyu) frame(); kamera(); isik(); fpc(60); katla(60) place_R() { sag_dolu(false); kart(); } }
if (part=="cerceve")    frame();
if (part=="kamera_kapagi") translate([0,0,-Zb+1]) kamera_kapagi(0.1);
if (part=="sag_sap")    sap(false);
if (part=="sol_sap")    mirror([1,0,0]) sap(true);
if (part=="sag_kapak")  translate([0,0,Ts]) rotate([180,0,0]) kapak(false);
if (part=="sol_kapak")  mirror([1,0,0]) translate([0,0,Ts]) rotate([180,0,0]) kapak(true);
if (part=="remi_nokta") cylinder(r=dotR-0.05, h=0.8, $fn=32);
if (part=="cam")        cam2d();
if (part=="yan2d")      sap2d();
if (part=="on2d")       difference(){ frame2d(); lens2d(0); }
if (part=="bilgi") {
  echo(toplam_genislik=2*xEnd, kamX=kamX, hy=hy, xh=xh, zh=zh);
  P=[for(p=KUY) [p[0],p[1]]]; echo(sap_boyu=95+boyu(P)+KUY[5][2]);
  for (a=[0,30,60,90]) echo(aci=a, kablo_en_kucuk_yaricap=enaz(egr(a,hbul(a))), boy=boyu(egr(a,hbul(a))));
  echo(tek_sap_gereken = kartX0+kartB+0.8+pilB+0.8+hopH+yw, eldeki = kapX1);
  echo(ust_yuz_payi = Ts-dw-kz-kartT, pil_payi = Ts-2*dw-pilT, hoparlor_onu = Ts-2*dw-hopT);
}

// ---------- kontroller: boş çıktı = çakışma yok (kontrol.sh) ----------
kat = 0; sol = false; kk = 0;
module sapK(){ sap(sol); kapak(sol); }
if (part=="k_katla")   intersection(){ frame(); katla(kat) place_R() sapK(); }
if (part=="k_katla_sol") intersection(){ mirror([1,0,0]) frame(); katla(kat) place_R() { sap(true); kapak(true); } }
if (part=="k_kamkap")  intersection(){ union(){ kamera_kapagi(0.1); kamera(); isik(); } katla(kat) place_R() sapK(); }
if (part=="k_iki")     intersection(){ katla(aSag) place_R() sapK(); mirror([1,0,0]) katla(aSol) place_R() { sap(true); kapak(true); } }
if (part=="k_cam")     intersection(){ frame(); translate([0,0,camOn+0.1]) linear_extrude(camKal) cam2d(); }
if (part=="k_kamera")  intersection(){ union(){ kamera_bosluk(); kablo_kanali(); } translate([0,0,-1]) linear_extrude(Fd+0.9) lens2d(camKanal+0.6); }
if (part=="k_modul")   intersection(){ frame(); union(){ kamera(); isik(); kamera_kapagi(0.1); } }
if (part=="k_kablo")   intersection(){ frame(); pil_kablo(); }
if (part=="k_fpc")     intersection(){ union(){ frame(); kamera_kapagi(0.1); isik(); katla(kat) place_R() { sapK(); } } fpc(kat); }
if (part=="k_parca")   intersection(){ sapK(); union(){ if (sol) pil(); else { kart(); hoparlor(); } } }
if (part=="k_kapak")   intersection(){ sap(sol); kapak(sol); }
if (part=="k_takma")   intersection(){ sap(sol); translate([0,0,0.01]) linear_extrude(20) projection() { if (sol) pil(); else kart(); } translate([0,0,kz+0.05]) cube([200,40,40],center=false); }
// yerinde parçalar: gorunum.scad için
if (part=="y_sag") sap(false);
if (part=="y_sagk") kapak(false);
if (part=="y_sol") sap(true);
if (part=="y_solk") kapak(true);
