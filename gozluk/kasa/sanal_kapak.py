#!/usr/bin/env python3
# Sapı ve kapağı PrusaSlicer'a dilimletir, gcode çizgilerinden "basılmış" hallerini 0,05 mm'de üst üste koyar: kapak yuvasına giriyor mu?
# Önce uret.py.   python3 sanal_kapak.py
from kasa import *; import baski_testi as bt
_a=sys.argv; sys.argv=[_a[0],ARA+'test/','sag']; import sanal_baski as sb; sys.argv=_a
from scipy.ndimage import distance_transform_edt as edt
def dene(y):
    sb.Y='kp_'+y; g,ka=saplar(y); f1=lambda m:bt.yat_sap(me.yerles(m,y),y).rotate([0,0,90]); f2=lambda m:f1(m).rotate([180,0,0]); o=[]
    s0,s1=4.,KAPS[y]+1; h=.05; S,W=np.arange(s0,s1,h),np.arange(-10.6,10.6,h); D=[]
    for ad,m,f in (('sap',g,f1),('kapak',ka,f2)):
        q=f(m); M0=sb.merkez(q); gc=sb.dilim(q,ad)
        nk=lambda p:np.array((lambda b:[(b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2])(f(Mf.cube([.1]*3,True).translate(p)).bounding_box()))
        o0=nk([0,0,0]); A=np.c_[nk([1,0,0])-o0,nk([0,1,0])-o0,nk([0,0,1])-o0]; o0=o0-M0+[100,100,0]
        k=np.array([A@[a,0,b]+o0 for a in (s0-1,s1+1) for b in (-12,12)]); kt=(k[:,0].min(),k[:,0].max(),k[:,1].min(),k[:,1].max()); V=sb.vok(gc,kt,.05)
        def al(u,V=V,A=A,o0=o0,kt=kt):
            SS,WW=np.meshgrid(S,W,indexing='ij'); P=[A[i,0]*SS+A[i,1]*u+A[i,2]*WW+o0[i] for i in range(3)]; i=((P[0]-kt[0])/.05).astype(int); j=((P[1]-kt[2])/.05).astype(int); z=np.floor(P[2]/.2).astype(int)
            ok=(i>=0)&(j>=0)&(i<V.shape[0])&(j<V.shape[1])&(z>=0)&(z<V.shape[2]); r=np.zeros(SS.shape,bool); r[ok]=V[i[ok],j[ok],z[ok]]; return r
        D.append(al)
    en=0; yer_=None; top_=0; ara=9.
    for u in np.arange(3.0,7.95,.1):
        a,b=D[0](u),D[1](u); c=a&b; top_+=c.sum()*h*h*.1
        if c.any(): d=edt(a)[b].max()*h; 
        else: d=0
        if d>en: i=np.argmax(edt(a)*b); en=d; yer_=(round(float(u),1),round(float(S[i//len(W)]),1),round(float(W[i%len(W)]),1))
        if b.any() and a.any() and u>kU+.4: ara=min(ara,float(edt(~a)[b].min()*h))
    print(('TAMAM ' if en<=.1 else 'HATA  ')+f'{y} kapağı basılmış haliyle yuvasına giriyor | en çok {en:.2f} mm biniyor (u,s,w: {yer_}), {top_:.2f} mm³; kenarda en dar aralık {ara:.2f} mm',flush=True); return en<=.1
if __name__=='__main__': sys.exit(0 if all([dene('sag'),dene('sol')]) else 1)
