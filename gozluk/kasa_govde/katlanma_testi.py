# mentese.py ciktisini dener: katlanma, baski payi, takma sirasi, pim, dayanim, desteksiz baski. python3 katlanma_testi.py [stl klasoru]
import sys,numpy as np,trimesh
from concurrent.futures import ProcessPoolExecutor as PPE
import mentese as m
D=sys.argv[1] if len(sys.argv)>1 else m.K+'stl_mentese/'
def oku(f): t=trimesh.load(D+f); t.merge_vertices(); return m.man(t.vertices,t.faces)
def yukle(y): c=m.yerles_ters(oku('cerceve_mentese.stl'),y); return c,m.yerles_ters(oku(y+'_sap_dolu.stl'),y)
def katla(y):
    c,s=yukle(y); ck=c^m.kup(-16,8,-3,22,-14,14); sk=s^m.kup(-9,26,-3,14,-14,14); o=[]
    ac=np.r_[0,1,2,np.arange(4,91,4),90]; r=[]
    for a in ac: d=m.don(s,float(a)); r.append((int(a),(d^c).volume(),m.don(sk,float(a)).min_gap(ck,1.5)))
    kot=[x for x in r if x[1]>.01]; o.append(('ice 0-90, %d aci, cakisma'%len(r),not kot,kot or 'yok'))
    g=min(x[2] for x in r if x[0]>=4); o.append(('en dar bosluk (4-90) mm',g>=.25,round(g,2))); o.append(('acikken bosluk mm (iki parca 0,1 sisse de acilir)',r[0][2]>=.199,round(r[0][2],2)))
    dis=next((a/4 for a in range(1,60) if (m.don(sk,-a/4)^ck).volume()>.02),None); o.append(('disa durdurma acisi',dis is not None and dis<=4,dis))
    # takma: sap arkadan duz iterek girer, sonra pimler
    t=[(x,(s.translate([float(x),0,0])^c).volume()) for x in np.arange(0,14.1,.5)]; o.append(('sap arkadan itilince takiliyor',max(v for _,v in t)<.01,'engel yok' if max(v for _,v in t)<.01 else [x for x in t if x[1]>.01][:4]))
    L=m.pimboy(y); P=[max((m.pim(y,k).translate([0,0,k*float(h)])^(ck+sk)).volume() for h in np.arange(0,L+4,.5)) for k in(1,-1)]; o.append(('pim ustten/alttan giriyor, boy %.1f mm'%L,max(P)<.01,np.round(P,3).tolist()))
    pen=m.kup(-m.A+.05,m.A-.05,m.DERI+.05,m.UP+m.KR,-m.PEN[y]/2+.05,m.PEN[y]/2-.05); o.append(('kablo penceresi bos (acik)',(pen^(ck+sk+m.pim(y)+m.pim(y,-1))).volume()<.01,''))
    return y,o
def guc(y):   # sapin ucundan (100 mm) disa cekme; pim, bogum ve temas dengesi
    c,s=yukle(y); sb,cb=m.bantlar(y); hs=sum(b-a for a,b in sb); hc=sum(b-a for a,b in cb)
    k=(m.kup(-m.DERZ-.06,-m.DERZ-.01,-1,m.UP-m.KR-m.BOS,-20,20)^c); q=k.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts)); kol=m.UP-t.center_mass[1]; alan=t.volume/.05
    Fpim=4*np.pi*m.FIL**2/4*25; uc=Fpim*kol/100   # 25 MPa: PETG/PLA filamentin kesme dayanimi icin temkinli kabul
    F=uc*100/kol; ns=hs*2*(m.KR-m.D_SAP/2); nc=hc*2*(m.KR-m.D_CER/2)
    return y,[('pim kac N uc kuvvetinde keser',uc>=10,round(uc,1)),('o anda sap bogumu MPa',F/ns<25,round(F/ns,1)),('o anda cerceve bogumu MPa (katmanlar arasi)',F/nc<15,round(F/nc,1)),('o anda pim yatagi MPa',F/(hs*m.FIL)<45,round(F/(hs*m.FIL),1)),('o anda dis yuz temasi MPa',F/alan<30,round(F/alan,1))]
def ikisi(_):
    c=oku('cerceve_mentese.stl'); S={y:m.yerles_ters(oku(y+'_sap_dolu.stl'),y) for y in m.ZJ}; g=m.yerles(m.don(S['sag'],90),'sag'); o=[]
    a=next((a for a in range(90,69,-1) if (g^m.yerles(m.don(S['sol'],a),'sol')).volume()<.01),None); o.append(('iki sap katli: sag 90, sol en cok',a is not None and a>=80,a))
    if a: o.append(('katliyken cerceveye degmiyor',(m.yerles(m.don(S['sol'],a),'sol')^c).volume()<.01,''))
    return 'ikisi',o
if __name__=='__main__':
    iyi=True
    with PPE(4) as p:
        f=[p.submit(katla,'sag'),p.submit(katla,'sol'),p.submit(ikisi,0),p.submit(guc,'sag'),p.submit(guc,'sol')]
        for x in f:
            y,o=x.result()
            for ad,k,v in o: iyi&=bool(k); print('TAMAM' if k else 'HATA ',y,'|',ad,'|',v)
    print('SONUC:','hepsi tamam' if iyi else 'HATA VAR')
