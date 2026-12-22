# "Asil Remi" gorunuslu mentese: disarida duz yuz ve tek dikey derz, pim ic yuzde, 1,75 mm filament parcasi, sap ICE katlanir.
# pip install numpy trimesh manifold3d scipy scikit-image ; python3 mentese.py  (~20 sn; cakisma testini yazar, parcalari stl_mentese/ icine koyar)
# STL'ler gozluk ekseninde yazilir. DIKKAT: sagda yerel eksen AYNADIR, yerel halde basma.
# Yerel eksenler: s = derzden arkaya, u = dis yuzden ice, w = yukseklik. Pim ekseni s=0, u=UP.
import os,sys,numpy as np,trimesh
from manifold3d import Manifold as M,Mesh
from scipy.interpolate import PchipInterpolator as Pc
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt,label
from skimage.measure import marching_cubes
K=os.path.dirname(os.path.abspath(__file__))+'/'; CIK=sys.argv[1] if len(sys.argv)>1 else K+'stl_mentese/'
XD=71.0; Y0=11.5          # sapin dis yuzu |x|, kose orta yuksekligi
ZJ={'sag':-12.8,'sol':-20.0}  # derz/pim ekseni z (on yuz z=0); sol geride ki katlaninca sag sapin arkasina yatsin
H0=21.0; T0=8.0; UP=5.6; KR=2.75; BOS=.35; DERZ=.1; ARA=.45   # ARA: ust uste bogumlar arasi bosluk
FIL=1.75; D_SAP=2.3; D_CER=1.95   # filament; sapta serbest donen, cercevede sikan delik (sanal baskida 0,2-0,25 mm dar cikiyorlar)
PEN={'sag':8.7,'sol':3.0}     # ortadaki kablo penceresi: sagda kamera seridi, solda pil kablosu
A=5.0; DERI=1.6               # pencerenin s yonunde yarisi, dista kalan duvar
BOY={'sag':(17.5,8.0,74),'sol':(15,8.0,55)}
ONDUZ=.6                      # on yuzden kesilen pay: tablaya duz otursun

def man(V,F):
    m=M(Mesh(np.asarray(V,np.float32),np.asarray(F,np.uint32))); assert 'error' in str(m.status()).lower() and 'no' in str(m.status()).lower(),m.status(); return m
def kup(s0,s1,u0,u1,w0,w1): return M.cube([s1-s0,u1-u0,w1-w0]).translate([s0,u0,w0])
def sil(r,w0,w1,s=0,u=UP): return M.cylinder(w1-w0,r,r,64).translate([s,u,w0])
def halka(H,T,uc,n=96,e=.5):
    t=np.linspace(0,2*np.pi,n,endpoint=False); g=lambda f:np.sign(f)*np.abs(f)**e
    return np.maximum(uc-T/2,uc-.25+g(np.cos(t))*(T+.5)/2), g(np.sin(t))*H/2   # dis yuz (u kucuk) .5 mm kesik: tablaya duz yatar
def loft(kes):   # kes: (s,u merkez,w merkez,H,T,egim)
    n=96; V=[]; F=[]
    for s,uc,wc,H,T,a in kes: u,w=halka(H,T,uc); V.append(np.c_[s+w*np.sin(a),u,wc+w*np.cos(a)])
    m=len(kes); V=np.vstack(V)
    for i in range(m-1):
        k=np.arange(n); a0=i*n+k; b0=i*n+(k+1)%n; F+=np.c_[a0,b0,a0+n].tolist()+np.c_[b0,b0+n,a0+n].tolist()
    F+=[[0,k+1,k] for k in range(1,n-1)]+[[(m-1)*n,(m-1)*n+k,(m-1)*n+k+1] for k in range(1,n-1)]
    t=trimesh.Trimesh(V,F,process=False)
    if t.volume<0: t.invert()
    return man(t.vertices,t.faces)
def bantlar(yan):   # her yanda disaridan ice: cerceve, sap, cerceve bogumu (pim cift yanli tutulur = 4 kesme yuzeyi)
    p=PEN[yan]/2; b=(H0/2-p-2*ARA)/3.3; k=[(p,p+b),(p+b+ARA,p+2.3*b+ARA),(p+2.3*b+2*ARA,H0/2)]
    return [k[1],(-k[1][1],-k[1][0])],[k[0],k[2],(-k[0][1],-k[0][0]),(-k[2][1],-k[2][0])]
def zarf(): return loft([(s,UP/2+KR/2+.05,0,H0,UP+KR+.1,0) for s in(-KR-3,KR+1)])   # bogum uclarini yuvarlatir
def pimdelik(yan,d):   # ustten ve alttan girer; pencere tarafinda 0,4 mm taban, ortasi igneyle itmek icin delik
    p=PEN[yan]/2; g=M()
    for k in(1,-1):
        q=sil(d/2,p+.4,H0/2+1)+sil(.6,p-.1,p+.5)+M.cylinder(.5,d/2,d/2+.45,48).translate([0,UP,H0/2-.45]); g=g+(q if k>0 else q.mirror([0,0,1]))
    return g
def pimboy(yan): return round(H0/2-.3-PEN[yan]/2-.4,1)
def pim(yan,k=1):
    a=PEN[yan]/2+.4; q=sil(FIL/2,a,a+pimboy(yan)); return q if k>0 else q.mirror([0,0,1])

def sap(yan):
    H,T,uz=BOY[yan]; D=np.array([(DERZ,0,H0,T0),(9,0,H0,T0),(42,0,H+.7,T),(uz,-.3,H*.97,T),(95,-2.2,11.5,5.6),(109,-7.5,10,4.8),(123,-19,9.4,4.4),(135,-33,8,4)],float)
    q=np.r_[np.linspace(DERZ,128,110),135-7*(1-np.linspace(0,1,30)[1:])**2]; W,h,t=(Pc(D[:,0],D[:,i])(q) for i in(1,2,3))
    c=np.clip((135-q)/6,0,1); c=np.sqrt(np.clip(1-(1-c)**2,.03,1)); a=-np.arctan(np.gradient(W,q))
    g=loft([(q[i],t[i]/2,W[i],h[i]*c[i],t[i]*c[i],a[i]) for i in range(len(q))])
    sb,cb=bantlar(yan); z=zarf()
    for w0,w1 in cb: g=g-sil(KR+BOS,-20 if w0<=-H0/2 else w0-ARA,20 if w1>=H0/2 else w1+ARA)
    g=g-M.hull_points(np.array([(DERZ-.1,a,w) for w in(-12,12) for a in(-1,.45)]+[(DERZ+.45,a,w) for w in(-12,12) for a in(-1,0)],float))   # derz kenari pahli: ilk katman tasmasi derzi kapatmasin
    for w0,w1 in sb:   # altinda desteksiz basilsin: bogumun tablaya bakan on ceyregi 60 derece ile kesik
        b=(sil(KR,w0,w1)+kup(DERZ,4,UP-KR,UP+KR-.4,w0,w1))^z
        g=g+(b-M.hull_points(np.array([(x,y,w) for w in(w0-1,w1+1) for x,y in((0,UP-KR),(-6,UP-KR+6*.577),(-6,-3),(0,-3))],float)))
    p=PEN[yan]/2; g=g-kup(-9,A,DERI,20,-p,p)
    return g-pimdelik(yan,D_SAP)
def blok(yan):   # koseden derze giden kaba govde (disbukey), derzi biraz gecer
    z=ZJ[yan]; P=[(.9,8.8),(.9,0),(4.8,-8),(9,-8),(9,8.8)]; u,w=halka(H0,T0,T0/2)
    return np.vstack([np.array([(z+4.5,a,b) for a,b in P]),*[np.c_[np.full(96,x),u,w] for x in(-3.5,3)]])
def oyuk(g,yan):   # mentese bosluklari ve cerceve bogumlari
    g=g-kup(-3.0,9,UP,20,-20,20)-kup(-DERZ,9,-9,20,-20,20); sb,cb=bantlar(yan); zf=zarf(); p=PEN[yan]/2
    for w0,w1 in cb: g=g+((sil(KR,w0,w1)+kup(-4,-DERZ,1.0,UP,w0,w1)+kup(-4,-.8,UP-1,UP+1.5,w0,w1))^zf)
    for w0,w1 in sb: g=g-sil(KR+BOS,w0-ARA,w1+ARA)-kup(-KR-BOS,0,UP,20,w0-ARA,w1+ARA)
    return g-kup(-A,9,DERI,20,-p,p)-pimdelik(yan,D_CER)
def kose(yan,t,h=.4,r=7.):   # govde + blok, aralarindaki her girinti r yaricapli topla doldurulmus (keskin ic kose kalmaz)
    k=-1 if yan=='sag' else 1; z=ZJ[yan]; X=np.c_[k*t.vertices[:,0],t.vertices[:,1:]]   # yan fark etmesin: hep +x tarafinda calis
    nv=t.vertex_normals*np.array([k,1,1]); yak=X[:,0]>38; X,nv=X[yak],nv[yak]
    lo=np.array([48.,-20,z-14]); n=np.ceil((np.array([82.,34,12])-lo)/h).astype(int); G=np.stack(np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); Q=G.reshape(-1,3)
    d,i=cKDTree(X).query(Q,workers=-1); v=Q-X[i]; dik=(v*nv[i]).sum(1); d1=np.where(d<1.2,dik,np.sign(dik)*d).reshape(n)
    B=blok(yan); hB=trimesh.PointCloud(np.c_[XD-B[:,1],Y0+B[:,2],z-B[:,0]]).convex_hull; N=np.unique(np.round(np.c_[hB.face_normals,(hB.face_normals*hB.triangles[:,0]).sum(1)],3),axis=0)
    d2=np.full(len(Q),-99.,np.float32); q=Q.astype(np.float32)
    for m in N: np.maximum(d2,q@m[:3].astype(np.float32)-np.float32(m[3]),out=d2)
    d2=d2.reshape(n); D=np.minimum(d1,d2); vz,_,_,_=marching_cubes(np.minimum(D,20),r,spacing=(h,)*3); e,_=cKDTree(vz+lo).query(Q,workers=-1); C=np.where(D<r,r-e.reshape(n),r)
    ac=~((d1<0).any(2)); L,_=label(ac); ix=((np.array([57.5,8.])-lo[:2])/h).round().astype(int); ac=L==L[tuple(ix)]; o=gaussian_filter((distance_transform_edt(ac)-distance_transform_edt(~ac))*h,1)   # cam acikligi dolmasin
    C=np.maximum(gaussian_filter(C,1.),o[...,None]+.05); C=np.minimum(C,D+.0)-.04
    C[[0,-1]]=9; C[:,[0,-1]]=9; C[:,:,[0,-1]]=9
    V,Fc,_,_=marching_cubes(C,0,spacing=(h,)*3); m=trimesh.Trimesh(V+lo,Fc); trimesh.smoothing.filter_taubin(m,iterations=8)
    if m.volume<0: m.invert()
    P=np.c_[z-m.vertices[:,2],XD-m.vertices[:,0],m.vertices[:,1]-Y0]; q=trimesh.Trimesh(P,m.faces,process=False)   # yerel eksenlere
    if q.volume<0: q.invert()
    return man(q.vertices,q.faces)
def duzle(t):   # on yuzdeki bombeyi al (z kaydirma: kalinlik ve onden gorunus ayni), sonra ON DUZ kes
    v=t.vertices.copy(); n=t.vertex_normals; x=np.abs(v[:,0]); f=n[:,2]>.93; ky=np.linalg.lstsq(np.c_[np.ones(f.sum()),x[f],x[f]**2,x[f]**3,v[f,1]],v[f,2],rcond=None)[0][4]
    z=v[:,2]-ky*v[:,1]; o=np.arange(0,73,3.); e=np.array([np.max(z[np.abs(x-a)<2]) for a in o]); e=gaussian_filter(e,.8,mode='nearest'); q=Pc(o,e)
    v[:,2]=(z-q(np.clip(x,0,72)))*1.08;   # kesilen pay kadar kalinlik geri
    v[:,2]-=np.percentile(v[f,2],98); m=man(v,t.faces).trim_by_plane([0,0,-1],ONDUZ).translate([0,0,ONDUZ]).refine_to_length(.9);   # duz yuzde de nokta olsun, kose() uzakligi dogru bulsun
    r=m.to_mesh(); u=trimesh.Trimesh(np.asarray(r.vert_properties)[:,:3],np.asarray(r.tri_verts)); u.merge_vertices(); return u
def cerceve(t):
    g=man(t.vertices,t.faces); ayir={y:kose(y,t) for y in('sag','sol')}
    for y in ayir: g=g+yerles(ayir[y]^kup(-60,3,-9,XD-49,-29,20),y)
    for y in ayir: k=kup(-5,20,-9,14,-20,20); u=yerles(k,y); g=(g-u)+yerles(oyuk(yerles_ters(g^u,y),y),y)
    return g.trim_by_plane([0,0,-1],0)   # on yuz tam duz
def yerles(m,yan):   # yerel -> gozluk eksenleri (sag = -x)
    k=-1 if yan=='sag' else 1
    return m.transform(np.array([[0,-k,0,k*XD],[0,0,1,Y0],[-1,0,0,ZJ[yan]]],float))
def yerles_ters(m,yan):
    k=-1 if yan=='sag' else 1
    return m.transform(np.array([[0,0,-1,ZJ[yan]],[-k,0,0,XD],[0,1,0,-Y0]],float))
def don(m,a): return m.translate([0,-UP,0]).rotate([0,0,a]).translate([0,UP,0])   # + = ice
def yaz(m,ad):
    q=m.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts)); t.merge_vertices(); t.export(CIK+ad); return t

def bosluk(a,b,ara=1.0): return a.min_gap(b,ara)
if __name__=='__main__':
    os.makedirs(CIK,exist_ok=True); t=trimesh.load(K+'on_govde.stl'); t.merge_vertices(); d=duzle(t); print('duz govde',d.is_watertight,d.extents.round(1)); cer=cerceve(d); S={y:sap(y) for y in('sag','sol')}
    for n,m in(('cerceve_mentese.stl',cer),('sag_sap_dolu.stl',yerles(S['sag'],'sag')),('sol_sap_dolu.stl',yerles(S['sol'],'sol'))):
        q=yaz(m,n); print(n,'su gecirmez',q.is_watertight,'parca',len(m.decompose()),q.extents.round(1))
