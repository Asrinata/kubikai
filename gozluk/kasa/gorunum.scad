// Görseller: .ara/ içindeki yerleştirilmiş parçaları renkli dizer (uret.py çağırır). Baskı için değil.
g="acik"; k="0";
govde="#3b3e44"; kpk="#5b6068"; celik="#f97316";
module im(n,c){ color(c) import(str(".ara/",n,".stl")); }
module on(c=true){ im("cerceve",govde); im("kamera","#0b2b45"); im("isik","#f8fafc"); im("kamera_kapagi",kpk); im("pim_sag",celik); im("pim_sol",celik); if(c) color("#bcd7ee",0.45) import(".ara/camlar.stl"); }
module sap(y,k,ic=false){ im(str(y,"_sap_",k),govde); if(!ic){ im(str(y,"_kapak_",k),kpk); im(str("kpim_",y,"_",k),celik);} if(y=="sol") im(str("nokta_",k),"#ff5a3c"); }
module icler(y,k="0"){ if(y=="sag"){ im(str("kart_",k),"#15803d"); im(str("kart_parca_",k),"#a3a8b0"); im(str("hoparlor_",k),"#a16207"); im(str("kart_kablo_",k),"#f59e0b");} else im(str("pil_",k),"#4f8fe8"); }
rotate([90,0,0]) {
  if(g=="acik"){ on(); sap("sag",k); sap("sol",k); }
  if(g=="mentese"){ on(false); im(str("kablo_",k),"#f59e0b"); im(str("teller_",k),"#dc2626"); sap("sag",k,true); icler("sag",k); }
  if(g=="patlak"){ on(false); translate([0,0,-24]) im("camlar","#9cc7e8"); for(m=[1,-1]) translate([-m*0,0,40]) { y=m>0?"sag":"sol"; im(str(y,"_sap_0"),govde); if(y=="sol") im("nokta_0","#ff5a3c");
      translate([-m*20,0,0]) icler(y); translate([-m*38,0,0]) im(str(y,"_kapak_0"),kpk); translate([0,-24,0]) im(str("kpim_",y,"_0"),celik); } }
}
if(g=="ic") for(y=["sag","sol"]) translate([0,y=="sag"?0:-52,0]) { color(govde) import(str(".ara/duz_",y,"_sap.stl")); for(n=y=="sag"?[["kpim_sag","#f97316"],["kart","#15803d"],["kart_parca","#a3a8b0"],["hoparlor","#a16207"],["kart_kablo","#f59e0b"]]:[["kpim_sol","#f97316"],["pil","#4f8fe8"]]) color(n[1]) import(str(".ara/duz_",n[0],".stl"));
   translate([0,-20,0]) color(kpk) import(str(".ara/duz_",y,"_kapak.stl")); }
