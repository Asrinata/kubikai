# "Asil Remi" gorunuslu mentese: disarida duz yuz ve tek dikey derz, pim ic yuzde ve celik, sap ICE katlanir.
# pip install numpy trimesh manifold3d scipy scikit-image ; python3 mentese.py  (~20 sn; cakisma testini yazar, parcalari stl_mentese/ icine koyar)
# Yerel eksenler: s = derzden arkaya, u = dis yuzden ice, w = yukseklik. Pim ekseni s=0, u=UP.
import os,sys,numpy as np,trimesh
from manifold3d import Manifold as M,Mesh
from scipy.interpolate import PchipInterpolator as Pc
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter,distance_transform_edt,label
from skimage.measure import marching_cubes
K=os.path.dirname(os.path.abspath(__file__))+'/'; CIK=sys.argv[1] if len(sys.argv)>1 else K+'stl_mentese/'
XD=71.0; Y0=11.5          # sapin dis yuzu |x|, kose orta yuksekligi
ZJ={'sag':-13.5,'sol':-20.0}  # derz/pim ekseni z; sol geride ki katlaninca sag sapin arkasina yatsin
H0=19.5; T0=7.5; UP=5.0; KR=3.1; PIM=2.0; BOS=.3; DERZ=.06
PEN={'sag':8.7,'sol':3.0}     # ortadaki kablo penceresi: sagda kamera seridi, solda pil kablosu
A=5.0; DERI=1.6               # pencerenin s yonunde yarisi, dista kalan duvar
BOY={'sag':(17.5,7.5,74),'sol':(15,7.5,55)}

def man(V,F):
    m=M(Mesh(np.asarray(V,np.float32),np.asarray(F,np.uint32))); assert 'error' in str(m.status()).lower() and 'no' in str(m.status()).lower(),m.status(); return m
def kup(s0,s1,u0,u1,w0,w1): return M.cube([s1-s0,u1-u0,w1-w0]).translate([s0,u0,w0])
def sil(r,w0,w1,s=0,u=UP): return M.cylinder(w1-w0,r,r,64).translate([s,u,w0])
def halka(H,T,uc,n=96,e=.5):
    t=np.linspace(0,2*np.pi,n,endpoint=False); g=lambda f:np.sign(f)*np.abs(f)**e
    return uc+g(np.cos(t))*T/2, g(np.sin(t))*H/2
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
def bantlar(yan):   # (sap, cerceve) bogum araliklari; pencere ortada, sap bogumu pencereye bitisik
    p=PEN[yan]/2; b=(H0/2-p)/2; g=.1
    return [(-p-b+g,-p),(p,p+b-g)],[(-H0/2,-p-b-g),(p+b+g,H0/2)]
def zarf(): return loft([(s,4.05,0,H0,8.4,0) for s in(-KR-1,KR+1)])   # bogum uclarini yuvarlatir
def pimler(yan,r): 
    p=PEN[yan]/2; return sil(r,p-.01,H0/2-1.0)+sil(r,-H0/2+1.0,-p+.01)

def sap(yan):
    H,T,uz=BOY[yan]; D=np.array([(DERZ,0,H0,T0),(9,0,H0,T0),(42,0,H+.7,T),(uz,-.3,H*.97,T),(95,-2.2,11.5,5.4),(109,-7.5,10,4.6),(123,-19,9.4,4.2),(135,-33,8,3.8)],float)
    q=np.r_[np.linspace(DERZ,128,110),135-7*(1-np.linspace(0,1,30)[1:])**2]; W,h,t=(Pc(D[:,0],D[:,i])(q) for i in(1,2,3))
    c=np.clip((135-q)/6,0,1); c=np.sqrt(np.clip(1-(1-c)**2,.03,1)); a=-np.arctan(np.gradient(W,q))
    g=loft([(q[i],t[i]/2+q[i]*.02*min(q[i]/20,1),W[i],h[i]*c[i],t[i]*c[i],a[i]) for i in range(len(q))])
    sb,cb=bantlar(yan); z=zarf()
    for w0,w1 in cb: g=g-sil(KR+BOS,w0-.1 if w0>-H0/2 else -20,w1+.1 if w1<H0/2 else 20)
    for w0,w1 in sb: g=g+((sil(KR,w0,w1)+kup(DERZ,4,UP-KR,UP+KR-.4,w0,w1))^z)
    p=PEN[yan]/2; g=g-kup(-9,A,DERI,20,-p,p)
    return g-pimler(yan,PIM/2+.08)
def blok(yan):   # koseden derze giden kaba govde (disbukey), derzi biraz gecer
    z=ZJ[yan]; P=[(.9,8.8),(.9,0),(4.8,-8),(9,-8),(9,8.8)]; u,w=halka(H0,T0,T0/2)
    return np.vstack([np.array([(z+4.5,a,b) for a,b in P]),*[np.c_[np.full(96,x),u,w] for x in(-3.5,3)]])
def oyuk(g,yan):   # mentese bosluklari ve cerceve bogumlari
    g=g-kup(-3.0,9,UP,20,-20,20)-kup(-DERZ,9,-9,20,-20,20); sb,cb=bantlar(yan); zf=zarf(); p=PEN[yan]/2
    for w0,w1 in cb: g=g+((sil(KR,w0,w1)+kup(-4,-DERZ,1.0,UP,w0,w1))^zf)
    for w0,w1 in sb: g=g-sil(KR+BOS,w0-.1,w1+.1)
    return g-kup(-A,9,DERI,20,-p,p)-pimler(yan,PIM/2-.02)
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
def cerceve(t):
    g=man(t.vertices,t.faces); ayir={y:kose(y,t) for y in('sag','sol')}
    for y in ayir: g=g+yerles(ayir[y]^kup(-60,3,-9,XD-49,-29,20),y)
    for y in ayir: k=kup(-5,20,-9,14,-20,20); u=yerles(k,y); g=(g-u)+yerles(oyuk(yerles_ters(g^u,y),y),y)
    return g
def yerles(m,yan):   # yerel -> gozluk eksenleri (sag = -x)
    k=-1 if yan=='sag' else 1
    return m.transform(np.array([[0,-k,0,k*XD],[0,0,1,Y0],[-1,0,0,ZJ[yan]]],float))
def yerles_ters(m,yan):
    k=-1 if yan=='sag' else 1
    return m.transform(np.array([[0,0,-1,ZJ[yan]],[-k,0,0,XD],[0,1,0,-Y0]],float))
def don(m,a): return m.translate([0,-UP,0]).rotate([0,0,a]).translate([0,UP,0])   # + = ice
def yaz(m,ad):
    q=m.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts)); t.merge_vertices(); t.export(CIK+ad); return t

if __name__=='__main__':
    os.makedirs(CIK,exist_ok=True); t=trimesh.load(K+'on_govde.stl'); t.merge_vertices(); cer=cerceve(t)
    S={y:sap(y) for y in('sag','sol')}; ok=True
    for y in S:
        r=[(a,round((yerles(don(S[y],a),y)^cer).volume(),2)) for a in(0,5,15,30,45,60,75,90)]; d=round((yerles(don(S[y],-3),y)^cer).volume(),2)
        ok&=max(v for _,v in r)<.05 and d>.5; print(y,'ice katlanma cakismasi mm3',r,'| disa 3 derece (dolu olmali)',d)
    for y in S:
        b=yerles(don(S[y],90),y).bounding_box(); print(y,'katliyken x araligi',round(b[0],1),round(b[3],1),'(gozlugun icinde olmali)','z',round(b[2],1),round(b[5],1))
        print(y,'durdurucu temas acisi (disa):',next((a/4 for a in range(1,40) if (yerles(don(S[y],-a/4),y)^cer).volume()>.02),None))
    sg=yerles(don(S['sag'],90),'sag')
    for a in(90,85,80,75): print('sag 90 + sol',a,'birbirine:',round((sg^yerles(don(S['sol'],a),'sol')).volume(),1))
    for n,m in(('cerceve_mentese.stl',cer),('sag_sap_dolu.stl',S['sag']),('sol_sap_dolu.stl',S['sol'])):
        q=yaz(m,n); print(n,'su gecirmez',q.is_watertight,'parca',len(m.decompose()),q.extents.round(1))
    print('SONUC','tamam' if ok else 'HATA')
