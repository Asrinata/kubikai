// Uygulama ve tanıtım görselleri için montaj parçaları (yerlerinde). Baskı için değil.
//   openscad -D 'part="yok"' -D 'rp="cerceve"' -o r_cerceve.stl render.scad
include <gozluk.scad>
rp = "cerceve";
module sol_yer(){ mirror([1,0,0]) place_R() children(); }
if (rp=="cerceve") frame();
if (rp=="sag")     place_R() sap(false);
if (rp=="sol")     sol_yer() sap(true);
if (rp=="nokta")   sol_yer() translate([logoX, 1.1, 0.1]) translate(dotOff) cylinder(r=dotR-0.05, h=0.8, $fn=48);
// cam yok: gözlük camsız çerçeve
