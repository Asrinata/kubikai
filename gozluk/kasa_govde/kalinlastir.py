# Kaynak modeli 50 mm ekartmana olcekler, kirilan yerlerinden kalinlastirir, kapali (basilabilir) govde uretir.
# pip install numpy scipy trimesh scikit-image fast-simplification ; python3 kalinlastir.py  (~30 sn)
import os,numpy as np,trimesh,time
K=os.path.dirname(os.path.abspath(__file__))+'/'
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
t0=time.time(); S=99.8; s=trimesh.load(K+'kaynak_model.glb')
for node in s.graph.nodes_geometry:
    T,g=s.graph[node]
    if g=='Object_0': f=s.geometry[g].copy(); f.apply_transform(T)
f.apply_scale(S); f.apply_translation(-(f.bounds[0]+f.bounds[1])/2)
np.random.seed(1); P,_=trimesh.sample.sample_surface(f,1500000); P=np.vstack([P,f.vertices]).astype(np.float32); P=np.vstack([P,P*[-1,1,1]]).astype(np.float32)   # simetrik
h=.3; pad=4; lo=f.bounds[0]-pad; n=np.ceil((np.ptp(f.bounds,axis=0)+2*pad)/h).astype(int); print('izgara',n)
# on/arka yuzey haritasi -> doluluk
i=np.floor((P-lo)/h).astype(int); k=i[:,0]*n[1]+i[:,1]; zt=np.full(n[0]*n[1],-1e9); zb=np.full(n[0]*n[1],1e9); np.maximum.at(zt,k,P[:,2]); np.minimum.at(zb,k,P[:,2]); zt=zt.reshape(n[:2]); zb=zb.reshape(n[:2])
X=lo[0]+h*(np.arange(n[0])+.5); Y=lo[1]+h*(np.arange(n[1])+.5); Z=lo[2]+h*(np.arange(n[2])+.5)
dolu=(Z>=zb[...,None])&(Z<=zt[...,None])
D=np.full(n,9.,np.float32); G=np.stack(np.meshgrid(X,Y,Z,indexing='ij'),-1).reshape(-1,3).astype(np.float32)
from scipy.ndimage import binary_dilation,gaussian_filter
band=binary_dilation(dolu,iterations=11).ravel(); d=cKDTree(P).query(G[band],distance_upper_bound=4,workers=-1)[0]; D.ravel()[band]=np.minimum(d,9); D[dolu]*=-1; print('uzaklik',round(time.time()-t0,1))
XX,YY=np.meshgrid(X,Y,indexing='ij')
def kesit(M,ad,kg):
    # yanal acma: sapin ucundan 100 mm geride F -> dusey eksen etrafinda egilme; gerilme = M*c/I
    r=[]
    for nm,x0 in (('kopru',0.),('cam ustu+alti',34.)):
        A=M[np.argmin(abs(X-x0))]; yy,zz=np.nonzero(A); z=Z[zz]; a=h*h; zc=z.mean(); I=((z-zc)**2).sum()*a+len(z)*a*h*h/12; W=I/(np.abs(z-zc).max()+h/2); 
        yk=np.unique(yy); r.append((nm,round(len(z)*a,1),'derinlik',round(np.ptp(z)+h,1),'yukseklik',round(len(yk)*h,1),*(f'{F}N:{F*100/W:.0f}MPa' for F in (5,20))))
    print(ad,*r,sep='\n   ')
kesit(dolu,'ONCE',0)
from scipy.ndimage import distance_transform_edt
T=.88+1.05*np.exp(-(XX/13)**4-((YY-15)/8.5)**4)+.3*np.exp(-((np.abs(XX)-67)/7)**4)-.45*np.exp(-(XX/13)**4)/(1+np.exp((YY-6)/1.3))
F=D-T[...,None]; F=gaussian_filter(F,1.1); kesit(F<0,'SONRA',0)
s2=(F<0).any(2);
for ad,q in (('once',zt>-1e8),('sonra',s2)): print('burun boslugu',ad,*[round(2*np.min(np.abs(X[q[:,np.argmin(abs(Y-y))]])),1) for y in (4,0,-8,-16)]) ; print('en ince cerceve (onden) sonra mm:',round(2*distance_transform_edt(s2)[(np.abs(YY+2)<.4)].max()*h,1))
v,fc,_,_=marching_cubes(F,0); v=v*h+lo+h/2; m=trimesh.Trimesh(v,fc[:,::-1]); m=max(m.split(only_watertight=False),key=lambda q:len(q.faces)); trimesh.smoothing.filter_taubin(m,iterations=25); m.fix_normals()
c=m.section(plane_origin=[0,-2,0],plane_normal=[0,1,0]); x=np.sort(np.concatenate([e.discrete(c.vertices)[:,0] for e in c.entities])); g=np.diff(x); q=np.argsort(-g)[:3]
print('su gecirmez',m.is_watertight,len(m.faces),'boyut',m.extents.round(1),'hacim cm3',round(abs(m.volume)/1000,2),'cam acikliklari y=-2:',[round(g[j],1) for j in sorted(q)]); m=m.simplify_quadric_decimation(face_count=90000); print('sade',len(m.faces),m.is_watertight); m.export(K+'on_govde.stl'); print(round(time.time()-t0,1))
