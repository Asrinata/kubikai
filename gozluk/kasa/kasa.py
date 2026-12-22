# Remi Gözlük kasa v5: ölçüler ve bütün parçalar.  pip install numpy scipy trimesh manifold3d shapely networkx rtree scikit-image
# Ön gövde: ../kasa_govde/on_govde.stl (Marius.Eder, CC BY 4.0, değiştirildi). Menteşe temeli: ../kasa_govde/mentese.py.
# Çerçeve eksenleri: x takanın SAĞI +, y yukarı, z arkaya. Sap yerel eksenleri: s derzden arkaya, u dış yüzden içe, w yukarı.
import os,sys,subprocess,numpy as np,trimesh,shapely
from shapely.geometry import Polygon,Point,box,LineString
from shapely.ops import unary_union
from manifold3d import Manifold as Mf,Mesh,OpType
from scipy.interpolate import PchipInterpolator as Pc
K=os.path.dirname(os.path.abspath(__file__))+'/'; ARA=K+'.ara/'; os.makedirs(ARA,exist_ok=True)
sys.path.insert(0,K+'../kasa_govde'); import mentese as me
# ---------- ELEKTRONİK (kart henüz kesin değil: üst sınırlar) ----------
kartB,kartH,kartT,kartAlt,kartUst=46,14.5,.8,1.4,3.1      # kartAlt dışa, kartUst şakağa bakan yüzdeki en yüksek parça
kartS=10.8; kartU=2.5                                      # kartın ön kenarı (pimden), dış yüzü
pilB,pilH,pilT=45,12,5; pilU=1.1; pilS=10.8
hopB,hopH,hopT=15,11,3.5; hopS=63.6
usbS=kartS+37.4; usbB,usbH=9.4,3.5
mikS,mikW,mikD=kartS+3.4,-3,1.2
dokS=kartS+22.4; dokB,dokH=30,11
# ---------- KAMERA (TAHMİN: elde modül yok) ----------
kamD,kamMod,kamTab,kamBoy,fpcEn,isikD=7.0,8.5,3.0,5.5,8.5,2.0
kamX,kamY,kamZ=65.2,me.Y0,5.0                              # kamZ: taban ön yüzü
isikX,isikY=65.6,5.3
# ---------- menteşe (mentese.py'nin ölçüleri, sağdaki yüke göre büyütüldü) ----------
me.H0=21.0; me.KR=3.5; me.PIM=3.0; me.PEN={'sag':8.7,'sol':3.0}
AC={'sag':90,'sol':85}                                     # katlanma açıları
pimUc=.2; pimDis=.3                                        # pencere yanındaki tutma dudağı, dışta gömülme
# ---------- sap ----------
Ts,dw,yw,padW=7.5,1.5,1.4,1.0; kU=6.5                      # kU: kapağın oturduğu yüz
PERDE=.3; rim=.75; cubD=.8; insD=3.2; egim=.02
SON={'sag':57.2,'sol':56.2}; KAPS={'sag':86.5,'sol':64.0}; VID={'sag':[60.2,82.6],'sol':[60.2]}
ARKA=.6; KAB=2.2; CAM_KAL,CAM_BIN,CAM_PAY=2.0,.85,.12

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
    D=np.array([(d,0,H0,Ts),(6,0,H0-.05,Ts),(32,0,H+(1.0 if yan=='sag' else 1.6),Ts),(60,-.1,H,Ts),(80,-.9,15.4 if yan=='sag' else 13.4,6.9),(95,-2.9,12.0,5.7),(109,-8.3,10.4,4.8),(123,-18.8,9.6,4.3),(135,-32,8.4,3.9)])
    q=np.r_[np.linspace(d,128,150),135-7*(1-np.linspace(0,1,30)[1:])**2]; W,h,t=(Pc(D[:,0],D[:,i])(q) for i in (1,2,3))
    a=-np.arctan(np.gradient(W,q)); from scipy.ndimage import gaussian_filter1d as gf; a[:-29]=gf(a,3)[:-29]
    e=.5-.17*np.clip((q-9)/14,0,1)+.17*np.clip((q-84)/22,0,1); c=np.clip((135-q)/6,0,1); c=np.sqrt(np.clip(1-(1-c)**2,.03,1))
    return q,h*c,t*c,W,a,e
def sap_dis(yan):
    q,h,t,W,a,e=bicim(yan); n=128; V=[]; F=[]
    for i in range(len(q)):
        u,w=me.halka(h[i],t[i],t[i]/2+q[i]*egim*min(q[i]/20,1),n,e[i]); V.append(np.c_[q[i]+w*np.sin(a[i]),u,W[i]+w*np.cos(a[i])])
        if i: k=np.arange(n); A=(i-1)*n+k; Bb=(i-1)*n+(k+1)%n; F+=np.c_[A,Bb,A+n].tolist()+np.c_[Bb,Bb+n,A+n].tolist()
    l=(len(q)-1)*n; F+=[[0,k+1,k] for k in range(1,n-1)]+[[l,l+k,l+k+1] for k in range(1,n-1)]
    m=trimesh.Trimesh(np.vstack(V),F,process=False); m.invert() if m.volume<0 else None; return M(m)
def siluet(yan):
    q,h,t,W,a,_=bicim(yan); k=q<100; q,h,W,a=q[k],h[k],W[k],a[k]
    return Polygon(np.r_[np.c_[q+h/2*np.sin(a),W+h/2*np.cos(a)],np.c_[q-h/2*np.sin(a),W-h/2*np.cos(a)][::-1]]).union(box(-9,-me.H0/2,1,me.H0/2)).buffer(0)
def bogumlu(g,yan):      # mentese.py: sap() ile aynı menteşe, pim delikleri dışa açık
    sb,cb=me.bantlar(yan); z=me.zarf(); h=me.H0/2; p=me.PEN[yan]/2
    for w0,w1 in cb: g=g-me.sil(me.KR+me.BOS,w0-.1 if w0>-h else -20,w1+.1 if w1<h else 20)
    for w0,w1 in sb: g=g+((me.sil(me.KR,w0,w1)+kup(me.DERZ,4,me.UP-me.KR,me.UP+2.75,w0,w1))^z)
    g=g-kup(-9,me.A,me.DERI,20,-p,p)
    for k in (1,-1): g=g-ayw(me.sil(me.PIM/2+.08,p+pimUc,20)+me.sil(.9,p-.1,20),k)
    return g
def ayw(m,k): return m if k>0 else m.mirror([0,0,1])
def kapak2d(yan,g=0):
    s=siluet(yan).buffer(-rim-g,join_style='mitre'); p=me.PEN[yan]/2
    return unary_union([s.intersection(box(9.6+g,-30,KAPS[yan]-g,30)),box(PERDE if g else 3.9,-p+.15,12,p-.15) if g else box(3.9,-p,12,p)])
def usb(): b=box(-(usbB-2.4)/2,-(usbH-2.4)/2,(usbB-2.4)/2,(usbH-2.4)/2).buffer(1.2); return M(trimesh.creation.extrude_polygon(b,9)).translate([usbS,kartU+kartT+usbH/2,-15])
def izgara(): return top([us(hopS+hopB/2+i*2.4,-.4+j*2.4,.65,kU-1,12) for i in range(-2,3) for j in (-1,0,1)])
def tirnak(yan,g=0):     # kapağın önündeki iki tırnak, sapın dolu önüne girer
    p=me.PEN[yan]/2; w0=max(p+.9,4.9)
    return top([ayw(kup(6.9-g,9.7 if g else 12,kU-1.3-g,kU-.35+g,w0-g,w0+2.4+g),k) for k in (1,-1)])
def cubuk(yan,pay=0):    # Ø0.8 cam elyaf çubuk, kapağın altındaki iç köşede
    r=cubD/2+pay; s=siluet(yan).buffer(-1.05,join_style='mitre'); L=[]
    for k in (0,1):
        P=[]
        for x in np.r_[4.9,np.arange(9,73,4)]: c=s.intersection(LineString([(x,-30),(x,30)])).bounds; P.append((x,kU-cubD/2-.08,c[1] if k else c[3]))
        S=[Mf.sphere(r,16).translate(list(map(float,q))) for q in P]; L+=[Mf.batch_hull([a,b]) for a,b in zip(S,S[1:])]
        if pay: L+=[Mf.batch_hull([a,b,a.translate([0,1,0]),b.translate([0,1,0])]) for a,b in zip(S[1:],S[2:])]
    return top(L)
def bosluk(yan):
    si=siluet(yan); ic=si.buffer(-yw,join_style='mitre'); L=[]; p=me.PEN[yan]/2
    def oyuk2(q,taban=dw,rB=1.1):
        for i in range(6):
            z0=rB*i/6; zm=z0+rB/12; L.append(pr(q.buffer(-(rB-np.sqrt(rB**2-(rB-zm)**2)),join_style='mitre'),taban+z0,taban+z0+rB/6+.01))
        L.append(pr(q,taban+rB,20))
    if yan=='sag':
        oyuk2(ic.intersection(box(kartS-.4,-kartH/2-.15,SON[yan],kartH/2+.15)),rB=.8); oyuk2(box(hopS-.2,-.4-hopH/2-.2,hopS+hopB+.2,-.4+hopH/2+.2),rB=.2)
        L.append(kup(dokS-dokB/2,dokS+dokB/2,padW,9,-dokH/2,dokH/2)); L.append(kup(SON[yan]-1,hopS+1,3.6,9,4.0,6.2)); L.append(us(mikS,mikW,.6,-1,dw+1,.6)); 
        for x in (hopS+hopB/2+i*2.4 for i in range(-2,3)): L.append(kup(x-.6,x+.6,dw+hopT+.3,kU-.4,-14,-5))
        for x in (dokS-dokB/2-2,dokS+dokB/2+1.8): L.append(us(x,0,1.1,-.3,.35,.7))
        L.append(usb())
        day=top([ayw(kup(x-1.3,x+1.3,0,kartU,kartH/2-.5,14),k) for x in (16,28,46,54) for k in (1,-1)])   # kart dayamaları
        day+=top([ayw(kup(kartS+kartB+.2,60,0,4.2,3.5,14),k) for k in (1,-1)])
    else:
        oyuk2(ic.intersection(box(pilS-.4,-pilH/2-.15,SON[yan],pilH/2+.15))); L.append(kup(pilS-.3,pilS+pilB+.4,pilU,9,-pilH/2-.15,pilH/2+.15))
        day=top([ayw(kup(x-1.3,x+1.3,0,5,pilH/2+.15,14),k) for x in (13,24,36) for k in (1,-1)])
    L.append(kup(4.5,12,me.DERI,20,-p,p))                                                                  # pencereden göze kablo yolu
    return top(L)-day
def saplar(yan):
    dis=sap_dis(yan); p=me.PEN[yan]/2
    k=[bosluk(yan),pr(kapak2d(yan),kU,20),tirnak(yan,.15),cubuk(yan,.08)]+[us(s,0,insD/2,kU-4.3,20) for s in VID[yan]]
    if yan=='sol': k+=[logo(),nokta(.1)]
    g=bogumlu(dis,yan)-sk(top(k)); g=max(g.decompose(),key=lambda q:q.volume())
    ka=sk(pr(kapak2d(yan,.1),kU+.03,20))^dis; ka=ka+sk(tirnak(yan))
    if yan=='sag': ka=ka+(sk(top([ayw(kup(x-1.2,x+1.2,kartU+kartT+.05,kU+.2,kartH/2-.5,kartH/2),k) for x in (20,54) for k in (1,-1)])))-sk(usb()+izgara())
    ka=ka-sk(top([us(s,0,1.1,0,20) for s in VID[yan]]+[us(s,0,1.1,Ts-1.25,Ts+.02,2.2) for s in VID[yan]]+[us(s,0,2.2,Ts,20) for s in VID[yan]]))
    return g,max(ka.decompose(),key=lambda q:q.volume())
LS,LW=77,-.6
def logo():
    f=ARA+'logo.stl'
    if not os.path.exists(f): subprocess.run(['openscad','-q','-o',f,K+'logo.scad'],check=True)
    return M(trimesh.load(f)).transform(np.array([[1,0,0,LS],[0,0,1,-1.0],[0,1,0,LW]],float))
def nokta(pay=0): return us(LS+19.3/22*7,LW+14.8/22*7-.35*7,2.6/22*7+pay-.05,-1 if pay else .02,.9)

# ===================== ÖN GÖVDE =====================
_blok=me.blok
def blok(yan):           # köşe öne doğru dolgun: kamera modülünün dışında 1 mm duvar kalsın (iki köşe aynı görünsün)
    z=me.ZJ[yan]; o=-5.0; m=z+4.5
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
    h=kamMod/2+.15
    return top([zs(kamX,kamY,kamD/2+.15,kamZ-3,30-17),zs(kamX,kamY,kamD/2+.55,-4,kamZ-2.4,kamD/2+.15),zk(kamX-h,kamX+h,kamY-h,kamY+h,kamZ,kamZ+9),
      zs(isikX,isikY,isikD/2+.05,-10,7.6),zk(isikX-1.6,isikX+1.6,isikY-1.2,kamY-h+.1,7.5,9.6)])
def on_govde():
    t=trimesh.load(K+'../kasa_govde/on_govde.stl'); t.merge_vertices(); g=t.copy()
    q=np.clip(-t.vertex_normals[:,2],0,1); t.vertices[:,2]-=ARKA*q*q*(3-2*q)      # arka yüz kalınlaştırması: cam kanalının götürdüğünü geri verir
    g.apply_transform(np.vstack([FL,[0,0,0,1]]))
    pim=me.pimler; me.pimler=lambda y,r:Mf()                               # delikleri aşağıda kendimiz açıyoruz
    c=me.cerceve(t).transform(FL); me.pimler=pim; mesh=T(c); assert len(c.decompose())==1
    R=cam_duzlemi(g); gl=g.copy(); gl.apply_transform(np.linalg.inv(R)); a=CAM_KAL/2+.1
    ac=unary_union([delik(gl,z) for z in (-a,a)]).buffer(-.5).buffer(.5); kanal=ac.buffer(CAM_BIN); n=8
    tf=t.copy(); tf.apply_transform(np.vstack([FL,[0,0,0,1]]))
    k=[prizma(kanal,-a,a)]+[prizma(ac.buffer(.35+.4*i/(n-1)),-a-(i+1)*.35,-a-i*.35+.01) for i in range(n)]+[prizma(ac.buffer(.75),-a-20,-a-n*.35+.01)]
    ust=ac.buffer(CAM_BIN+1.25).difference(ac).intersection(Polygon([(-20.5,10.5),(-20.5,40),(21,40),(21,11)])); k.append(prizma(max(getattr(ust,'geoms',[ust]),key=lambda q:q.area),-a,a))
    D=lambda v:(R@np.r_[v,1])[:3]; ol=np.array(ac.buffer(CAM_BIN+.55).exterior.coords); yo=lambda x:ol[(abs(ol[:,0]-x)<.8)&(ol[:,1]>0)][:,1].mean()
    ic,ds=D([-20,yo(-20),0]),D([20.3,yo(20.3),0]); lens=top(k).transform(R[:3]); kop=yol([ic]+[ortala(tf,x,ic) for x in range(13,-1,-1)],KAB)
    sagy=yol([ds,[62.3,16.6,7.4],[64.2,14.6,9.6]],KAB); soly=yol([ds,[62.6,16.2,8.2],[65.2,13.2,12.5],[66,11.6,16]],KAB)
    ay=lambda m:m.mirror([1,0,0]); c=c-lens-ay(lens)-kop-ay(kop)-sagy-ay(soly)-kamera_kes()
    for y in ('sag','sol'):
        p=me.PEN[y]/2
        for s in (1,-1):
            r=me.PIM/2+.1; bore=me.sil(r,p-.5,20); rib=top(me.sil(.35,p-1,me.H0/2-1.2).translate([(r+.17)*np.cos(q),(r+.17)*np.sin(q),0]) for q in np.radians([90,210,330])); c=c-yer(ayw(bore-rib,s),y)
    c=max(c.decompose(),key=lambda q:q.volume()); cam=kanal.buffer(-CAM_PAY).simplify(.02)
    return dict(cerceve=c,cam=prizma(cam,-CAM_KAL/2,CAM_KAL/2).transform(R[:3]),cam2d=cam,ac=ac,R=R)

# ===================== ZARFLAR =====================
def zarflar():
    h=kamMod/2; z=dict(kart=sk(kup(kartS,kartS+kartB,kartU,kartU+kartT,-kartH/2,kartH/2)),
      kart_parca=sk(top([kup(kartS+5,kartS+kartB-1,kartU-1,kartU,-kartH/2+.9,kartH/2-.9),kup(dokS-14.5,dokS+14.5,kartU-kartAlt,kartU,-5.4,5.4),kup(kartS+5,kartS+kartB-1,kartU+kartT,kartU+kartT+kartUst,-kartH/2+.8,kartH/2-.8)])),
      hoparlor=sk(kup(hopS,hopS+hopB,dw+.02,dw+hopT,-.4-hopH/2,-.4+hopH/2)),pil=sk(kup(pilS,pilS+pilB,pilU+.05,pilU+.05+pilT,-pilH/2,pilH/2)),
      nokta=sk(nokta()),kamera=zs(kamX,kamY,kamD/2,kamZ-(kamBoy-kamTab)+.02,kamZ+.1)+zk(kamX-h,kamX+h,kamY-h,kamY+h,kamZ+.02,kamZ+kamTab),isik=zs(isikX,isikY,isikD/2,1.4,7.5),
      isik_led=zk(isikX-.8,isikX+.8,isikY-.8,isikY+.8,7.6,8.5))
    for y in ('sag','sol'):
        p=me.PEN[y]/2; z['cubuk_'+y]=sk(cubuk(y)); z['pim_'+y]=yer(top(ayw(me.sil(me.PIM/2,p+pimUc+.05,me.H0/2-pimDis),k) for k in (1,-1)),y)
        z['vida_'+y]=sk(top([us(s,0,.95,Ts-1.25,Ts-.05,1.9) for s in VID[y]]+[us(s,0,1,Ts-4.2,Ts-1) for s in VID[y]]))
    return z
# ---- kamera kablosu: menteşede iki ucu tutulu, sabit boylu eğri; en az bükülen hali aranır ----
KD,KG,KU_,KE=.8,1.9,14.,1.1        # eksenin dışına kaçıklık, çerçevede tutulduğu yer, sapta tutulduğu yer, fazla boy
def kablo_yolu(kat,d=None,ex=None,g=KG):
    from scipy.interpolate import BSpline
    from scipy.optimize import minimize
    d=KD if d is None else d; ex=KE if ex is None else ex; U=KU_; t=-np.radians(kat); dn=np.array([np.sin(t),np.cos(t)]); do=np.array([np.cos(t),-np.sin(t)]); L0=g+U+ex
    A=np.array([d,-g]); Dd=U*dn+d*do; kn=np.r_[[0]*5,.5,[1]*5]
    eg=lambda p:BSpline(kn,np.array([A,A+[0,abs(p[0])],p[1:3],p[3:5],Dd-abs(p[5])*dn,Dd]),4)(np.linspace(0,1,120))
    def met(P): e=np.diff(P,axis=0); L=np.hypot(*e.T); h=np.unwrap(np.arctan2(e[:,1],e[:,0])); return L.sum(),np.abs(np.diff(h))/((L[1:]+L[:-1])/2)
    def f(p):
        P=eg(p); L,c=met(P); u=P@dn; v=P@do; m=u>PERDE-.1; k=u<0
        return (c**8).mean()**.125*10+60*(L-L0)**2+20*((np.clip(-1.3-v[m],0,9)**2).sum()+(np.clip(v[m]-np.where(u[m]<10,3.1,1.3),0,9)**2).sum()+(np.clip(P[k,0]-3.1,0,9)**2).sum()+(np.clip(-g-P[:,1],0,9)**2).sum())
    b=None
    for s in range(6):
        r=minimize(f,np.r_[2,[d,1]+np.random.default_rng(s).normal(0,1,2),4*dn+[0,1]+np.random.default_rng(s+9).normal(0,1,2),4],method='Nelder-Mead',options=dict(maxiter=3000,maxfev=3000))
        if b is None or r.fun<b.fun: b=r
    P=eg(b.x); L,c=met(P); x0,z0=me.XD-me.UP,-me.ZJ['sag']; ka=kamZ+kamTab+.1; R=1.5; r=(z0-g-R-ka)/2; xs=kamX-kamMod/2+r+.1
    S=[[kamX,ka],[xs,ka]]+[[xs-r*np.sin(q),ka+r-r*np.cos(q)] for q in np.linspace(.3,np.pi,9)]+[[x0+d-R+R*np.sin(q),ka+2*r+R-R*np.cos(q)] for q in np.linspace(0,np.pi/2,7)]
    return np.vstack([np.array(S),P[1:]+[x0,z0]]),1/c.max(),L,r
def kablo(kat):
    P,R,L,r=kablo_yolu(kat); m=M(trimesh.creation.extrude_polygon(LineString(P).buffer(.06,cap_style='flat'),fpcEn-.2))
    return m.transform(np.array([[1,0,0,0],[0,0,-1,kamY+fpcEn/2-.1],[0,1,0,0.]])),R
def hepsi():
    z=zarflar()
    for y in ('sag','sol'): z[y+'_sap'],z[y+'_kapak']=saplar(y)
    z.update(on_govde()); h=kamMod/2; kb=zk(59.6,62.4,kamY-h-1.3,kamY+h+1.3,6.4,10.2)-z['cerceve'].translate([-.05,0,0])-z['cerceve']-zk(kamX-h-.12,99,-60,60,-60,60)
    z['kamera_kapagi']=max(kb.decompose(),key=lambda q:q.volume()); return z
