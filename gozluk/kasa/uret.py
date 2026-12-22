#!/usr/bin/env python3
# Her şeyi üretir: stl/, cam.svg ve görseller.   python3 uret.py [stl]   ("stl": görselsiz)
from kasa import *
from concurrent.futures import ThreadPoolExecutor
def katlama():      # README'deki katlama çizimi: sağ sapa kapak tarafından bakış, ölçüler kasa.py'den
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    e=fpcEn/2; y0=ky(fpcW); y1=ky(fpcW+SY); a0=-11.; f,ax=plt.subplots(2,2,figsize=(13,8.6),dpi=130)
    tg=np.tan(np.arctan2(SY,XA-XB)/2); au,aa,bu,ba=(XA+e*tg,y0-e),(XA-e*tg,y0+e),(XB+e*tg,y1-e),(XB-e*tg,y1+e)      # A ve B çizgilerinin üst/alt uçları
    ad=['1. Arkaya uzat. 1 numaralı kenar (kırmızı) ALTTA','2. A çizgisinden geri katla, %s mm yukarı kaydır'%f'{SY:.1f}'.replace('.',','),'3. B çizgisinden yine arkaya katla','4. 45° yukarı katla, üst kenardan aşağı sokete sok.\n1 numara MENTEŞE tarafında olmalı']
    for n,x in enumerate(ax.flat):
        x.add_patch(plt.Rectangle((0,0),30,kartH,fc='#dcefe0',ec='#15803d')); x.add_patch(plt.Rectangle((2.55,.7),15.5,4.9,fc='#c9ccd1',ec='#6b7280')); x.add_patch(plt.Rectangle((3,8.1),9,6.8,fc='#c9ccd1',ec='#6b7280')); x.text(7.5,12.2,'USB-C',ha='center',fontsize=9); x.text(-10.8,14.2,'< menteşe',fontsize=9); x.text(29.5,-3.6,'kulak >',ha='right',fontsize=9)
        P=lambda q,c,z:x.add_patch(plt.Polygon(q,fc=c,ec='#92400e',lw=1,alpha=.93,zorder=z)); kz=lambda p,q,z:x.plot([p[0],q[0]],[p[1],q[1]],c='#dc2626',lw=4,zorder=z,solid_capstyle='butt')
        # yeni kat altta kalır: ilk kat kapağa en yakın
        P([(a0,y0-e),au,aa,(a0,y0+e)],'#fbbf24',9); kz((a0,y0+e),aa,9.5)
        uc=lambda px,py,ex,ey,z:(x.add_patch(plt.Rectangle((px,py),ex,ey,fc='#1f2937',zorder=z)))
        if n==0: x.plot([XA+6,XA+6],[y0-e,y0+e],alpha=0); x.annotate('',(29,y0),(XA+1,y0),arrowprops=dict(arrowstyle='->',lw=2)); x.plot([au[0],aa[0]],[au[1],aa[1]],'k--',zorder=12); x.text(XA,y0+e+2,'A',ha='center',weight='bold',zorder=12)
        if n>=1: P([au,bu,ba,aa],'#fcd34d',7); kz(aa,ba,7.5)
        if n==1: x.annotate('',(-6,y1-e-.6),(XB,y1-e-.6),arrowprops=dict(arrowstyle='->',lw=2),zorder=12); x.plot([bu[0],ba[0]],[bu[1],ba[1]],'k--',zorder=12); x.text(XB,y1+e+3.6,'B',ha='center',weight='bold',zorder=12)
        if n==2: P([bu,(24,y1-e),(24,y1+e),ba],'#fde68a',5); kz(ba,(24,y1+e),5.5); x.plot([XC-e,XC+e],[y1+e,y1-e],'k--',zorder=12); x.text(XC+e+.6,y1-e-.7,'45°',weight='bold',zorder=12); x.annotate('',(29,y1),(24.5,y1),arrowprops=dict(arrowstyle='->',lw=2))
        if n==3:
            P([bu,(XC+e,y1-e),(XC-e,y1+e),ba],'#fde68a',5); P([(XC-e,y1+e),(XC+e,y1-e),(XC+e,-1.2),(XC-e,-1.2)],'#fef3c7',4); kz((XC-e,y1+e),(XC-e,-1.2),13); uc(XC-ucEn/2,-.2,ucEn,ucBoy,3); x.annotate('1',(XC-ucEn/2+.6,.6),(-4,-3),color='#dc2626',weight='bold',fontsize=14,arrowprops=dict(arrowstyle='->',color='#dc2626'),zorder=14); x.annotate('24',(XC+ucEn/2-.6,.6),(21,-3),weight='bold',fontsize=14,arrowprops=dict(arrowstyle='->'),zorder=14)
        x.set_title(ad[n],fontsize=11); x.set_xlim(-11.5,30.5); x.set_ylim(15.6,-4.6); x.set_aspect('equal'); x.axis('off')
    f.tight_layout(); f.savefig(K+'katlama.png'); print('katlama.png',flush=True)
def main():
    z=hepsi(); os.makedirs(K+'stl',exist_ok=True); C=z['cerceve']; ay=lambda m:m.mirror([1,0,0])
    # gerçek el yönüyle (yerles() sağ sapta aynalar), dış yüz tablada / kapakta iç yüz tablada
    import baski_testi as bt          # baskı yönü mentese ile aynı yoldan: gözlük ekseninden, aynalamadan
    yat=lambda m,y:bt.tabla(bt.yat_sap(me.yerles(m,y),y).rotate([0,0,90])); cer=C.transform(FL)
    ters=lambda m:bt.tabla(m.rotate([180,0,0]))
    cik=dict(cerceve=bt.tabla(bt.yat_cer(cer)),kamera_kapagi=bt.tabla(z['kamera_kapagi'].rotate([0,-90,0])),remi_nokta=yat(z['nokta'],'sol'),deneme_kopru=bt.tabla(bt.yat_cer((C^zk(-26,26,-60,60,-60,60)).transform(FL))))
    for y in ('sag','sol'): cik[y+'_sap']=yat(z[y+'_sap'],y); cik[y+'_kapak']=ters(yat(z[y+'_kapak'],y))
    # mentese.py testleri bizim parçaları okusun
    TD=ARA+'test/'; os.makedirs(TD,exist_ok=True); T(cer.simplify(.004)).export(TD+'cerceve_mentese.stl')
    for y in ('sag','sol'): T(me.yerles(z[y+'_sap'],y).simplify(.004)).export(TD+y+'_sap_dolu.stl')
    bt.D=TD; cik['deneme_mentese']=bt.denemeler()
    sn=kup(54,94,-9,20,-20,20); cik['deneme_kapak']=yat(z['sag_sap']^sn,'sag').translate([13,0,0])+ters(yat(z['sag_kapak']^kup(56,94,-9,20,-20,20),'sag')).translate([-13,0,0])
    for f in os.listdir(K+'stl'): os.remove(K+'stl/'+f)
    for a,m in cik.items():      # çok kısa kenarlar temizlenir, yazılan dosya geri okunup denetlenir
        for tol in (.004,.008,.012,.02):
            T(m.simplify(tol)).export(K+f'stl/{a}.stl'); t=trimesh.load(K+f'stl/{a}.stl')
            if t.is_watertight: break
        assert t.is_watertight and abs(t.volume-m.volume())<.004*m.volume(),a
    for a,m in cik.items(): assert len(m.decompose())==PARCA[a],(a,'parça sayısı',len(m.decompose()))
    print('stl:',*cik)
    for a in ('cerceve','sag_sap','sol_sap','sag_kapak','sol_kapak','deneme_kopru','deneme_kapak'): _,ilk,r=bt.asili(a,cik[a]); print('asılı',a,'ilk katman',ilk,'mm²; en büyükler (z, mm²):',[x[:2] for x in sorted(r,key=lambda x:-x[1])[:5]])
    q=z['cam2d']; X,Yk=np.array(q.exterior.coords).T; R=z['R']; dx,dy=R[0,3],R[1,3]; L=''
    for s in (1,-1): L+='<path d="M '+' L '.join(f'{s*(dx+a):.3f},{-(dy+b):.3f}' for a,b in zip(X[:-1],Yk[:-1]))+' Z" stroke="#ff0000" fill="none" stroke-width="0.1"/>\n'
    w,h,y0=2*(dx+X.max())+4,np.ptp(Yk)+4,-(dy+Yk.max())-2
    open(K+'cam.svg','w').write(f'<?xml version="1.0"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{w:.2f}mm" height="{h:.2f}mm" viewBox="{-w/2:.2f} {y0:.2f} {w:.2f} {h:.2f}">\n<title>Remi camlar, 2 mm (1:1)</title>\n{L}</svg>\n'); print('cam',np.ptp(X).round(1),np.ptp(Yk).round(1))
    if 'stl' in sys.argv: return
    sv=lambda n,m:T(m).export(ARA+n+'.stl')
    for n in ('cerceve','kamera','isik','kamera_kapagi','pim_sag','pim_sol'): sv(n,z[n])
    duz=lambda m,y:(lambda q:q.mirror([0,1,0]) if y=='sol' else q)(m.transform(np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0.]])))
    sv('camlar',z['cam']+ay(z['cam']))
    IC={'sag':['sag_sap','sag_kapak','kpim_sag','kart','kart_parca','kart_kablo','hoparlor'],'sol':['sol_sap','sol_kapak','kpim_sol','pil','nokta']}
    for y in IC:
        for n in IC[y]:
            sv('duz_'+n,duz(z[n],y))
            for k,(a,b) in {'0':(0,0),'1':(50,45),'2':(AC['sag'],AC['sol'])}.items(): sv(f'{n}_{k}',yer(z[n],y,a if y=='sag' else b))
    for k,a in (('0',0),('1',50),('2',90)): sv(f'kablo_{k}',kablo(a)[0]); sv(f'teller_{k}',top([egri(q[0],TELD,TEL['sag'][i][5],q[3],'sag') for i,q in ((i,tel('sag',i,a)) for i in range(2))]+[telf(i) for i in range(3)]))
    def g(ad,tur,boy,kam,k='0'):
        subprocess.run(['xvfb-run','-a','-s','-screen 0 2000x1400x24','openscad','-q','-o',K+ad+'.png','-D',f'g="{tur}"','-D',f'k="{k}"','--imgsize='+boy,'--colorscheme=Tomorrow','--camera='+kam,K+'gorunum.scad'],check=True); print(ad+'.png',flush=True)
    J=[('acik','acik','1600,1000','0,-52,0,65,0,215,400'),('onden','acik','1600,750','0,0,-1,90,0,180,230'),('yandan','acik','1600,700','0,-65,0,90,0,90,290'),('yari_katli','acik','1600,1000','0,-35,0,50,0,205,400','1'),
       ('katli','acik','1600,1000','0,-12,0,45,0,20,330','2'),('mentese','mentese','1400,1000','62,-15,11,55,0,-40,120','1'),('mentese_acik','mentese','1400,1000','62,-16,11,55,0,-55,120'),('mentese_disi','acik','1400,1000','66,-12,8,75,0,135,150'),
       ('kosealti','acik','1400,1000','60,-3,-12,80,0,150,90'),('ic','ic','1600,1000','66,-34,0,0,0,0,330'),('patlak','patlak','1800,1200','0,-55,0,60,0,205,520')]
    katlama()
    with ThreadPoolExecutor(4) as e: list(e.map(lambda j:g(*j),J))
main()
