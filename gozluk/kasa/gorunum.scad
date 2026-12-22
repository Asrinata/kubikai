// Görseller: uret.sh'nin yerinde çıkardığı parçaları (STL) renkli gösterir. Baskı için değil.
g = "montaj"; d = "."; aR = 0; aL = 0;
include <gozluk.scad>
part = "yok";
govde = "#33363b"; kpk = "#55595f";
module im(n,c){ color(c) import(str(d,"/",n,".stl")); }
module cer(k=true){ im("cerceve",govde); if (k) color(kpk) kamera_kapagi(0.1); kamera(); isik(); }
module sag(k=true){ im("sag",govde); if (k) im("sagk",kpk); }
module sol_(k=true){ im("sol",govde); if (k) im("solk",kpk); color("#ff5a3c") translate([logoX,logoY,0.02]) translate(dotOff) cylinder(r=dotR-0.05,h=0.8); }
if (g=="montaj") rotate([90,0,0]) { cer(); katla(aR) place_R() sag(); mirror([1,0,0]) katla(aL) place_R() sol_(); }
if (g=="sag_ic") { sag(false); kart(); hoparlor(); translate([0,-32,Ts]) rotate([180,0,0]) im("sagk",kpk); }
if (g=="sol_ic") { sol_(false); pil(); translate([0,-32,Ts]) rotate([180,0,0]) im("solk",kpk); }
if (g=="arka")   rotate([90,0,0]) { cer(false); fpc(0); pil_kablo(); }
if (g=="mentese") rotate([90,0,0]) { cer(); fpc(aR); katla(aR) place_R() { sag(false); kart(); } }
