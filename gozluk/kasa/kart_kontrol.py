#!/usr/bin/env python3
# Kesinleşmiş kartın STEP dosyasını sağ sapa oturtur: çakışma, modül üstü boşluk, mikrofon deliği, dokunma folyosu.
# pip install gmsh.   python3 kart_kontrol.py ../pcb/uretim/gozluk_kart.step
from kasa import *; import gmsh
def oku(f):
    gmsh.initialize(); gmsh.option.setNumber('General.Verbosity',1); gmsh.option.setString('Geometry.OCCTargetUnit','MM'); gmsh.model.occ.importShapes(f); gmsh.model.occ.synchronize()
    gmsh.option.setNumber('Mesh.MeshSizeMax',.6); gmsh.model.mesh.generate(2); o=[]
    for d,t in gmsh.model.getEntities(3):
        P=np.vstack([gmsh.model.mesh.getNodes(2,s,True)[1].reshape(-1,3) for _,s in gmsh.model.getBoundary([(d,t)],oriented=False)])
        o.append((gmsh.model.getEntityName(d,t).replace('Shapes/gozluk_kart 1/','') or f'katı {t}',P))
    gmsh.finalize(); return o
def yerlestir(P): return np.c_[kx(P[:,0]-100),kartU+.08+P[:,2],ky(-P[:,1]-100)]     # KiCad (100,-100) = kartın üst ön köşesi; parçaların oturduğu dış yüz z=-0,08
if __name__=='__main__':
    hata=0
    def y(ad,ok,d=''): global hata; hata+=not ok; print(('tamam  ' if ok else 'SORUN  ')+ad+(f'  [{d}]' if d else ''))
    g,ka=saplar('sag'); parca=[(n,Mf.hull_points(yerlestir(P))) for n,P in oku(sys.argv[1])]; kt=[p for n,p in parca if 'PCB' in n][0].bounding_box()
    print('kart boyu',[round(kt[i+3]-kt[i],2) for i in range(3)],'katı sayısı',len(parca))
    for ad,m in (('sap',g),('kapak',ka)):
        k=[(round(hacim(p,m),3),n) for n,p in parca]; k=sorted([q for q in k if q[0]>.005],reverse=True); y(f'gerçek kart {ad}la çakışmıyor (parçalar dolu kabul edildi)',not k,', '.join(f'{n} {v} mm³' for v,n in k) or f'{len(parca)} katı')
    dl=[(n,p.min_gap(m,5),ad) for n,p in parca if 'PCB' not in n for ad,m in (('sap',g),('kapak',ka))]
    print('en dar aralıklar:',[(n.split('/')[0],ad,round(float(v),2)) for n,v,ad in sorted(dl,key=lambda q:q[1])[:8]])
    enaz=min(dl,key=lambda q:q[1]); y('gerçek parçalarla plastik arası her yerde en az 0,30 mm (kartın dayandığı kenarlar dışında)',enaz[1]>=.295,f'{enaz[1]:.2f} mm, {enaz[0].split(chr(47))[0]} - {enaz[2]}')
    mo=top(p for n,p in parca if n.startswith('U1')); v=next(d for d in np.arange(0,2,.01) if hacim(mo.translate([0,float(d),0]),ka)>.002); y('modülün üstünde en az 0,4 mm (kapağa doğru)',v>=.4,f'{v:.2f} mm'); v=mo.min_gap(ka,5); y('modül yandan kapağa değmiyor',v>.25,f'{v:.2f} mm')
    from kasa import kablo
    for kat in (0,30,60,90):
        kb,_=kablo(kat); v=[(round(hacim(kb,yer(p,'sag',kat)),3),n) for n,p in parca]; t=sum(a for a,_ in v)+hacim(kb,yer(g,'sag',kat))+hacim(kb,yer(ka,'sag',kat)); y(f'kamera kablosu {kat}°: gerçek karta, sapa, kapağa değmiyor',t<.05,f'{t:.2f} mm³')
    pm=top(kpim('sag')); v=min(p.min_gap(pm,9) for n,p in parca); y('kapak pimi karttan uzak',v>1,f'{v:.2f} mm')
    for r in (.5,.4,.3):
        if hacim(us(mikS,mikW,r,-1,kartU-.05),g)<1e-3: break
    else: r=0
    y('mikrofon deliği dışarı açık, 0,8-1 mm',.4<=r<=.5,f'en az Ø{2*r:.1f} açık'); 
    y('  dıştaki çapı 1 mm’yi geçmiyor',hacim(us(mikS,mikW,.55,.1,1.),g)>.1)
    f=kup(DOK[0]+.2,DOK[1]-.2,padW+.02,padW+.1,DOK[2]+.2,DOK[3]-.2); y('dokunma folyosu yeri boş',hacim(f,g)<.01,f'{DOK[1]-DOK[0]:.1f} x {DOK[3]-DOK[2]:.2f} mm')
    b=kup(DOK[0]+.5,DOK[1]-.5,padW+.15,kartU-.05,DOK[2]+.5,DOK[3]-.5); d=hacim(b,g)+sum(hacim(b,p) for n,p in parca); y('folyodan pad’lere tel yolu boş',d<.05,f'{kartU-padW:.2f} mm derin, dolu hacim {d:.2f} mm³')
    sys.exit(hata>0)
