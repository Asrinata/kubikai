# Parcalari baski yonune cevirir, menteşe deneme tablasini kurar, desteksiz kalan yerleri olcer. python3 baski_testi.py [stl klasoru]
import sys,numpy as np,trimesh
from concurrent.futures import ProcessPoolExecutor as PPE
from manifold3d import Manifold as M
import mentese as m
D=sys.argv[1] if len(sys.argv)>1 else m.K+'stl_mentese/'
def oku(f): t=trimesh.load(D+f); t.merge_vertices(); return m.man(t.vertices,t.faces)
def tabla(g): b=g.bounding_box(); return g.translate([-(b[0]+b[3])/2,-(b[1]+b[4])/2,-b[2]])
def yat_cer(g): return g.rotate([180,0,0])            # on yuz tablaya
def yat_sap(g,y): return g.rotate([0,-90 if y=='sag' else 90,0])   # gozluk ekseninden, aynalamadan: dis yuz tablaya
def mastar():   # yatay delikler 1,8 1,9 2,0 2,1 2,3 mm; centik sayisi = sira
    g=M.cube([36,8,6])
    for i,d in enumerate((1.8,1.9,2.0,2.1,2.3)):
        x=4.5+i*6.8; g=g-M.cylinder(10,d/2,d/2,48).rotate([-90,0,0]).translate([x,-1,3])
        for k in range(i+1): g=g-M.cube([.6,1.2,1]).translate([x-2.3+k*1.0,3.4,5.4])
    return g
def denemeler():
    c=m.yerles_ters(oku('cerceve_mentese.stl'),'sag')^m.kup(-40,8,-3,19,-11,16); s=oku('sag_sap_dolu.stl')^m.yerles(m.kup(-9,32,-3,14,-20,20),'sag')
    c=max(c.decompose(),key=lambda q:q.volume()); a=tabla(yat_cer(m.yerles(c,'sag'))); b=tabla(yat_sap(s,'sag').rotate([0,0,90])); g=tabla(mastar())
    return a.translate([-14,14,0])+b.translate([14,14,0])+g.translate([0,-10,0])
def asili(ad,g,kat=.2):   # her katmanda altindaki katmandan 0,4 mm'den fazla tasan alan
    b=g.bounding_box(); zs=np.arange(b[2]+kat/2,b[5],kat); on=None; r=[]
    for z in zs:
        q=g.slice(float(z)); q=q if hasattr(q,'offset') else None
        if on is not None:
            f=q-on.offset(.4,__import__('manifold3d').JoinType.Round); f=f.offset(-.12,__import__('manifold3d').JoinType.Round)
            if f.area()>.15: 
                x=f.bounds(); r.append((round(float(z-b[2]),1),round(f.area(),1),[round(v,1) for v in x]))
        else: ilk=q.area()
        on=q
    return ad,round(ilk),r
if __name__=='__main__':
    P={'cerceve':tabla(yat_cer(oku('cerceve_mentese.stl'))),'sag_sap':tabla(yat_sap(oku('sag_sap_dolu.stl'),'sag').rotate([0,0,90])),'sol_sap':tabla(yat_sap(oku('sol_sap_dolu.stl'),'sol').rotate([0,0,90])),'deneme_mentese':denemeler()}
    for n,g in P.items():
        q=g.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts)); t.merge_vertices(); t.export(D+'baski_'+n+'.stl'); print(n,'su gecirmez',t.is_watertight,'parca',len(g.decompose()),t.extents.round(1))
    for n,g in P.items():
        ad,ilk,r=asili(n,g); print(ad,'| ilk katman mm2',ilk,'| asili katman sayisi',len(r),'| en buyukler (z, mm2, kutu):',sorted(r,key=lambda x:-x[1])[:6])
