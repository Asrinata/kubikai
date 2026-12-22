#!/usr/bin/env python3
# Çakışma, katlanma, durdurucu, duvar ve gerilme denetimi.   python3 kontrol.py   (sonuç: kontrol_sonuc.txt)
from kasa import *; import glob,pickle
from concurrent.futures import ProcessPoolExecutor as PP
sat=[]
def y(t,ok=None,d=''): s=('tamam  ' if ok else 'SORUN  ' if ok is not None else 'bilgi  ')+t+(f'  [{d}]' if d!='' else ''); sat.append(s); print(s,flush=True)
def bos(t,a,b,lim=.05): v=hacim(a,b); y(t,v<lim,f'{v:.2f} mm³')
def bosl(a,b): return a.min_gap(b,60)
def kesit(m,o,n,ek=(),v=(0,1.,0)):   # düşey eksen çevresinde eğilme: alan, derinlik, I, uç uzaklığı, uçtaki basınç/çekme; ek=[(alan,nokta,E oranı)]
    n=np.array(n,float); o=np.array(o,float); s=m.section(plane_origin=o,plane_normal=n)
    if s is None: return None
    v=np.array(v,float); e=np.cross(v,n); W=np.eye(4); W[0,:3]=e; W[1,:3]=v; W[2,:3]=n; W[:3,3]=-W[:3,:3]@o
    pl,_=s.to_2D(to_2D=W); A=Q=I=0; u0,u1=9e9,-9e9
    for g in pl.polygons_full:      # çokgenin alanı ve momentleri, kesin (Green)
        u0=min(u0,g.bounds[0]); u1=max(u1,g.bounds[2])
        for h,isr in [(g.exterior,1)]+[(i,-1) for i in g.interiors]:
            p=np.array(h.coords); x,yy=p.T; c=x[:-1]*yy[1:]-x[1:]*yy[:-1]; c=c*isr*np.sign(c.sum()); a_,b_=x[:-1],x[1:]
            A+=c.sum()/2; Q+=(c*(a_+b_)).sum()/6; I+=(c*(a_*a_+a_*b_+b_*b_)).sum()/12
    if A==0: return None
    for a,p,E in ek: x=float((W[:3,:3]@p+W[:3,3])[0]); A+=a*E; Q+=a*E*x; I+=a*E*x*x
    z=Q/A; return A,u1-u0,I-A*z*z,max(u1-z,z-u0)
def tel_(a): return tel(*a)
_kb={}
def kablo_k(a): _kb[a]=_kb.get(a) or kablo(a)[0]; return _kb[a]
BOL=[]
def bolum(f): BOL.append(f); return f
@bolum
def b0():
    for f in sorted(glob.glob(K+'stl/*.stl')):
        a=os.path.basename(f)[:-4]; m=trimesh.load(f); n=len(m.split(only_watertight=False)); y('su geçirmez: '+a+'.stl',m.is_watertight); y(f'  parça sayısı: {a}.stl',n==PARCA.get(a),f'{n}, beklenen {PARCA.get(a)}')
    y('bütün STL dosyaları var',{os.path.basename(f)[:-4] for f in glob.glob(K+'stl/*.stl')}==set(PARCA))
    y('çerçeve ve saplar tek parça',all(len(z[k].decompose())==1 for k in ('cerceve','sag_sap','sol_sap','sag_kapak','sol_kapak')))
@bolum
def b1():
    for k in S:
        v=max((hacim(yer(S[k],k,a),hep)+(hacim(yer(S[k],k,a),kam) if k=='sag' else 0),a) for a in range(0,AC[k]+1,3)); y(f'{AD[k]} sap 0..{AC[k]}° (3° adım): çerçeve, cam ve kameraya değmiyor',v[0]<.05,f'en çok {v[0]:.2f} mm³')
        a=next(q/4 for q in range(1,60) if hacim(yer(S[k],k,-q/4),C)>.02); y(f'{AD[k]} sap dışa açılınca durdurucuya dayanıyor',a<=3,f'{a}°'); g=yer(S[k],k,-a-1)^C; bb=g.bounding_box(); y(f'  dayanma yüzü yüksekliği ({AD[k]})',bb[4]-bb[1]>12,f'{bb[4]-bb[1]:.1f} mm')
@bolum
def b2():
    q=yer(S['sag'],'sag',AC['sag']); w=yer(S['sol'],'sol',AC['sol']); bos(f"iki sap katlıyken ({AC['sag']}°/{AC['sol']}°) birbirine değmiyor",q,w)
    y('  aradaki boşluk',None,f'{q.min_gap(w,3):.2f} mm'); v=max(hacim(q,yer(S['sol'],'sol',a)) for a in range(0,AC['sol']+1,5)); y('sol sap, sağ sap katlıyken kapanabiliyor',v<.05,f'{v:.2f} mm³')
@bolum
def b3():
    A=range(0,91,10)
    with PP() as e: kb=list(e.map(kablo_yolu,A))
    ic=yer(z['kart'],'sag'); 
    for a,(P,R,L,r) in zip(A,kb):
        m=M(trimesh.creation.extrude_polygon(LineString(P).buffer(.06,cap_style='flat'),fpcEn-.2)).transform(np.array([[1,0,0,0],[0,0,-1,kamY+fpcEn/2-.1],[0,1,0,0.]])); sp=yer(S['sag']+z['kart'],'sag',a)
        t=hacim(m,C)+hacim(m,sp)+hacim(m,z['kamera']); y(f'kamera kablosu {a}°: sıkışmıyor, yarıçap ≥ 3 mm',t<.05 and R>=2.995,f'{t:.2f} mm³, en küçük R {R:.1f} mm, boy {L:.2f}')
@bolum
def b4():
    # teller
    cs={k:yer(top([z[k+'_kapak'],z[k+'_sap'],z['kpim_'+k]]),k) for k in S}
    IS=[(yn,i,a) for yn in TEL for i in range(len(TEL[yn])) for a in range(0,91,15) if a<=AC[yn] or a==90]
    with PP() as e: R_=list(e.map(tel_,IS))
    for yn in TEL:
        for i,q in enumerate(TEL[yn]):
            L=[(a,r) for (b,j,a),r in zip(IS,R_) if b==yn and j==i]; t=0
            for a,(P,R,L_,w) in L:
                m=egri(P,TELD,q[5],w,yn); t=max(t,hacim(m,C)+hacim(m,yer(z[yn+'_sap']+z[yn+'_kapak'],yn,a))+(hacim(m,z['kamera'])+hacim(m,kablo_k(a)) if yn=='sag' else 0)+sum(hacim(m,egri(p2[0],TELD,TEL[yn][j][5],p2[3],yn)) for (b,j,c),p2 in zip(IS,R_) if b==yn and c==a and j!=i))
            R=min(r[1] for _,r in L); y(f'{AD[yn]} menteşede tel {q[0]}, 0-90°: sıkışmıyor, yarıçap ≥ 2,4 mm (çapın 3 katı)',t<.05 and R>=2.4,f'{t:.2f} mm³, en küçük R {R:.1f} mm, menteşede boy {L[0][1][2]:.1f} mm (0,9 mm pay)')
    F_=[telf(i) for i in range(3)]; kb0=kablo_k(0)
    for i,m in enumerate(F_): t=hacim(m,C)+hacim(m,z['kamera'])+hacim(m,z['isik_led'])+hacim(m,z['kamera_kapagi'])+hacim(m,kb0)+sum(hacim(m,n) for j,n in enumerate(F_) if j!=i); y(f"çerçevede tel yolu boş: {('pil +','pil -','LED +')[i]}",t<.05,f'{t:.2f} mm³')
    # kamera şeridi: sert uç pencereden geçmez; şerit içeriden (şakak yanından) yana kaydırılarak yerine yatar
    t=max(hacim(kb0.translate([-float(a),0,0]),C+z['kamera']+yer(z['sag_sap']+me.pim('sag')+me.pim('sag',-1),'sag')) for a in np.arange(0,16,.5)); y('şerit, ucu dışarıdayken içeriden yerine giriyor (kapaklar takılmadan)',t<.05,f'{t:.2f} mm³'); bos('kamera kapağı şeride değmiyor',z['kamera_kapagi'],kb0)
    bb=[yer(m,'sag') for n,m in serit()]; b=serit_boyu(); y('şerit boyu yetiyor ve fazlası yerleşiyor',fpcBoy-1<=b<=fpcBoy+.3,f'yol {b:.1f} mm, şerit yaklaşık {fpcBoy:.0f} mm')
    d,p=sira()[-1][1:]; y("1 numara J1-1'e geliyor (şerit aşağı giriyor, 1 menteşe tarafında)",np.allclose(d,[0,-1,0]) and np.allclose(p,[0,0,-1]))
@bolum
def b5():
    for a,b in (('kart','sag'),('kart_parca','sag'),('kart_kablo','sag'),('hoparlor','sag'),('pil','sol')): bos(f'{a}: {b} içinde çakışmıyor',z[a],S[b] if b in S else z[b])
    for k in S:
        bos(f'kapak pimi yolunda ({AD[k]})',z['kpim_'+k],z[k+'_sap']+z[k+'_kapak']); g=z[k+'_kapak'].translate([0,.5,0])
        y(f'kapak pimle kilitli: 0,5 mm kalkınca pime dayanıyor ({AD[k]})',hacim(g,z['kpim_'+k])>1,f"{hacim(g,z['kpim_'+k]):.1f} mm³"); y(f'  önde kanca tutuyor ({AD[k]})',hacim(g,z[k+'_sap'])>.3,f"{hacim(g,z[k+'_sap']):.1f} mm³")
    for k in S:      # takma yolu: ön kancalar 45° sürülür (arka 6° kalkık), sonra kapak öne basılıp yatırılır
        ka_=z[k+'_kapak']; eg_=lambda a:ka_.translate([-9,-6,0]).rotate([0,0,a]).translate([9,6,0]); v=[(hacim(eg_(a),z[k+'_sap']),a,0) for a in np.arange(0,6.1,.5)]+[(hacim(eg_(6.).translate([t,t,0]),z[k+'_sap']),6,t) for t in np.arange(0,4.1,.25)]
        m_=max(v); y(f'kapak eğik takılıp yatırılabiliyor ({AD[k]})',m_[0]<.35,f'en çok {m_[0]:.2f} mm³ sürtme, {m_[1]:.1f}° / {m_[2]:.2f} mm')
    for k in S:
        ps=me.pim(k)+me.pim(k,-1); bos(f'menteşe pimleri çerçeveyi kesmiyor ({AD[k]})',yer(ps,k),C); bos(f'menteşe pimleri sapı kesmiyor ({AD[k]})',ps,z[k+'_sap'])
        d_=[q.bounding_box() for q in ps.decompose()]; y(f'menteşe pimi iki adet, hem sapa hem çerçeveye geçiyor (0,8 mm kayınca ikisine de dayanıyor) ({AD[k]})',len(d_)==2 and all(hacim(q.translate([t,0,0]),z[k+'_sap'])>.5 for q in ps.decompose() for t in (.8,)) and all(hacim(yer(q.translate([-.8,0,0]),k),C)>.5 for q in ps.decompose()),'boy '+', '.join(f'{b[5]-b[2]:.1f} mm' for b in d_))
    for k in S: bos(f'kapak yuvasında ({AD[k]})',z[k+'_sap'],z[k+'_kapak'])
    u=bosl(z['pil'],z['kpim_sol']); y('kapak pimi pilden uzak',u>2,f'{u:.1f} mm'); u=bosl(z['kart'],z['kpim_sag']); y('kapak pimi karttan uzak',u>1,f'{u:.1f} mm')
    an=sk(kup(kx(43.3),kx(46),-9,20,-20,20)); u=min(bosl(an,z[q]) for q in ('hoparlor',)); y('antene en yakın metal (hoparlör)',u>4,f'{u:.1f} mm')
    u=bosl(z['pil'],z['sol_kapak']); y('pilin şişme payı (kapağa uzaklık)',u>.3,f'{u:.2f} mm')
    bos('kamera yuvasında',z['kamera'],C); bos('ışık çubuğu yuvasında',z['isik'],C); bos('cam kanalında',cam,C); 
    n_=z['R'][:3,2]; o_=z['R'][:3,3]; d8=[]
    for yn in (1,-1):
        g_=T(cam.translate(list(n_*1.0*yn))^C); A_=np.degrees(np.arctan2(g_.vertices[:,1]-o_[1],g_.vertices[:,0]-o_[0]))%360; d8.append(len(set((A_//15).astype(int))))
    y('cam çepeçevre iki yüzden tutuluyor',min(d8)>=22,f'24 dilimin {d8[0]} arkadan, {d8[1]} önden'); bos('kamera cama değmiyor',cam,z['kamera']+z['isik'])
    v=max(hacim(z['kamera'].translate([0,0,float(t)]),C) for t in np.arange(0,12,.5)); y('kamera arkadan (sap sökükken) takılıyor',v<.05,f'{v:.2f} mm³')
    bos('kamera kapağı yuvasında',z['kamera_kapagi'],C+z['kamera']+yer(S['sag'],'sag',AC['sag']))
    P_=zk(kamX+kamMod/2+.21,kamX+kamMod/2+.81,kamY-kamMod/2,kamY+kamMod/2,kamZ,8.5); u=(P_^C).volume()/P_.volume(); y('kamera cebinin dış duvarı ≥ 0.6 mm',u>.97,f'doluluk {u*100:.0f}%')
    n=z['R'][:3,2]; v=max(hacim(cam.translate(list(-n*t)),C) for t in np.arange(0,5,.4)); y('cam önden takılırken aşılacak dudak',None,f'{v:.0f} mm³ girişim')
@bolum
def b6():
    # duvarlar (dış yüzden içeri ışın)
    def duvar(m,sec,ad,sinir):
        t=T(m); np.random.seed(2); P,i=trimesh.sample.sample_surface(t,40000); N=t.face_normals[i]; k=sec(P,N); P,N=P[k],N[k]; h=t.ray.intersects_location(P-N*.02,-N,multiple_hits=False); d=np.linalg.norm(h[0]-P[h[1]],axis=1); y(f'duvar: {ad}',np.percentile(d,2)>=sinir-.03,f'en ince %2: {np.percentile(d,2):.2f} mm, sınır {sinir}')
    cp=lambda P,g:np.any([(P[:,0]>kx(a-100-.4)-g)&(P[:,0]<kx(a-100+3.3)+g)&(P[:,2]>ky(b+3.2)-g)&(P[:,2]<ky(b-.4)+g) for a,b in SOT],0)      # yonga cepleri
    dk=lambda P,g:(P[:,0]>DOK[0]-g)&(P[:,0]<DOK[1]+g)&(P[:,2]>DOK[2]-g)&(P[:,2]<DOK[3]+g)
    cu=lambda P:(np.hypot(P[:,0]-mikS,P[:,2]-mikW)>1.2)&(np.hypot(P[:,0]-DOK[0]-.8,P[:,2]-(DOK[2]+DOK[3])/2+1)>1.3)&(np.hypot(P[:,0]-DOK[1]-1.8,P[:,2]-(DOK[2]+DOK[3])/2+1)>1.3)
    duvar(z['sag_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,0]>13)&(P[:,0]<80)&(P[:,1]<.05)&(np.min([abs(P[:,0]-a) for a in PIMS['sag']],0)>4)&~dk(P,.6)&cu(P)&~cp(P,.3),'sağ sap dış yüzü (dokunma ve yonga cepleri dışında)',1.4); duvar(z['sag_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,1]<2)&cp(P,-.3)&~dk(P,.6),'yonga cepleri',1.1); duvar(z['sag_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,1]<2)&dk(P,-.4)&cu(P),'dokunma bölgesi',1.0)
    duvar(z['sag_sap'],lambda P,N:(abs(N[:,2])>.9)&(abs(P[:,0]-usbS)>5.5)&(P[:,0]>13)&(P[:,0]<56)&(abs(P[:,2])>8)&(P[:,1]>2)&(P[:,1]<5),'sağ sap üstü ve altı',1.4)
    duvar(z['sol_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,0]>13)&(P[:,0]<57)&(P[:,1]<2.5),'sol sap dış yüzü (pil önü)',1.2); duvar(C,lambda P,N:abs(P[:,0])<9,'köprü',2.0)
@bolum
def b7():
    # gerilme: düz kiriş, menteşeden 100 mm geride yana 20 N
    F=20.; tab=[]     # çerçevede 20 N, saplarda 12 N
    X=np.array([1.,0,0]); mc=T(C)
    def en(ad,adaylar):
        b=max((s for s in adaylar if s),key=lambda s:s[0]); tab.append((ad,b)); y('gerilme: '+ad,b[0]<=35,f'{b[0]:.0f} MPa; {b[1]}, alan {b[2]:.0f} mm², derinlik {b[3]:.1f} mm')
    def ger(m,o,n,kol,et,ek=(),v=(0,1.,0)): q=kesit(m,o,n,ek,v); return q and (F*kol*q[3]/q[2],et,q[0],q[1])
    en('köprü (kablo yolu açık)',[ger(mc,[x,0,0],X,100,f'x={x}') for x in np.arange(-13,13.1,.5)])
    en('cam üstü + altı',[ger(mc,[s*x,0,0],X,100,f'x={s*x}') for x in np.arange(14,57,.5) for s in (1,-1)])
@bolum
def b8():
    # gerilme: düz kiriş, menteşeden 100 mm geride yana 20 N
    F=20.; tab=[]     # çerçevede 20 N, saplarda 12 N
    X=np.array([1.,0,0]); mc=T(C)
    def en(ad,adaylar):
        b=max((s for s in adaylar if s),key=lambda s:s[0]); tab.append((ad,b)); y('gerilme: '+ad,b[0]<=35,f'{b[0]:.0f} MPa; {b[1]}, alan {b[2]:.0f} mm², derinlik {b[3]:.1f} mm')
    def ger(m,o,n,kol,et,ek=(),v=(0,1.,0)): q=kesit(m,o,n,ek,v); return q and (F*kol*q[3]/q[2],et,q[0],q[1])
    for k,s in (('sag',1),):
        F=20.; n=np.array([s*.707,0,.707]); en(f'köşe, {AD[k]}'+(' (kamera cebi açık)' if k=='sag' else ''),[ger(T(C^zk(*sorted((s*54,s*90)),-60,60,-60,60)),[s*x,0,zz],n,100,f'x={s*x}, z={zz}') for x in range(59,68) for zz in range(1,8)])
        p=me.PEN[k]/2; sb,cb=me.bantlar(k); zj=-me.ZJ[k]
        en(f'menteşenin çerçeve yanı, {AD[k]}',[ger(T(C^zk(*sorted((s*55,s*90)),-60,60,-60,60)),[0,0,zj-d],[0,0,1],100,f'pimin {d} mm önü') for d in np.arange(3.5,8,.5)])
        ms=T(z[k+'_sap']); F=12.
        en(f'{AD[k]} sap, menteşenin arkası (dolu)',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(4.5,12,.5)])
        en(f'{AD[k]} sap, boş bölge (kapak katkısı yok)',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(12,75,.5)])
        en(f'{AD[k]} sap, kapağın arkası',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(75,96,.5)])
@bolum
def b9():
    # gerilme: düz kiriş, menteşeden 100 mm geride yana 20 N
    F=20.; tab=[]     # çerçevede 20 N, saplarda 12 N
    X=np.array([1.,0,0]); mc=T(C)
    def en(ad,adaylar):
        b=max((s for s in adaylar if s),key=lambda s:s[0]); tab.append((ad,b)); y('gerilme: '+ad,b[0]<=35,f'{b[0]:.0f} MPa; {b[1]}, alan {b[2]:.0f} mm², derinlik {b[3]:.1f} mm')
    def ger(m,o,n,kol,et,ek=(),v=(0,1.,0)): q=kesit(m,o,n,ek,v); return q and (F*kol*q[3]/q[2],et,q[0],q[1])
    for k,s in (('sol',-1),):
        F=20.; n=np.array([s*.707,0,.707]); en(f'köşe, {AD[k]}'+(' (kamera cebi açık)' if k=='sag' else ''),[ger(T(C^zk(*sorted((s*54,s*90)),-60,60,-60,60)),[s*x,0,zz],n,100,f'x={s*x}, z={zz}') for x in range(59,68) for zz in range(1,8)])
        p=me.PEN[k]/2; sb,cb=me.bantlar(k); zj=-me.ZJ[k]
        en(f'menteşenin çerçeve yanı, {AD[k]}',[ger(T(C^zk(*sorted((s*55,s*90)),-60,60,-60,60)),[0,0,zj-d],[0,0,1],100,f'pimin {d} mm önü') for d in np.arange(3.5,8,.5)])
        ms=T(z[k+'_sap']); F=12.
        en(f'{AD[k]} sap, menteşenin arkası (dolu)',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(4.5,12,.5)])
        en(f'{AD[k]} sap, boş bölge (kapak katkısı yok)',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(12,75,.5)])
        en(f'{AD[k]} sap, kapağın arkası',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in np.arange(75,96,.5)])
def paket(z): return {k:(np.asarray(v.to_mesh().vert_properties)[:,:3],np.asarray(v.to_mesh().tri_verts)) if isinstance(v,Mf) else v for k,v in z.items()}
def ac(z): return {k:M_(*v) if isinstance(v,tuple) else v for k,v in z.items()}
def M_(v,f): return Mf(Mesh(np.asarray(v,np.float32),np.asarray(f,np.uint32)))
if __name__=='__main__':
    PK=ARA+'kontrol.pkl'
    if len(sys.argv)<2:      # parçaları bir kez kurar, bağımsız bölümleri ayrı süreçlerde çalıştırır; hiçbiri atlanmaz
        pickle.dump(paket(hepsi()),open(PK,'wb')); from concurrent.futures import ThreadPoolExecutor as TP
        cv=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',TBB_NUM_THREADS='1'); f=lambda n:subprocess.run([sys.executable,__file__,str(n)],env=cv,capture_output=True,text=True)
        with TP(os.cpu_count()) as e: R=list(e.map(f,range(len(BOL))))
        for n,q in enumerate(R):
            sat+=q.stdout.splitlines()
            if 'SURE' in os.environ: print(q.stderr.strip()[-40:],file=sys.stderr)
            if q.returncode: sat.append(f'SORUN  bölüm {n} çöktü: '+(q.stderr.strip().splitlines() or ['?'])[-1])
        print('\n'.join(sat)); so=sum(s.startswith('SORUN') for s in sat); y('SONUÇ',so==0,f"{sum(s.startswith('tamam') for s in sat)} tamam, {so} sorun")
        open(K+'kontrol_sonuc.txt','w').write('\n'.join(sat)+'\n'); sys.exit(so>0)
    z=ac(pickle.load(open(PK,'rb'))); C=z['cerceve']; cam=z['cam']; ay=lambda m:m.mirror([1,0,0]); hep=C+cam+ay(cam)
    S={k:z[k+'_sap']+z[k+'_kapak']+z['kpim_'+k] for k in ('sag','sol')}; kam=z['kamera']+z['isik']+z['isik_led']; AD={'sag':'sağ','sol':'sol'}
    import time; t0=time.time(); BOL[int(sys.argv[1])](); print(sys.argv[1],round(time.time()-t0,1),'sn',file=sys.stderr)
