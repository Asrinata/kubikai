#!/usr/bin/env python3
# Çakışma, katlanma, durdurucu, duvar ve gerilme denetimi.   python3 kontrol.py   (sonuç: kontrol_sonuc.txt)
from kasa import *; import glob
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
    for g in pl.polygons_full:
        a,b,c,d=g.bounds; u0=min(u0,a); u1=max(u1,c); xs=np.arange(a,c,.1)
        for x in xs: w=g.intersection(box(x,b-1,x+.1,d+1)).area; A+=w; Q+=w*(x+.05); I+=w*(x+.05)**2
    if A==0: return None
    for a,p,E in ek: x=float((W[:3,:3]@p+W[:3,3])[0]); A+=a*E; Q+=a*E*x; I+=a*E*x*x
    z=Q/A; return A,u1-u0,I-A*z*z,max(u1-z,z-u0)
if __name__=='__main__':
    z=hepsi(); C=z['cerceve']; cam=z['cam']; ay=lambda m:m.mirror([1,0,0]); hep=C+cam+ay(cam)
    for f in sorted(glob.glob(K+'stl/*.stl')): m=trimesh.load(f); y('su geçirmez: '+os.path.basename(f),m.is_watertight)
    y('çerçeve ve saplar tek parça',all(len(z[k].decompose())==1 for k in ('cerceve','sag_sap','sol_sap','sag_kapak','sol_kapak')))
    S={k:z[k+'_sap']+z[k+'_kapak'] for k in ('sag','sol')}; kam=z['kamera']+z['isik']+z['isik_led']; AD={'sag':'sağ','sol':'sol'}
    for k in S:
        v=max((hacim(yer(S[k],k,a),hep)+(hacim(yer(S[k],k,a),kam) if k=='sag' else 0),a) for a in range(0,AC[k]+1,3)); y(f'{AD[k]} sap 0..{AC[k]}° (3° adım): çerçeve, cam ve kameraya değmiyor',v[0]<.05,f'en çok {v[0]:.2f} mm³')
        a=next(q/4 for q in range(1,60) if hacim(yer(S[k],k,-q/4),C)>.02); y(f'{AD[k]} sap dışa açılınca durdurucuya dayanıyor',a<=2,f'{a}°'); g=yer(S[k],k,-a-1)^C; bb=g.bounding_box(); y(f'  dayanma yüzü yüksekliği ({AD[k]})',bb[4]-bb[1]>12,f'{bb[4]-bb[1]:.1f} mm')
    q=yer(S['sag'],'sag',AC['sag']); w=yer(S['sol'],'sol',AC['sol']); bos(f"iki sap katlıyken ({AC['sag']}°/{AC['sol']}°) birbirine değmiyor",q,w)
    y('  aradaki boşluk',None,f'{bosl(q,w):.2f} mm'); v=max(hacim(q,yer(S['sol'],'sol',a)) for a in range(0,AC['sol']+1,5)); y('sol sap, sağ sap katlıyken kapanabiliyor',v<.05,f'{v:.2f} mm³')
    A=range(0,91,10)
    with PP() as e: kb=list(e.map(kablo_yolu,A))
    ic=yer(z['kart'],'sag'); 
    for a,(P,R,L,r) in zip(A,kb):
        m=M(trimesh.creation.extrude_polygon(LineString(P).buffer(.06,cap_style='flat'),fpcEn-.2)).transform(np.array([[1,0,0,0],[0,0,-1,kamY+fpcEn/2-.1],[0,1,0,0.]])); sp=yer(S['sag']+z['kart'],'sag',a)
        t=hacim(m,C)+hacim(m,sp)+hacim(m,z['kamera']); y(f'kamera kablosu {a}°: sıkışmıyor, yarıçap ≥ 3 mm',t<.05 and R>=2.995,f'{t:.2f} mm³, en küçük R {R:.1f} mm, boy {L:.2f}')
    for a,b in (('kart','sag'),('kart_parca','sag'),('hoparlor','sag'),('cubuk_sag','sag'),('vida_sag','sag_kapak'),('pil','sol'),('cubuk_sol','sol'),('vida_sol','sol_kapak')): bos(f'{a}: {b} içinde çakışmıyor',z[a],S[b] if b in S else z[b])
    for k in S: bos(f'kapak yuvasında ({AD[k]})',z[k+'_sap'],z[k+'_kapak'])
    u=bosl(z['pil'],z['vida_sol']); y('kapak vidası pilden uzak',u>2,f'{u:.1f} mm'); u=bosl(z['kart'],z['vida_sag']); y('kapak vidası karttan uzak',u>1,f'{u:.1f} mm')
    u=bosl(z['pil'],z['sol_kapak']); y('pilin şişme payı (kapağa uzaklık)',u>.3,f'{u:.2f} mm')
    bos('kamera yuvasında',z['kamera'],C); bos('ışık çubuğu yuvasında',z['isik'],C); bos('cam kanalında',cam,C); 
    n_=z['R'][:3,2]; o_=z['R'][:3,3]; d8=[]
    for yn in (1,-1):
        g_=T(cam.translate(list(n_*1.0*yn))^C); A_=np.degrees(np.arctan2(g_.vertices[:,1]-o_[1],g_.vertices[:,0]-o_[0]))%360; d8.append(len(set((A_//15).astype(int))))
    y('cam çepeçevre iki yüzden tutuluyor',min(d8)>=22,f'24 dilimin {d8[0]} arkadan, {d8[1]} önden'); bos('kamera cama değmiyor',cam,z['kamera']+z['isik'])
    v=max(hacim(z['kamera'].translate([0,0,t]),C) for t in np.arange(0,12,1.)); y('kamera arkadan (sap sökükken) takılıyor',v<.05,f'{v:.2f} mm³')
    bos('kamera kapağı yuvasında',z['kamera_kapagi'],C+z['kamera']+yer(S['sag'],'sag',AC['sag']))
    P_=zk(kamX-kamMod/2,kamX+kamMod/2,kamY-kamMod/2,kamY+kamMod/2,kamZ,8.5); u=(P_.translate([.75,0,0])^C).volume()/(.6*kamMod*3.5); y('kamera cebinin dış duvarı ≥ 0.6 mm',u>.97,f'doluluk {u*100:.0f}%')
    n=z['R'][:3,2]; v=max(hacim(cam.translate(list(-n*t)),C) for t in np.arange(0,5,.4)); y('cam önden takılırken aşılacak dudak',None,f'{v:.0f} mm³ girişim')
    for k in S: bos(f'pimler sapta serbest ({AD[k]})',z['pim_'+k],yer(S[k],k)); v=hacim(z['pim_'+k],C); y(f'pimler çerçevede sıkı, 3 kaburga ({AD[k]})',.05<v<6,f'{v:.2f} mm³ ezilme')
    # duvarlar (dış yüzden içeri ışın)
    def duvar(m,sec,ad,sinir):
        t=T(m); np.random.seed(2); P,i=trimesh.sample.sample_surface(t,40000); N=t.face_normals[i]; k=sec(P,N); P,N=P[k],N[k]; h=t.ray.intersects_location(P-N*.02,-N,multiple_hits=False); d=np.linalg.norm(h[0]-P[h[1]],axis=1); y(f'duvar: {ad}',np.percentile(d,2)>=sinir-.03,f'en ince %2: {np.percentile(d,2):.2f} mm, sınır {sinir}')
    dis=lambda a,b:(lambda P,N:(N[:,1]<-.95)&(P[:,0]>a)&(P[:,0]<b)&(P[:,1]<2)&~((P[:,0]>dokS-dokB/2-1.5)&(P[:,0]<dokS+dokB/2+1.5)&(abs(P[:,2])<7))&(np.hypot(P[:,0]-mikS,P[:,2]-mikW)>1)&(np.hypot(P[:,0]-dokS+dokB/2+2,P[:,2])>1.3)&(np.hypot(P[:,0]-dokS-dokB/2-1.8,P[:,2])>1.3))
    duvar(z['sag_sap'],dis(11,56),'sağ sap dış yüzü (dokunma bölgesi dışında)',1.4); duvar(z['sag_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,1]<2)&(abs(P[:,0]-dokS)<13)&(abs(P[:,2])<5),'dokunma bölgesi',1.0)
    duvar(z['sag_sap'],lambda P,N:(abs(N[:,2])>.9)&(P[:,0]>17)&(P[:,0]<40)&(abs(P[:,2])>8)&(P[:,1]>2)&(P[:,1]<5),'sağ sap üstü ve altı',1.4)
    duvar(z['sol_sap'],lambda P,N:(N[:,1]<-.95)&(P[:,0]>11)&(P[:,0]<55)&(P[:,1]<2),'sol sap dış yüzü (pil önü)',.9); duvar(C,lambda P,N:abs(P[:,0])<9,'köprü',2.0)
    # gerilme: düz kiriş, menteşeden 100 mm geride yana 20 N
    F=20.; tab=[]; X=np.array([1.,0,0]); mc=T(C)
    def en(ad,adaylar):
        b=max((s for s in adaylar if s),key=lambda s:s[0]); tab.append((ad,b)); y('gerilme: '+ad,b[0]<=35,f'{b[0]:.0f} MPa; {b[1]}, alan {b[2]:.0f} mm², derinlik {b[3]:.1f} mm')
    def ger(m,o,n,kol,et,ek=(),v=(0,1.,0)): q=kesit(m,o,n,ek,v); return q and (F*kol*q[3]/q[2],et,q[0],q[1])
    en('köprü (kablo yolu açık)',[ger(mc,[x,0,0],X,100,f'x={x}') for x in range(-12,13,2)])
    en('cam üstü + altı',[ger(mc,[s*x,0,0],X,100,f'x={s*x}') for x in range(14,57,3) for s in (1,-1)])
    for k,s in (('sag',1),('sol',-1)):
        n=np.array([s*.707,0,.707]); en(f'köşe, {AD[k]}'+(' (kamera cebi açık)' if k=='sag' else ''),[ger(T(C^zk(*sorted((s*54,s*90)),-60,60,-60,60)),[s*x,0,zz],n,100,f'x={s*x}, z={zz}') for x in (60,62,64,66) for zz in (2,4,6)])
        p=me.PEN[k]/2; sb,cb=me.bantlar(k); zj=-me.ZJ[k]
        en(f'menteşenin çerçeve yanı, {AD[k]}',[ger(T(C^zk(*sorted((s*55,s*90)),-60,60,-60,60)),[0,0,zj-d],[0,0,1],100,f'pimin {d} mm önü') for d in (4,5,6,7)])
        # menteşe: moment = dış yüzlerin dayanması x pim; dayanma kolu temas şeridinin ortasından (0..2.6 mm derinlik)
        kol=me.UP-2.6/2; Pf=F*100/kol; b_s=sum(w1-w0 for w0,w1 in sb)-2*pimUc; b_c=sum(w1-w0 for w0,w1 in cb)-2*pimDis; bb=min(b_s,b_c)
        ez=Pf/(bb*me.PIM); go=Pf/(bb*2*(me.KR-me.PIM/2-.1)); y(f'menteşe, {AD[k]}: pim yatağı ezilmesi',ez<=35,f'{ez:.0f} MPa (pim yükü {Pf:.0f} N, boğum boyu {bb:.1f} mm)'); y(f'menteşe, {AD[k]}: boğum çekmesi',go<=35,f'{go:.0f} MPa'); y(f'menteşe, {AD[k]}: pim kesmesi (çelik)',Pf/2/(np.pi*me.PIM**2/4)<150,f'{Pf/2/(np.pi*me.PIM**2/4):.0f} MPa')
        tab+= [(f'pim yatağı ezilmesi, {AD[k]}',(ez,)),(f'boğum çekmesi, {AD[k]}',(go,))]
        ms=T(z[k+'_sap']); cz=lambda x:[(np.pi*cubD**2/4,np.array([x,kU-cubD/2-.08+egim*x,0.]),20.)]*2
        en(f'{AD[k]} sap, menteşenin arkası (dolu)',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in (5,7,9)])
        en(f'{AD[k]} sap, boş bölge (çubuklu, kapak katkısı yok)',[ger(ms,[x,0,0],X,100-x,f's={x}',cz(x),v=(0,0,1.)) for x in range(11,72,4)])
        en(f'{AD[k]} sap, kapağın arkası',[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in range(73,98,4)])
        tt=[ger(ms,[x,0,0],X,100-x,f's={x}',v=(0,0,1.)) for x in range(11,57,4)]; y(f'  {AD[k]} sap çubuksuz olsaydı',None,f'{max(q[0] for q in tt if q):.0f} MPa')
    so=sum(s.startswith('SORUN') for s in sat); y('SONUÇ',so==0,f"{sum(s.startswith('tamam') for s in sat)} tamam, {so} sorun")
    open(K+'kontrol_sonuc.txt','w').write('\n'.join(sat)+'\n')
