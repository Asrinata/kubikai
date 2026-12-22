# Remi Gözlük kasa v6: ölçüler ve bütün parçalar.  pip install numpy scipy trimesh manifold3d shapely networkx rtree scikit-image
# Ön gövde: ../kasa_govde/on_govde.stl (Marius.Eder, CC BY 4.0, değiştirildi). Menteşe temeli: ../kasa_govde/mentese.py.
# Çerçeve eksenleri: x takanın SAĞI +, y yukarı, z arkaya. Sap yerel eksenleri: s derzden arkaya, u dış yüzden içe, w yukarı.
import os,sys,subprocess,numpy as np,trimesh,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from manifold3d import Manifold as Mf,Mesh,OpType
from scipy.interpolate import PchipInterpolator as Pc
K=os.path.dirname(os.path.abspath(__file__))+'/'; ARA=K+'.ara/'; os.makedirs(ARA,exist_ok=True)
sys.path.insert(0,K+'../kasa_govde'); import mentese as me
# ---------- KART (../pcb/uretim/gozluk_kart.step, 88358a1; kart_kontrol.py gerçek parçalarla dener). Kart ekseni: x menteşe ucundan arkaya, y üst kenardan aşağı ----------
kartB,kartH,kartT=46,14.5,.8; kartS=12.2; kartU=3.0; kartW=-.5     # başlangıcı (pimden), dış yüzünün derinliği, orta yüksekliği
kx=lambda x:kartS+x
ky=lambda y:kartW+kartH/2-y
SAKAK=[(2.5,18.1,.65,5.6,2.0),(3.0,12.0,8.05,14.9,3.16),(13.2,16.8,10.4,13.2,.98),(20.3,24.3,8.3,13.3,1.75),(27.1,46,.7,13.8,3.0),(.65,1.6,9.1,10.9,.8)]   # soket, USB-C, mikrofon, amfi, modül, LED: x0,x1,y0,y1,yükseklik
DISY=[(.5,41.5,5.2,12.9,1.45)]                                     # dış yüz parçaları (SOT-23-5 en çok 1,45)
SOT=[(107.75,10.35),(104.3,10.35),(122.31,10.1),(133.2,2.95)]             # dış yüzdeki yüksek yongalar (x-100, y): tabanda yerel cep (duvar 1,1 mm kalır), gerçek parçayla en az 0,3 mm boşluk
usbS=kx(7.5); usbB,usbH=9.6,4.0
mikS,mikW,mikD=kx(14.3),ky(11.8),1.2
DOK=(kx(.9),kx(25.9),ky(3.1),ky(.15))                              # dokunma folyosunun gözü (s0,s1,w0,w1)
kabTas=1.5                                                          # kamera kablosunun üst kenardan taşması
pilB,pilH,pilT=45,12,5; pilU=1.4; pilS=12.2
hopB,hopH,hopT=15,11,3.5; hopS=65.4
# ---------- KAMERA: OV2640, 24 pin, 75 mm kablo, küçük mercek. Ölçüler satıcı fotoğrafından (±0,3 mm); GELİNCE KUMPASLA ÖLÇ ----------
kamD,kamMod,kamTab,kamBoy,fpcEn,isikD=7.0,8.8,3.0,5.5,6.4,2.0
fpcT,fpcBoy,ucEn,ucBoy=.12,68.,12.8,4.8                    # şerit kalınlığı, gövde kenarından uca boyu, sert ucun eni ve boyu
fpcW=0.                                                    # şerit menteşe penceresinin ortasında; pil telleri üstünde, LED teli altında
kamX,kamY,kamZ=65.3,me.Y0+fpcW,5.1                              # kamZ: taban ön yüzü
isikX,isikY=65.6,5.3
# ---------- menteşe: ölçüler mentese.py'de, burada değiştirilmez ----------
me.K=K+'../kasa_govde/'; me.H0=21.0; me.PEN['sag']=9.1                        # H0: 19,5 yerine 21; USB ağzının çevresinde duvar kalınlaşsın. PEN: 8,7 yerine 9,1; 8,8'lik kamera boğumların arasından geçsin
TAMK=(11.9,33.0)                                           # sağ kapak burada (USB ve soket boyu) duvarın içine oturur, duvar tam kalınlıkta kalır
AC={'sag':90,'sol':85}                                     # katlanma açıları
# ---------- sap ----------
Ts,dw,yw,padW=8.0,1.5,1.4,1.0; kU=7.0                      # kU: kapağın oturduğu yüz
PERDE=.3; KAPB=.25; rim=.75; egim=0.
SON={'sag':58.7,'sol':57.7}; KAPS={'sag':89.2,'sol':66.5}; PIMS={'sag':[61.9,84.4],'sol':[62.4]}; PIMU=5.0   # PIMS: kapağı kilitleyen filament pimler (alttan girer)
ARKA=.6; KAB=2.0; CAM_KAL,CAM_BIN,CAM_PAY=2.0,.85,.12

def M(t): return me.man(t.vertices,t.faces)
def T(m):
    q=m.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts),process=False); return t
def top(l): return Mf.batch_boolean(list(l),OpType.Add)
def hacim(a,b): return (a^b).volume()
kup=lambda s0,s1,u0,u1,w0,w1:Mf.cube([s1-s0,u1-u0,w1-w0]).translate([s0,u0,w0])
def sk(m): return m.transform(np.array([[1,0,0,0],[egim,1,0,0],[0,0,1,0.]]))        # sap dışı 1.1° içe eğik: iç düzen de öyle
def pr(p,u0,u1):                                                                     # (s,w) çokgeni, u boyunca
    return top(M(trimesh.creation.extrude_polygon(q,u1-u0)).transform(np.array([[1,0,0,0],[0,0,1,u0],[0,1,0,0.]])) for q in getattr(p,'geoms',[p]) if q.area>.01)
def us(s,w,r,u0,u1,r2=None): return Mf.cylinder(u1-u0,r,r if r2 is None else r2,40).transform(np.array([[1,0,0,s],[0,0,1,u0],[0,1,0,w]],float))
FL=np.array([[-1,0,0,0],[0,1,0,0],[0,0,-1,0.]])                                      # mentese.py ekseni <-> bizimki
def yer(m,yan,kat=0): return me.yerles(me.don(m,kat) if kat else m,yan).transform(FL)
def ters(m,yan): return me.yerles_ters(m.transform(FL),yan)

# ===================== SAPLAR =====================
def bicim(yan):          # s, yükseklik, kalınlık, orta, köşe üssü
    H={'sag':17.5,'sol':15.0}[yan]; H0=me.H0; d=me.DERZ
    x=yan=='sag'
    D=np.array([(d,0,H0,Ts),(12,0,H0+(.7 if x else 0),Ts),(17,0,H0+(1.0 if x else -.3),Ts),(33,0,20.8 if x else 17.4,Ts),(62,-.2,H+(.5 if x else 0),Ts),(82,-1.0,15.5 if x else 13.6,Ts),(88,-1.6,14.0 if x else 12.8,7.9),(99,-3.6,11.8,6.4),(111,-8.4,10.4,5.2),(125,-18.9,9.6,4.4),(137,-32,8.4,4.0)])
    q=np.r_[np.linspace(d,130,150),137-7*(1-np.linspace(0,1,30)[1:])**2]; W,h,t=(Pc(D[:,0],D[:,i])(q) for i in (1,2,3))
    a=-np.arctan(np.gradient(W,q)); from scipy.ndimage import gaussian_filter1d as gf; a[:-29]=gf(a,3)[:-29]
    e=.5-.17*np.clip((q-12)/12,0,1)+.17*np.clip((q-84)/22,0,1); c=np.clip((137-q)/6,0,1); c=np.sqrt(np.clip(1-(1-c)**2,.03,1))
    return q,h*c,t*c,W,a,e
def sap_dis(yan):
    q,h,t,W,a,e=bicim(yan); n=128; V=[]; F=[]
    for i in range(len(q)):
        u,w=me.halka(h[i],t[i],t[i]/2,n,e[i]); V.append(np.c_[q[i]+w*np.sin(a[i]),u,W[i]+w*np.cos(a[i])])
        if i: k=np.arange(n); A=(i-1)*n+k; Bb=(i-1)*n+(k+1)%n; F+=np.c_[A,Bb,A+n].tolist()+np.c_[Bb,Bb+n,A+n].tolist()
    l=(len(q)-1)*n; F+=[[0,k+1,k] for k in range(1,n-1)]+[[l,l+k,l+k+1] for k in range(1,n-1)]
    m=trimesh.Trimesh(np.vstack(V),F,process=False); m.invert() if m.volume<0 else None; return M(m)
def siluet(yan):
    q,h,t,W,a,_=bicim(yan); k=q<100; q,h,W,a=q[k],h[k],W[k],a[k]
    return Polygon(np.r_[np.c_[q+h/2*np.sin(a),W+h/2*np.cos(a)],np.c_[q-h/2*np.sin(a),W-h/2*np.cos(a)][::-1]]).union(box(-9,-me.H0/2,1,me.H0/2)).buffer(0)
def bogumlu(g,yan):      # menteşe kesimleri mentese.py: sap() içinden; yalnız dış gövde bizimki
    l=me.loft; me.loft=lambda k:g if len(k)>9 else l(k)
    try: return me.sap(yan)
    finally: me.loft=l
def ayw(m,k): return m if k>0 else m.mirror([0,0,1])
def kapak2d(yan,g=0):
    s=siluet(yan).buffer(-rim-g,join_style='mitre'); p=me.PEN[yan]/2
    if yan=='sag': s=s.difference(box(TAMK[0]-g,ky(-kabTas)+.35-g,TAMK[1]+g,30)).difference(box(TAMK[0]-g,-30,TAMK[1]+g,ky(14.9)-.05+g))
    return unary_union([s.intersection(box(9.6+g,-30,KAPS[yan]-g,30)),box(PERDE if g else 3.9,-p+.15,12,p-.15) if g else box(3.9,-p,12,p)])
def usb(): b=box(-(usbB-2.4)/2,-(usbH-2.4)/2,(usbB-2.4)/2,(usbH-2.4)/2).buffer(1.2); return M(trimesh.creation.extrude_polygon(b,9)).translate([usbS,kartU+kartT+1.66,-15])
def izgara(): return top([us(hopS+hopB/2+i*2.4,-.7+j*2.4,.65,kU-1,12) for i in range(-2,3) for j in (-1,0,1)])
def tirnak(yan,g=0):     # kapağın önündeki iki 45° kama kanca, sapın dolu önüne girer (iki parçada da desteksiz basılır)
    p=me.PEN[yan]/2; w0=max(p+.9,4.9); u0=kU+.08; q=Polygon([(9.85,u0+.12),(9.85,u0),(8.1,u0-1.75),(8.1,u0-2.55),(10.2,u0-2.55),(11.6,u0-1.15),(11.6,u0+.12)])
    if g: q=q.buffer(g,join_style='mitre').union(box(9.6,u0-2.55-g,12.3,20))
    e=lambda w:M(trimesh.creation.extrude_polygon(q,2.4+2*g)).translate([0,0,w])
    return e(w0-g)+e(-w0-2.4-g)
def dil(yan,g=0):        # kapağın altındaki kilit dilleri ve pim delikleri
    return top([kup(x-2.6-g,x+2.6+g,PIMU-1.9-g,20 if g else kU+.2,-3-g,3+g) for x in PIMS[yan]])
def pimyol(yan,d,a=-20,b=5.2): return top([Mf.cylinder(b-a,d/2,d/2,40).translate([x,PIMU,a]) for x in PIMS[yan]])
def kpim(yan): h=[float(siluet(yan).intersection(LineString([(x,-30),(x,30)])).bounds[1])+.5 for x in PIMS[yan]]; return [Mf.cylinder(5.0-q,me.FIL/2,me.FIL/2,32).translate([x,PIMU,q]) for x,q in zip(PIMS[yan],h)]
def bosluk(yan):
    si=siluet(yan); ic=si.buffer(-yw,join_style='mitre'); L=[]; p=me.PEN[yan]/2
    def oyuk2(q,taban=dw,rB=1.1):
        for i in range(6):
            z0=rB*i/6; zm=z0+rB/12; L.append(pr(q.buffer(-(rB-np.sqrt(rB**2-(rB-zm)**2)),join_style='mitre'),taban+z0,taban+z0+rB/6+.01))
        L.append(pr(q,taban+rB,20))
    if yan=='sag':
        us_,al=kartW+kartH/2,kartW-kartH/2
        oyuk2(ic.intersection(box(kartS-.3,al-.15,SON[yan],us_+.15)),rB=.8); oyuk2(ic.intersection(box(kartS-.3,al,kx(20),us_+kabTas+.1)),rB=.8)      # soket boyunca yüksek: kablo üstten taşar
        L.append(kup(usbS-4.9,usbS+4.9,kartU+kartT-.1,20,al-.6,al+1)); L.append(usb())
        oyuk2(box(hopS-.2,-.7-hopH/2-.2,hopS+hopB+.2,-.7+hopH/2+.2),rB=.2)
        L.append(kup(DOK[0],DOK[1],padW,9,DOK[2],DOK[3])); L.append(kup(SON[yan]-1,hopS+1,4.2,9,-2.6,-.4)); L.append(us(mikS,mikW,.5,-1,dw+1,.5))
        for a,b in SOT: L.append(kup(kx(a-100-.4),kx(a-100+3.3),1.1,2,ky(b+3.2),ky(b-.4)))
        for x in (hopS+hopB/2+i*2.4 for i in range(-2,3)): L.append(kup(x-.6,x+.6,dw+hopT+.3,kU-.4,-14,-5))
        for x in (DOK[0]+.8,DOK[1]+1.8): L.append(us(x,(DOK[2]+DOK[3])/2-1,1.1,-.3,.35,.7))
        w0,w1=al,us_                                                                                   # dayamalar: bakırsız kenarlar ve orta ön
        day=top([kup(kx(x)-1.2,kx(x)+1.2,0,kartU,w1-.45,14) for x in (31,44)]+[kup(kx(x)-1.2,kx(x)+1.2,0,kartU,-14,w0+.45) for x in (22,44)]+[kup(kx(-.3),kx(.42),0,kartU,-1.2,2.2)])
        day+=top([kup(kx(46)+.3,62,0,4.4,w1-3.5,14),kup(kx(46)+.3,62,0,4.4,-14,w0+3.5)])
    else:
        oyuk2(ic.intersection(box(pilS-.4,-pilH/2-.15,SON[yan],pilH/2+.15))); L.append(kup(pilS-.3,pilS+pilB+.4,pilU,9,-pilH/2-.15,pilH/2+.15))
        day=top([ayw(kup(x-1.3,x+1.3,0,5,pilH/2+.15,14),k) for x in (15,27,39) for k in (1,-1)])
    L.append(kup(4.5,12,me.DERI,20,-p,p))                                                                  # pencereden göze kablo yolu
    return top(L)-day
def saplar(yan):
    dis=sap_dis(yan); p=me.PEN[yan]/2
    k=[bosluk(yan),pr(kapak2d(yan),kU,20),tirnak(yan,.3),dil(yan,.3),pimyol(yan,1.95),pimyol(yan,1.1,0,20)]
    if yan=='sol': k+=[logo(),nokta(.1)]
    g=bogumlu(dis,yan)-sk(top(k)); g=max(g.decompose(),key=lambda q:q.volume())
    ka=sk(pr(kapak2d(yan,KAPB),kU+.08,20))^dis; ka=ka+sk(tirnak(yan))+(dil(yan)^dis)
    if yan=='sag':
        w0,w1=kartW-kartH/2,kartW+kartH/2; y0=kartU+kartT+.08
        ka=ka+sk(top([kup(kx(26.15)-.35,kx(26.15)+.35,y0,kU+.2,w1-1.5,w1),kup(kx(26.15)-.35,kx(26.15)+.35,y0,kU+.2,w0,w0+1.5)]))-sk(usb()+izgara()+kup(8,kx(19.5),kU-.01,kU+.45,-4.7,4.7)+kup(kx(1.5),kx(19.5),kU-.01,kU+.45,ky(12.9),ky(-1.6)))   # kablonun USB üstünden geçişi
    ka=ka-pimyol(yan,2.25,-20,20)
    return g,max(ka.decompose(),key=lambda q:q.volume())
LS,LW=79,-.8
def logo():
    f=ARA+'logo.stl'
    if not os.path.exists(f): subprocess.run(['openscad','-q','-o',f,K+'logo.scad'],check=True)
    return M(trimesh.load(f)).transform(np.array([[1,0,0,LS],[0,0,1,-1.0],[0,1,0,LW]],float))
def nokta(pay=0): return us(LS+19.3/22*7,LW+14.8/22*7-.35*7,2.6/22*7+pay-.05,-1 if pay else .02,.9)

# ===================== ÖN GÖVDE =====================
_blok=me.blok
def blok(yan):           # köşe öne doğru dolgun: kamera modülünün dışında duvar kalsın (iki köşe aynı görünsün)
    z=me.ZJ[yan]; o=-4.4; m=z+4.5
    return np.vstack([_blok(yan),[(o,.35,6),(o,.35,-4.6),(o,4.2,-7.6),(o,8,-7.6),(o,8,6),(m,.35,6),(m,.35,-5.2),(m,4.2,-8.6)]])
me.blok=blok
_kose=me.kose
me.kose=lambda yan,t:_kose(yan,t)^kup(-60,20,-20,40,-16.5,20)      # yumuşatma alt çerçeveye inmesin, iz bırakmasın
def cam_duzlemi(g):
    c=np.array([36.5,0.])
    for _ in range(3):
        p=[]
        for a in np.radians(np.arange(0,360,4)):
            v=g.section(plane_origin=[*c,0],plane_normal=[-np.sin(a),np.cos(a),0]).vertices; r=(v[:,:2]-c)@[np.cos(a),np.sin(a)]; v=v[r>5]; p.append(v[np.argmin(r[r>5])])
        p=np.array(p); c=(p[:,:2].max(0)+p[:,:2].min(0))/2
    q=np.linalg.lstsq(np.c_[p[:,:2]-c,np.ones(len(p))],p[:,2],rcond=None)[0]
    n=np.array([-q[0],-q[1],1]); n/=np.linalg.norm(n); X=np.array([1,0,q[0]]); X/=np.linalg.norm(X)
    R=np.eye(4); R[:3,0]=X; R[:3,1]=np.cross(n,X); R[:3,2]=n; R[:3,3]=[*c,q[2]]; return R
def delik(gl,z):
    s=gl.section(plane_origin=[0,0,z],plane_normal=[0,0,1]); P=[Polygon(d[:,:2]).buffer(0) for d in s.discrete if len(d)>8]
    return min((q for q in P if q.contains(Point(0,0))),key=lambda q:q.area)
def ortala(t,x,h):       # x kesitinde h noktasına en yakın, yüzeyden en az 2 mm içeride duran kablo ekseni
    s=t.section(plane_origin=[x,0,0],plane_normal=[1,0,0]); P=max((Polygon(d[:,1:]).buffer(0) for d in s.discrete),key=lambda q:q.centroid.y+(0 if q.area<25 else 99)*(q.centroid.x>0))
    d=KAB/2+2.2
    while P.buffer(-d).is_empty: d-=.1
    q=shapely.ops.nearest_points(P.buffer(-d),Point(h[1],h[2]))[0]; return [x,q.x,q.y]
def prizma(p,z0,z1): return M(trimesh.creation.extrude_polygon(p,z1-z0)).translate([0,0,z0])
def yol(P,d):
    s=[Mf.sphere(d/2,20).translate(list(map(float,p))) for p in P]; return top(Mf.batch_hull([a,b]) for a,b in zip(s,s[1:]))
def zk(x0,x1,y0,y1,z0,z1): return Mf.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])
def zs(x,y,r,z0,z1,r2=None): return Mf.cylinder(z1-z0,r,r if r2 is None else r2,64).translate([x,y,z0])
def kamera_kes():
    h=kamMod/2+.2
    return top([zs(kamX,kamY,kamD/2+.15,kamZ-3,30-17),zs(kamX,kamY,kamD/2+.55,-4,kamZ-2.4,kamD/2+.15),zk(kamX-h,kamX+h,kamY-me.PEN['sag']/2,kamY+me.PEN['sag']/2,kamZ,kamZ+9),
      zs(isikX,isikY,isikD/2+.05,-10,7.6),zk(isikX-1.6,isikX+1.6,isikY-1.2,kamY-h+.1,7.5,9.6)])
def on_govde():
    t=trimesh.load(K+'../kasa_govde/on_govde.stl'); t.merge_vertices(); t=me.duzle(t); g=t.copy()
    q=np.clip(-t.vertex_normals[:,2],0,1); t.vertices[:,2]-=ARKA*q*q*(3-2*q)      # arka yüz kalınlaştırması: cam kanalının götürdüğünü geri verir
    g.apply_transform(np.vstack([FL,[0,0,0,1]])); c=me.cerceve(t).transform(FL); assert len(c.decompose())==1
    from manifold3d import JoinType
    S=c.slice(1.2); c=c+top(Mf.extrude(S.offset(-(1.2-z)*1.0,JoinType.Round),.06).translate([0,0,z]) for z in np.arange(0,1.19,.06))      # ön kenarın ilk 1,2 mm'si en az 45°: tablada desteksiz
    R=cam_duzlemi(g); gl=g.copy(); gl.apply_transform(np.linalg.inv(R)); a=CAM_KAL/2+.1
    ac=unary_union([delik(gl,z) for z in (-a,a)]).buffer(-.5).buffer(.5); kanal=ac.buffer(CAM_BIN); n=8
    tf=t.copy(); tf.apply_transform(np.vstack([FL,[0,0,0,1]]))
    k=[prizma(kanal,-a,a)]+[prizma(ac.buffer(.35+.4*i/(n-1)),-a-(i+1)*.35,-a-i*.35+.01) for i in range(n)]+[prizma(ac.buffer(.75),-a-20,-a-n*.35+.01)]
    k+=[prizma(ac.buffer(CAM_BIN*(1-(i+.5)/6)),a+i*CAM_BIN/6-.01,a+(i+1)*CAM_BIN/6) for i in range(6)]      # arka dudak 45°: desteksiz basılır
    yer_=Polygon([(-20.5,10.5),(-20.5,40),(21,40),(21,11)])                                       # camın üst kenarının ardında saklı kablo yolu, tavanı 45°
    for i in range(7):
        w=1.25-max(0,i-1)*.15; u_=ac.buffer(CAM_BIN+w).difference(ac).intersection(yer_); u_=max(getattr(u_,'geoms',[u_]),key=lambda q:q.area); k.append(prizma(u_,-a if i==0 else a-.9+(i-1)*.15-.01,a-.9+i*.15))
    D=lambda v:(R@np.r_[v,1])[:3]; ol=np.array(ac.buffer(CAM_BIN+.55).exterior.coords); yo=lambda x:ol[(abs(ol[:,0]-x)<.8)&(ol[:,1]>0)][:,1].mean()
    ic,ds=D([-20,yo(-20),0]),D([20.3,yo(20.3),0]); lens=top(k).transform(R[:3]); kop=yol([ic]+[ortala(tf,x,ic) for x in range(13,-1,-1)],KAB)
    sagy=yol([ds,[62.3,17.0,6.8],[62.6,16.7,8.2],[64.2,15.0,9.2]],KAB); soly=yol([ds,[62.6,16.2,8.2],[65.2,13.2,12.5],[66,11.6,16]],KAB)
    ay=lambda m:m.mirror([1,0,0]); c=c-lens-ay(lens)-kop-ay(kop)-sagy-ay(soly)-kamera_kes()-top(telf(i,1.15) for i in range(3))
    c=max(c.decompose(),key=lambda q:q.volume()); cam=kanal.buffer(-CAM_PAY).simplify(.02)
    return dict(cerceve=c,cam=prizma(cam,-CAM_KAL/2,CAM_KAL/2).transform(R[:3]),cam2d=cam,ac=ac,R=R)

# ===================== ZARFLAR =====================
def zarflar():
    h=kamMod/2; Z=lambda x0,x1,y0,y1,u0,u1:kup(kx(x0),kx(x1),u0,u1,ky(y1),ky(y0))
    z=dict(kart=sk(Z(0,kartB,0,kartH,kartU,kartU+kartT)),kart_parca=sk(top([Z(*q[:4],kartU+kartT,kartU+kartT+q[4]) for q in SAKAK]+[Z(*q[:4],kartU-q[4],kartU) for q in DISY])),
      kart_kablo=top(m for _,m in serit()),
      hoparlor=sk(kup(hopS,hopS+hopB,dw+.02,dw+hopT,-.7-hopH/2,-.7+hopH/2)),pil=sk(kup(pilS,pilS+pilB,pilU+.05,pilU+.05+pilT,-pilH/2,pilH/2)),
      nokta=sk(nokta()),kamera=zs(kamX,kamY,kamD/2,kamZ-(kamBoy-kamTab)+.02,kamZ+.1)+zk(kamX-h,kamX+h,kamY-h,kamY+h,kamZ+.02,kamZ+kamTab),isik=zs(isikX,isikY,isikD/2,1.4,7.5),
      isik_led=zk(isikX-.8,isikX+.8,isikY-.8,isikY+.8,7.6,8.5))
    for y in ('sag','sol'): z['pim_'+y]=yer(me.pim(y)+me.pim(y,-1),y); z['kpim_'+y]=top(kpim(y))
    return z
# ---- kamera kablosu: menteşede iki ucu tutulu, sabit boylu eğri; en az bükülen hali aranır ----
KD,KD2,KG,KU_,KE=.6,-1.66,1.9,14.6,1.6        # eksenin dışına kaçıklık, çerçevede tutulduğu yer, sapta tutulduğu yer, fazla boy
def kablo_yolu(kat,d=None,ex=None,g=KG,d2=None,U=KU_,ic=-1.36,dis=3.7,son=-1.68):      # ic/dis: eksene göre izinli aralık (şakak/dış yan); son: s>8'de kapağın girintisi
    from scipy.interpolate import BSpline
    from scipy.optimize import minimize
    d=KD if d is None else d; ex=KE if ex is None else ex; d2=KD2 if d2 is None else d2; t=-np.radians(kat); dn=np.array([np.sin(t),np.cos(t)]); do=np.array([np.cos(t),-np.sin(t)]); L0=g+U+ex
    A=np.array([d,-g]); Dd=U*dn+d2*do; kn=np.r_[[0]*5,.5,[1]*5]
    eg=lambda p:BSpline(kn,np.array([A,A+[0,abs(p[0])],p[1:3],p[3:5],Dd-abs(p[5])*dn,Dd]),4)(np.linspace(0,1,120))
    def met(P): e=np.diff(P,axis=0); L=np.hypot(*e.T); h=np.unwrap(np.arctan2(e[:,1],e[:,0])); return L.sum(),np.abs(np.diff(h))/((L[1:]+L[:-1])/2)
    def f(p):
        P=eg(p); L,c=met(P); u=P@dn; v=P@do; m=u>PERDE-.1; k=u<0
        return (c**8).mean()**.125*10+60*(L-L0)**2+20*((np.clip(np.where(u[m]<8.2,ic,son)-v[m],0,9)**2).sum()+(np.clip(v[m]-np.where(u[m]<11.9,dis,max(1.,d2)),0,9)**2).sum()+(np.clip(P[k,0]-dis,0,9)**2).sum()+(np.clip(-g-P[:,1],0,9)**2).sum())
    b=None
    for s in range(6):
        r=minimize(f,np.r_[2,[d,1]+np.random.default_rng(s).normal(0,1,2),4*dn+[0,1]+np.random.default_rng(s+9).normal(0,1,2),4],method='Nelder-Mead',options=dict(maxiter=3000,maxfev=3000))
        if b is None or r.fun<b.fun: b=r
    P=eg(b.x); L,c=met(P); x0,z0=me.XD-me.UP,-me.ZJ['sag']; ka=kamZ+kamTab+.1; R=1.5; r=(z0-g-R-ka)/2; xs=kamX-kamMod/2+r+.1
    S=[[kamX,ka],[xs,ka]]+[[xs-r*np.sin(q),ka+r-r*np.cos(q)] for q in np.linspace(.3,np.pi,9)]+[[x0+d-R+R*np.sin(q),ka+2*r+R-R*np.cos(q)] for q in np.linspace(0,np.pi/2,7)]
    return np.vstack([np.array(S),P[1:]+[x0,z0]]),1/c.max(),L,r
def kablo(kat):
    P,R,L,r=kablo_yolu(kat); m=M(trimesh.creation.extrude_polygon(LineString(P).buffer(fpcT/2,cap_style='flat'),fpcEn))
    return m.transform(np.array([[1,0,0,0],[0,0,-1,kamY+fpcEn/2],[0,1,0,0.]])),R
# ---- şeridin sapta kalan, hareketsiz kısmı: fazla boy soketin üstünde yassı Z, sonra 45° yukarı, üst kenardan aşağı sokete ----
UL,XA,XB,XC,SY=7.26,17.0,7.6,10.3,3.9      # UL: ilk katın u'su; XA/XB: kartta geri katlama yerleri; XC: soket ortası; SY: geri katta yukarı kayma
def serit():                               # (ad, katı) listesi, sap ekseninde
    t=fpcT; e=fpcEn/2; w0=fpcW; w1=fpcW+SY; o=[]
    lev=lambda pts,u:Mf.hull_points(np.array([(kx(a),v,b) for a,b in pts for v in (u-t/2,u+t/2)],float))
    te=np.arctan2(SY,XA-XB); tg=np.tan(te/2)                                                          # geri kat te kadar yukarı eğik; A ve B çizgileri birbirine koşut
    def kat(x,wa,ua,ub,yon,fi=te/2):       # (x,wa) noktasından geçen, dikeyden fi eğik çizgide 180° kat
        R=(ua-ub)/2; n=2*e/np.cos(fi); c=(Mf.cylinder(n,R+t/2,R+t/2,48)-Mf.cylinder(99,R-t/2,R-t/2,48,True))^kup(0,9,-9,9,-9,99); c=c if yon>0 else c.mirror([1,0,0]); return c.translate([0,0,-n/2]).rotate([0,np.degrees(fi),0]).translate([kx(x),(ua+ub)/2,wa])
    ciz=lambda x,wa:[(x+k*e*tg,wa+k*e) for k in (-1,1)]; ara=lambda f:[(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f) for p,q in zip(ciz(XA,w0),ciz(XB,w1))]
    egik=lambda A,ua,Bb,ub:Mf.hull_points(np.array([(kx(a),u+k,b) for L,u in ((A,ua),(Bb,ub)) for a,b in L for k in (-t/2,t/2)],float))
    b0=KU_-kartS-.01; u2=UL-t-.02; u3=u2-t-.02
    o.append(('1. kat',lev([(b0,w0-e),(b0,w0+e),*ciz(XA,w0)],UL))); o.append(('A katı',kat(XA,w0,UL,UL-1.0-t,1)))
    o.append(('2. kat ön',egik(ara(0),UL-1.0-t,ara(.35),u2))); o.append(('2. kat',lev([*ara(.35),*ara(1)],u2)))
    o.append(('B katı',kat(XB,w1,u2,u2-1.02,-1))); o3=[(XB+1.4+k*e*tg,w1+k*e) for k in (-1,1)]
    o.append(('3. kat ön',egik(ciz(XB,w1),u2-1.02,o3,u3)))
    o.append(('3. kat',lev([o3[0],o3[1],(XC-e,w1-e),(XC+e,w1+e)],u3)))      # 45° kat çizgisi: (XC-e,alt) -> (XC+e,üst)
    u4=u3-1.0; R=(u3-u4)/2; k=Mf.cylinder(2*e*2**.5,R+t/2,R+t/2,48)-Mf.cylinder(99,R-t/2,R-t/2,48,True); k=(k^kup(0,9,-9,9,-9,99)).translate([0,0,-e*2**.5]).rotate([0,45,0]).translate([kx(XC),(u3+u4)/2,w1]); o.append(('45° kat',k))
    ut=ky(-.6); o.append(('yukarı',lev([(XC-e,w1-e),(XC-e,w1+e),(XC+e,w1+e),(XC-e,ut),(XC+e,ut)],u4)))
    us_=kartU+kartT+1.0; R=(u4-us_)/2; k=(Mf.cylinder(2*e,R+t/2,R+t/2,48)-Mf.cylinder(99,R-t/2,R-t/2,48,True)).rotate([0,90,0])^kup(-99,99,-9,9,0,9); o.append(('üst kat',k.translate([kx(XC-e),(u4+us_)/2,ut])))
    o.append(('sokete iniş',lev([(XC-e,ut),(XC+e,ut),(XC-e,ky(.3)),(XC+e,ky(.3))],us_))); o.append(('sert uç',kup(kx(XC-ucEn/2),kx(XC+ucEn/2),us_-.15,us_+.15,ky(4.6),ky(4.6-ucBoy))))
    return o
def serit_boyu():                          # gövde kenarından sert ucun ucuna, orta çizgi boyunca
    P,_,_,_=kablo_yolu(0); L=np.hypot(*np.diff(P,axis=0).T).sum()-kamMod/2; t=fpcT; u2=UL-t-.02; u3=u2-t-.02; u4=u3-1.0; w1=fpcW+SY
    return L+(kx(XA)-KU_)+np.pi*(1+t)/2+np.hypot(XA-XB,SY)+np.pi*1.02/2+(XC-XB)+np.pi*(u3-u4)/2+(ky(-.6)-w1)+np.pi*(u4-kartU-kartT-1.0)/2+5.2
# teller: şeridin altında, pencerede. (ad, w, menteşede eksenden kaçıklık, sapta u, bittiği s)
TELD=.8; TEL={'sag':[('pil + ve - (üst üste)',3.85,.6,2.7,11.6,1.7),('LED +',-3.85,.4,3.2,11.6,TELD)],'sol':[('pil +',.5,.4,3.6,11.6,TELD),('pil -',-.5,.4,3.6,11.6,TELD)]}
def egri(P,en,t,w,yan):                     # menteşede çerçeveye bağlı yerel eksendeki (s,u) eğrisinden katı, gözlük ekseninde
    return yer(M(trimesh.creation.extrude_polygon(LineString(P).buffer(t/2,cap_style='flat'),en)).transform(np.array([[1,0,0,0],[0,1,0,0],[0,0,1,w-en/2]],float)),yan)
def tel(yan,i,kat,ex=.9):                  # menteşedeki tel: (s,u) eğrisi, en küçük yarıçap, boy, yükseklik
    _,w,d,u,U,t=TEL[yan][i]; P,R,L,_=kablo_yolu(kat,d,ex,2.2,me.UP-u,U,-1.4+t/2+.05,me.UP-me.DERI-t/2-.05,-1.4+t/2+.05); R-=(t-TELD)/2
    P=P[-119:]-[me.XD-me.UP,-me.ZJ['sag']]; return np.c_[P[:,1],me.UP-P[:,0]],R,L,w
TELF=[[(61.9,17.1,7.4),(62.4,16.5,8.7),(64.2,15.35,9.9)],[(62.8,16.9,7.1),(63.7,16.4,8.6),(65.6,15.4,9.2)],[(65.6,6.0,8.9),(65.9,7.5,9.7)]]     # çerçevede: pil +, pil -, LED +
def telf(i,cap=TELD): w,d=[(3.85,.15),(3.85,1.05),(-3.85,.4)][i]; return yol([*TELF[i],(me.XD-me.UP+d,me.Y0+w,-me.ZJ['sag']-2.2)],cap)
def sira():                                # 1 numaralı bacağın yönü, kat kat izlenir. Vektörler: d ilerleme, p 1 numaraya doğru (çerçeve/sap eksenleri)
    X,Y,Z=np.eye(3); o=[]; d,p=X,Y         # fotoğraf: mercek bakana dönük, uç solda, 1 üstte. Bakanın solu = takanın sağı (+x)
    q=np.diag([-1.,-1,1]); d,p=q@d,q@p; o.append(('kamera 180° dönük, şerit buruna doğru çıkar',d,p))
    d=X*1.; o.append(('kameranın arkasında U',d,p)); d=Z*1.; o.append(('menteşeden arkaya',d,p))      # bükülme ekseni y: p değişmez
    d=-Z; o.append(('A katı: geri (menteşeye)',d,p)); d=Z*1.; o.append(('B katı: yine arkaya',d,p))
    n=np.array([0,1,-1.])/2**.5; h=lambda v:v-2*(v@n)*n; d,p=h(d),h(p); o.append(('45° kat: yukarı',d,p))
    d=-d; o.append(('üst kenardan aşağı, sokete',d,p)); return o
PARCA=dict(cerceve=1,kamera_kapagi=1,remi_nokta=1,deneme_kopru=1,deneme_mentese=3,deneme_kapak=2,sag_sap=1,sol_sap=1,sag_kapak=1,sol_kapak=1)      # her STL'de beklenen ayrı parça
def hepsi():
    z=zarflar()
    for y in ('sag','sol'): z[y+'_sap'],z[y+'_kapak']=saplar(y)
    z.update(on_govde()); h=kamMod/2; kb=zk(59.6,62.4,kamY-h-1.3,kamY+h+1.3,6.0,9.6)-z['cerceve'].translate([-.05,0,0])-z['cerceve']-zk(kamX-h-.12,99,-60,60,-60,60)
    z['kamera_kapagi']=max(kb.decompose(),key=lambda q:q.volume()); return z
