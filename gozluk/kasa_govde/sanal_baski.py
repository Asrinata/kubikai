# Dilimleyicinin gcode cizgilerinden "basilmis" menteseyi 0,05 mm vokselle kurar; katlar, filament pimi sokar.
# Gerekir: prusa-slicer. python3 sanal_baski.py [stl klasoru] [sag|sol]
import sys,re,os,subprocess,numpy as np,trimesh
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt,map_coordinates
import mentese as m,baski_testi as b
D=sys.argv[1] if len(sys.argv)>1 else m.K+'stl_mentese/'; Y=sys.argv[2] if len(sys.argv)>2 else 'sag'; SISME=float(sys.argv[3]) if len(sys.argv)>3 else 0.
b.D=D; AYAR='--layer-height .2 --first-layer-height .2 --nozzle-diameter .4 --filament-diameter 1.75 --perimeters 4 --fill-density 100% --fill-pattern rectilinear --temperature 240 --bed-temperature 75 --skirts 0 --elefant-foot-compensation 0.1 --gcode-comments --center 100,100'.split()
def dilim(g,ad):
    q=g.to_mesh(); t=trimesh.Trimesh(np.asarray(q.vert_properties)[:,:3],np.asarray(q.tri_verts)); f=D+f'_{Y}_{ad}.stl'; t.export(f); r=subprocess.run(['prusa-slicer','--export-gcode',*AYAR,'-o',f[:-3]+'gcode',f],capture_output=True,text=True,timeout=80)
    if r.returncode: raise SystemExit(r.stdout+r.stderr)
    u=(r.stdout+r.stderr).split('print warning:'); print(ad,'dilimleyici uyarisi:',' / '.join(x.strip()[:260].replace('\n',' ') for x in u[1:]) or 'yok'); return f[:-3]+'gcode'
def vok(gc,kutu,h=.025):   # kutu: x0,x1,y0,y1 (tabla). katman basina doluluk
    x0,x1,y0,y1=kutu; W,H=int((x1-x0)/h),int((y1-y0)/h); L={}; x=y=z=0.; w=.45; tip=''
    for l in open(gc):
        if l.startswith(';WIDTH:'): w=float(l[7:])
        elif l.startswith(';Z:'): z=float(l[3:])
        elif l.startswith('G1') or l.startswith('G0'):
            k=dict((a,float(v)) for a,v in re.findall(r'([XYEZ])(-?[\d.]+)',l.split(';')[0])); nx,ny=k.get('X',x),k.get('Y',y)
            if k.get('E',0)>0 and ('X' in k or 'Y' in k) and z>0:
                i=round(z/.2)-1; 
                if i not in L: im=Image.new('1',(W,H)); L[i]=(im,ImageDraw.Draw(im))
                d=L[i][1]; r=(w/2+SISME)/h; p=[((x-x0)/h,(y-y0)/h),((nx-x0)/h,(ny-y0)/h)]
                if max(p[0][0],p[1][0])>-9 and min(p[0][0],p[1][0])<W+9 and max(p[0][1],p[1][1])>-9 and min(p[0][1],p[1][1])<H+9:
                    d.line(p,fill=1,width=max(1,round(2*r)))
                    for a,c in p: d.ellipse([a-r,c-r,a+r,c+r],fill=1)
            x,y=nx,ny
    n=max(L)+1; V=np.zeros((W,H,n),bool)
    for i,(im,_) in L.items(): V[:,:,i]=np.asarray(im).T
    return V
def merkez(g): c=g.bounding_box(); return np.array([(c[0]+c[3])/2,(c[1]+c[4])/2,c[2]])
if __name__=='__main__':
    os.makedirs(D,exist_ok=True); k=-1 if Y=='sag' else 1
    c=m.yerles_ters(b.oku('cerceve_mentese.stl'),Y)^m.kup(-40,8,-3,16,-11,13); c=max(c.decompose(),key=lambda q:q.volume()); s=m.yerles_ters(b.oku(Y+'_sap_dolu.stl'),Y)^m.kup(-9,24,-3,14,-20,20)
    gc=b.yat_cer(m.yerles(c,Y)); gs=b.yat_sap(m.yerles(s,Y),Y); mc,ms=merkez(gc),merkez(gs)
    from concurrent.futures import ThreadPoolExecutor as TP
    with TP(2) as p: fc,fs=p.map(lambda a:dilim(*a),[(gc,'cerceve'),(gs,'sap')])
    # yerel (s,u,w) -> tabla
    def T(P,ne):
        s_,u,w=np.asarray(P,float).T; X=np.c_[k*(m.XD-u),m.Y0+w,m.ZJ[Y]-s_]
        if ne=='c': Q=np.c_[X[:,0],-X[:,1],-X[:,2]]; M0=mc
        else: a=-1 if Y=='sag' else 1; Q=np.c_[a*X[:,2],X[:,1],-a*X[:,0]]; M0=ms
        return Q-M0+[100,100,0]
    test=np.array([[1.,2,3]]); q=m.kup(.9,1.1,1.9,2.1,2.9,3.1); z=b.yat_sap(m.yerles(q,Y),Y).bounding_box(); assert np.allclose(T(test,'s')[0]-[100,100,0]+ms,[(z[0]+z[3])/2,(z[1]+z[4])/2,(z[2]+z[5])/2],atol=1e-3)
    z=b.yat_cer(m.yerles(q,Y)).bounding_box(); assert np.allclose(T(test,'c')[0]-[100,100,0]+mc,[(z[0]+z[3])/2,(z[1]+z[4])/2,(z[2]+z[5])/2],atol=1e-3)
    h=.05; gs_=[np.arange(-4.2,4.2,h),np.arange(.2,9,h),np.arange(-10,10,h)]; G=np.stack(np.meshgrid(*gs_,indexing='ij'),-1); P=G.reshape(-1,3); O={}
    for ne,f in(('c',fc),('s',fs)):
        Q=T(P,ne); kt=(Q[:,0].min()-1,Q[:,0].max()+1,Q[:,1].min()-1,Q[:,1].max()+1); V=vok(f,kt); i=((Q[:,:2]-[kt[0],kt[2]])/.025).astype(int); zz=np.floor(Q[:,2]/.2).astype(int); ok=(zz>=0)&(zz<V.shape[2])&(i[:,0]<V.shape[0])&(i[:,1]<V.shape[1]); o=np.zeros(len(P),bool); o[ok]=V[i[ok,0],i[ok,1],zz[ok]]; O[ne]=o.reshape(G.shape[:3])
    print('dolu hacim mm3: cerceve %.0f, sap %.0f'%(O['c'].sum()*h**3,O['s'].sum()*h**3))
    dis=edt(~O['c'])*h; ic=edt(O['c'])*h; sd=(dis-ic).astype(np.float32); lo=np.array([g[0] for g in gs_]); kb=O['s']&(edt(O['s'])<1.5); S=P[kb.ravel()]   # yalniz sapin yuzeyi; lo=np.array([g[0] for g in gs_])
    def cak(Q): 
        d=map_coordinates(sd,((Q-lo)/h).T,order=1,mode='nearest'); ici=np.all((Q>=lo)&(Q<=[g[-1] for g in gs_]),1); return d[ici]
    def don(a,X=S): c_,s_=np.cos(np.radians(a)),np.sin(np.radians(a)); x,y=X[:,0],X[:,1]-m.UP; return np.c_[c_*x-s_*y,s_*x+c_*y+m.UP,X[:,2]]
    r=[(a,d.min()) for a in(0,2,4,8,15,25,35,45,55,65,75,85,90) for d in[cak(don(a))]]; print('basilmis parcalar, aci: en dar bosluk mm (eksi = degiyor):',[(a,round(float(d),2)) for a,d in r]); kot=[a for a,d in r if d<-.05]; print('TAMAM' if not kot else 'HATA','| basilmis mentese 0-90 donuyor, degen aci:',kot or 'yok')
    # pim: capi 1,75 olan filament deliklerde ne kadar dar/bol
    sb,cb=m.bantlar(Y)
    for ad,o,bt in(('sap deligi (donmeli)',O['s'],sb),('cerceve deligi (tutmali)',O['c'],cb)):
        dd=None; i=int(round((m.UP-gs_[1][0])/h)); j=int(round((0-gs_[0][0])/h)); R=[]
        for w0,w1 in bt:
            for w in np.arange(max(w0,-9.2)+.1,min(w1,9.2)-.05,.2): n=int(round((w-gs_[2][0])/h)); dd=edt(~o[j-40:j+41,i-40:i+41,n])*h; R.append((round(float(w),1),round(float(2*(dd[32:49,32:49].max()-h/2)),2)))
        q=[x[1] for x in R]; print(ad,'| basilmis delikten gecen en buyuk cap: en az %.2f, orta %.2f, en cok %.2f (filament 1,75)'%(min(q),np.median(q),max(q)),R if '-v' in sys.argv else '')
