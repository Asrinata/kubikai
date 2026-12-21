// Uygulama ve tanıtım görselleri için montaj parçaları (yerlerinde). Baskı için değil.
//   openscad -D 'part="yok"' -D 'rp="cerceve"' -o r_cerceve.stl render.scad
include <gozluk.scad>
rp = "cerceve";
module sol_yer(){ mirror([1,0,0]) place_R() children(); }
if (rp=="cerceve") frame();
if (rp=="sag")     place_R(){ temple_R2(); lid_R2(); kapsul(); }
if (rp=="sol")     sol_yer(){ temple("L"); lid("L"); }
if (rp=="yazi")    sol_yer() translate([logoX, H/2, 0.04]) linear_extrude(0.5) offset(delta=-0.04) logo_yazi();
if (rp=="nokta")   sol_yer() translate([logoX, H/2, 0.04]) translate(dotOff) cylinder(r=dotR-0.05, h=0.8, $fn=48);
// cam yok: gözlük camsız çerçeve
