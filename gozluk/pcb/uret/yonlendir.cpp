// Iki katli izgara yonlendirici (PathFinder: tekrarla, cakismayi pahalilastir).
// Girdi stdin: W H adim(mm) aralik kenar via_r delik_ara(kullanilmaz) | hatlar | pad'ler | yasak alanlar.  Cikti: izler ve vialar.
#include <bits/stdc++.h>
using namespace std;
typedef pair<double,double> P;
int W,H; double G,CL,ED,VR; int N;
struct Pad{int net;int kat;/*0 F,1 B,2 ikisi*/ vector<P> v;};
struct Net{string ad;double w;};
vector<Net> nets; vector<Pad> pads;
struct Key{double kat;};
double dseg(P p,P a,P b){double dx=b.first-a.first,dy=b.second-a.second,L=dx*dx+dy*dy;double t=L?((p.first-a.first)*dx+(p.second-a.second)*dy)/L:0;t=max(0.,min(1.,t));return hypot(p.first-a.first-t*dx,p.second-a.second-t*dy);}
bool ic(P p,const vector<P>&v){bool r=0;for(size_t i=0,j=v.size()-1;i<v.size();j=i++)if((v[i].second>p.second)!=(v[j].second>p.second)&&p.first<(v[j].first-v[i].first)*(p.second-v[i].second)/(v[j].second-v[i].second)+v[i].first)r=!r;return r;}
double dpoly(P p,const vector<P>&v){if(ic(p,v))return 0;double d=1e9;for(size_t i=0,j=v.size()-1;i<v.size();j=i++)d=min(d,dseg(p,v[j],v[i]));return d;}
int S; // hucre/kat
inline int id(int l,int x,int y){return l*S+y*W+x;}
int main(int c,char**a){
  int maxit=c>1?atoi(a[1]):60; double viaM=c>2?atof(a[2]):14; unsigned seed=c>3?atoi(a[3]):1;
  int nn,np,nk; cin>>W>>H>>G>>CL>>ED>>VR>>nn; nets.resize(nn+1); for(int i=1;i<=nn;i++)cin>>nets[i].ad>>nets[i].w;
  cin>>np;pads.resize(np);for(auto&p:pads){int k;cin>>p.net>>p.kat>>k;p.v.resize(k);for(auto&q:p.v)cin>>q.first>>q.second;}
  cin>>nk; int nh,npool=0;cin>>nh;vector<vector<char>> izM(nn+1);vector<vector<int>> izL(nn+1);for(auto&p:pads)if(p.net<0)npool=max(npool,-p.net);for(auto&v:izM)v.assign(npool+1,0);for(int i=0;i<nh;i++){int n,k;cin>>n>>k;while(k--){int q;cin>>q;izM[n][q]=1;izL[n].push_back(q);}}
  auto izn=[&](int e,int n){return e==0||e==n||(e>nn&&izM[n][e-nn]);};
  struct Y{int kat;int tur;vector<P>v;};vector<Y> ys(nk);for(auto&y:ys){int k;cin>>y.kat>>y.tur>>k;y.v.resize(k);for(auto&q:y.v)cin>>q.first>>q.second;}
  S=W*H; double ws[2]={0.2,0.3};
  // sabit engel: o[wc][hucre], ov[hucre]: 0 serbest, >0 yalniz o hat, -1 kapali
  vector<int> o[2],ov(S,0); for(auto&x:o)x.assign(2*S,0);
  auto isle=[&](int&h,int n){if(h==0)h=n;else if(h!=n)h=-1;};
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){double X=x*G,Yy=y*G,e=min(min(X,(W-1)*G-X),min(Yy,(H-1)*G-Yy));
    for(int w=0;w<2;w++)if(e<ED+ws[w]/2-1e-6)for(int l=0;l<2;l++)o[w][id(l,x,y)]=-1; if(e<ED+VR-1e-6)ov[y*W+x]=-1;}
  auto tara=[&](const vector<P>&v,double pay,auto f){double x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;for(auto&q:v){x0=min(x0,q.first);x1=max(x1,q.first);y0=min(y0,q.second);y1=max(y1,q.second);}
    for(int y=max(0,(int)((y0-pay)/G));y<=min(H-1,(int)((y1+pay)/G)+1);y++)for(int x=max(0,(int)((x0-pay)/G));x<=min(W-1,(int)((x1+pay)/G)+1);x++)f(x,y,dpoly(P(x*G,y*G),v));};
  vector<vector<vector<int>>> hedef(nn+1);vector<vector<int>> havC(npool+1);vector<vector<int>> hbT[2],hbV(npool+1);for(auto&x:hbT)x.resize(npool+1);
  for(auto&p:pads){vector<int> cel; double en=1e9;int eni=-1;
    int pn=p.net>0?p.net:p.net<0?nn-p.net:-1;
    tara(p.v,1.2,[&](int x,int y,double d){for(int l=0;l<2;l++)if(p.kat==2||p.kat==l)for(int w=0;w<2;w++)if(d<CL+ws[w]/2-1e-4){isle(o[w][id(l,x,y)],pn);if(p.net<0)hbT[w][-p.net].push_back(id(l,x,y));}
      if(d<CL+VR-1e-4){isle(ov[y*W+x],pn);if(p.net<0)hbV[-p.net].push_back(y*W+x);}
      if(p.net!=0){ // pad ici hucre
        double ic_=0; if(d==0){double b=1e9;for(size_t i=0,j=p.v.size()-1;i<p.v.size();j=i++)b=min(b,dseg(P(x*G,y*G),p.v[j],p.v[i]));ic_=b; for(int l=0;l<2;l++)if(p.kat==2||p.kat==l){if(ic_>=0.1-1e-6)cel.push_back(id(l,x,y));}
          if(-ic_<en){en=-ic_;eni=id(p.kat==1?1:0,x,y);}}}});
    if(p.net!=0){if(cel.empty()&&eni>=0)cel.push_back(eni);if(p.net>0)hedef[p.net].push_back(cel);else havC[-p.net]=cel;}
    // pad ustune via koyma (lehim akar): kendi hattina da kapali
    tara(p.v,0.6,[&](int x,int y,double d){if(d<VR+0.02)ov[y*W+x]=-1;});
  }
  for(auto&y:ys)tara(y.v,1.2,[&](int x,int yy,double d){ if(y.tur&1)for(int l=0;l<2;l++)if(y.kat==2||y.kat==l)for(int w=0;w<2;w++)if(d<ws[w]/2+(y.tur&4?CL:0)-1e-4)o[w][id(l,x,yy)]=-1; if(y.tur&2)if(d<VR+(y.tur&4?CL:0)-1e-4)ov[yy*W+x]=-1;});
  // dinamik doluluk: gt[wc][hucre], gv[hucre]
  vector<short> gt[2],gv(S,0);for(auto&x:gt)x.assign(2*S,0); vector<float> ht(2*S,0),hv(S,0);
  auto disk=[&](double r){vector<pair<int,int>> v;int k=r/G+1;for(int y=-k;y<=k;y++)for(int x=-k;x<=k;x++)if(hypot(x,y)*G<r-1e-4)v.push_back({x,y});return v;};
  vector<pair<int,int>> dtt[2][2],dtv[2],dvt[2],dvv=disk(2*VR+CL); for(int i=0;i<2;i++){for(int j=0;j<2;j++)dtt[i][j]=disk(ws[i]/2+ws[j]/2+CL+0.002);dtv[i]=disk(ws[i]/2+VR+CL);}
  struct Yol{vector<vector<int>> h;vector<int> via;vector<int> uT[2];vector<int> uV;int hav=0;};vector<Yol> yol(nn+1);
  auto wc=[&](int n){return nets[n].w>0.25?1:0;};
  vector<int> pc(2*S,0),hs(npool+1,0);vector<double> hp(npool+1,0);for(int p=1;p<=npool;p++)for(int q:havC[p])pc[q]=p;
  vector<int> isT(2*S,0),isV(S,0);int damga=0;
  auto ekle=[&](int n){Yol&y=yol[n];int w=wc(n);for(auto&u:y.uT)u.clear();y.uV.clear();
    for(int k=0;k<2;k++){damga++;for(int i:hbT[k][y.hav])if(isT[i]!=damga){isT[i]=damga;y.uT[k].push_back(i);}for(int hi=0;hi<=(int)y.h.size();hi++)for(int q:(hi<(int)y.h.size()?y.h[hi]:havC[y.hav])){int l=q/S,yy=(q%S)/W,x=q%W;x=(q%S)%W;for(auto&d:dtt[w][k]){int X=x+d.first,Y=yy+d.second;if(X<0||Y<0||X>=W||Y>=H)continue;int i=id(l,X,Y);if(isT[i]!=damga){isT[i]=damga;y.uT[k].push_back(i);}}}
      for(int v:y.via){int yy=v/W,x=v%W;for(auto&d:dtv[k]){int X=x+d.first,Y=yy+d.second;if(X<0||Y<0||X>=W||Y>=H)continue;for(int l=0;l<2;l++){int i=id(l,X,Y);if(isT[i]!=damga){isT[i]=damga;y.uT[k].push_back(i);}}}}
      for(int i:y.uT[k])gt[k][i]++;}
    damga++;for(int i:hbV[y.hav])if(isV[i]!=damga){isV[i]=damga;y.uV.push_back(i);}for(int hi=0;hi<=(int)y.h.size();hi++)for(int q:(hi<(int)y.h.size()?y.h[hi]:havC[y.hav])){int yy=(q%S)/W,x=(q%S)%W;for(auto&d:dtv[w]){int X=x+d.first,Y=yy+d.second;if(X<0||Y<0||X>=W||Y>=H)continue;int i=Y*W+X;if(isV[i]!=damga){isV[i]=damga;y.uV.push_back(i);}}}
    for(int v:y.via){int yy=v/W,x=v%W;for(auto&d:dvv){int X=x+d.first,Y=yy+d.second;if(X<0||Y<0||X>=W||Y>=H)continue;int i=Y*W+X;if(isV[i]!=damga){isV[i]=damga;y.uV.push_back(i);}}}
    for(int i:y.uV)gv[i]++;hs[y.hav]++;};
  auto sil=[&](int n){Yol&y=yol[n];for(int k=0;k<2;k++)for(int i:y.uT[k])gt[k][i]--;for(int i:y.uV)gv[i]--;for(auto&u:y.uT)u.clear();y.uV.clear();y.h.clear();y.via.clear();if(y.uT[0].size()||1)hs[y.hav]--;y.hav=0;};
  vector<double> best(2*S);vector<int> from(2*S);vector<int> seen(2*S,0);int tur=0;double pres=0.6,hh=c>4?atof(a[4]):1.0,pg=c>5?atof(a[5]):1.3,pm=c>6?atof(a[6]):40;
  mt19937 rng(seed);
  double yon=c>7?atof(a[7]):1.0,yap=c>8?atof(a[8]):1.0;int sure=c>9?atoi(a[9]):40;int fail=0;bool atla=false;
  auto rota=[&](int n)->bool{Yol&y=yol[n];int w=wc(n);auto T=hedef[n];int vk=-1;if(izL[n].size()){vk=T.size();vector<int> u;for(int p:izL[n])for(int q:havC[p])u.push_back(q);T.push_back(u);}int k=T.size();if(k<2)return true;vector<char> bagli(k,0);vector<int> agac;
    unordered_map<int,vector<int>> ait;for(int i=0;i<k;i++)for(int q:T[i])ait[q].push_back(i);vector<char> pas(k,0);
    // pad'lerin altina giren via-hazir pad (iki katli) hucreleri zaten her iki katta
    auto kat=[&](int i,int q0=-1){bagli[i]=1;if(i==vk){for(int p:izL[n])if(find(havC[p].begin(),havC[p].end(),q0)!=havC[p].end()){y.hav=p;for(int q:havC[p])agac.push_back(q);}return;}for(int q:T[i])agac.push_back(q);};
    kat(0);int kalan=k-1;bool ok=true;
    while(kalan){tur++;priority_queue<pair<double,int>,vector<pair<double,int>>,greater<>> Q;for(int q:agac){best[q]=0;from[q]=-1;seen[q]=tur;Q.push({0,q});}
      int son=-1;
      while(!Q.empty()){auto[d,q]=Q.top();Q.pop();if(d>best[q]+1e-9)continue;auto it=ait.find(q);if(it!=ait.end()){for(int i:it->second)if(!bagli[i]){son=q;break;}if(son>=0)break;}
        int l=q/S,yy=(q%S)/W,x=(q%S)%W;
        static const int DX[]={1,-1,0,0,1,1,-1,-1},DY[]={0,0,1,-1,1,-1,1,-1};
        for(int t=0;t<8;t++){int X=x+DX[t],Y=yy+DY[t];if(X<0||Y<0||X>=W||Y>=H)continue;int i=id(l,X,Y);int e=o[w][i];if(!izn(e,n)){ // kalin iz ince pad'e: kendi pad'inin icindeyse izin ver
              if(!(ait.count(i)))continue;}
          double c=(t<2?(l==0?yon:1):t<4?(l==1?yon:1):1.4142*(1+yon)/2)*(1+ht[i])*(1+pres*gt[w][i]);if(pc[i]&&pc[i]!=pc[q])c+=20*pres*hs[pc[i]]+hp[pc[i]];
          if(yap>1){bool y_=0;for(int u=0;u<4&&!y_;u++){int A=X+2*DX[u],B_=Y+2*DY[u];if(A<0||B_<0||A>=W||B_>=H){y_=1;break;}int j=id(l,A,B_);if(!izn(o[w][j],n)||gt[w][j])y_=1;}if(!y_)c*=yap;}
          double nd=d+c;if(seen[i]!=tur||nd<best[i]-1e-9){seen[i]=tur;best[i]=nd;from[i]=q;Q.push({nd,i});}}
        int v=yy*W+x,i=id(1-l,x,yy);int e=ov[v];if(izn(e,n)){int e2=o[w][i];if(izn(e2,n)){double c=viaM*(1+hv[v])*(1+pres*gv[v]);double nd=d+c;if(seen[i]!=tur||nd<best[i]-1e-9){seen[i]=tur;best[i]=nd;from[i]=q;Q.push({nd,i});}}}
      }
      if(son<0){ok=false;if(atla){fail++;agac.clear();int i=0;while(bagli[i])i++;kat(i);kalan--;continue;}fail+=kalan;break;}
      vector<int> seg;int q=son;while(q>=0){seg.push_back(q);int f=from[q];if(f>=0&&f/S!=q/S){y.via.push_back(q%S);y.h.push_back(seg);seg.clear();}
        q=f;}
      y.h.push_back(seg);for(auto&s:y.h)for(int q2:s)agac.push_back(q2);
      for(int i:ait[son])if(!bagli[i]){kat(i,son);kalan--;}
      for(auto&s:y.h)for(int q2:s){auto it=ait.find(q2);if(it!=ait.end())for(int i:it->second)if(!bagli[i]&&i!=vk){kat(i);kalan--;}}
    }
    return ok;};
  int gnd=0;vector<int> sira;for(int i=1;i<=nn;i++){if(nets[i].ad=="GND"&&!getenv("GNDICI")){gnd=i;continue;}if(hedef[i].size()+(izL[i].size()?1:0)>1&&!(getenv("ATLA")&&strstr(getenv("ATLA"),(","+nets[i].ad+",").c_str())))sira.push_back(i);}
  int eniyi=1e9;vector<array<double,4>> ckay;vector<Yol> kayit;vector<string> kot;
  if(getenv("BASLA")){ // onceki sonuctan devam
    ifstream f(getenv("BASLA"));string l;while(getline(f,l)){istringstream q(l);char t;int n;q>>t>>n;if(t=='C'||n<1||n>nn||(nets[n].ad=="GND"&&!getenv("GNDICI")))continue;
      if(t=='A'){if(npool)q>>yol[n].hav;}else if(t=='V'){double x,y;q>>x>>y;yol[n].via.push_back(lround(y/G)*W+lround(x/G));}
      else if(t=='T'){int k;double x,y,X,Y;q>>k>>x>>y>>X>>Y;int a=lround(x/G),b_=lround(y/G),A=lround(X/G),B_=lround(Y/G);int m=max(abs(A-a),abs(B_-b_));vector<int> h;for(int i=0;i<=m;i++)h.push_back(id(k,a+(m?(A-a)*i/m:0),b_+(m?(B_-b_)*i/m:0)));yol[n].h.push_back(h);}}
    kayit=yol;for(int n:sira)ekle(n);maxit=0;eniyi=1e8;pres=pm;}
  for(int it=0;it<maxit;it++){fail=0;shuffle(sira.begin(),sira.end(),rng);vector<string> f;for(int n:sira){sil(n);if(!rota(n))f.push_back(nets[n].ad);ekle(n);}
    int ck=0;set<int> cn;vector<array<double,4>> cl;for(int n:sira){int w=wc(n);auto&y=yol[n];unordered_map<int,int> say;bool b=0;for(auto&s:y.h)for(int q:s)if(gt[w][q]>1){ht[q]+=hh;ck++;b=1;cl.push_back({(double)(q/S),((q%S)%W)*G,((q%S)/W)*G,(double)n});}for(int v:y.via)if(gv[v]>1){hv[v]+=hh*2;ck++;b=1;cl.push_back({2,(v%W)*G,(v/W)*G,(double)n});}if(y.hav&&hs[y.hav]>1){hp[y.hav]+=5*hh;ck+=5;b=1;}if(b)cn.insert(n);}
    int puan=ck+fail*10000;if(puan<eniyi){eniyi=puan;ckay=cl;kayit=yol;kot=f;for(int n:cn)kot.push_back("cakisma:"+nets[n].ad);}
    if(it%10==0||!puan)cerr<<"tur "<<it<<" cakisma "<<ck<<" yolsuz "<<fail<<" hat "<<cn.size()<<"\n";
    if(!puan)break;pres=min(pres*pg,pm);}
  if(eniyi){ // ikinci asama: hatlar tek tek cizilir, cakistigi hatlar sokulup siraya girer
    for(int n:sira)sil(n); auto t0=chrono::steady_clock::now(); deque<int> kuy; vector<int> say(nn+1,0);
    fill(ht.begin(),ht.end(),0.f);fill(hv.begin(),hv.end(),0.f);
    for(int n:sira){yol[n]=kayit[n];yol[n].uT[0].clear();yol[n].uT[1].clear();yol[n].uV.clear();ekle(n);kuy.push_back(n);}
    shuffle(kuy.begin(),kuy.end(),rng);vector<char> icinde(nn+1,1);vector<int> isr(2*S,0),isrv(S,0);int dm=0,adim=0;size_t enaz=1e9;
    auto puanla=[&](vector<string>&ad,vector<array<double,4>>&cl){int ck=0;for(int n:sira){int w=wc(n);bool b=0;for(auto&s:yol[n].h)for(int q:s)if(gt[w][q]>1){ck++;b=1;cl.push_back({(double)(q/S),((q%S)%W)*G,((q%S)/W)*G,(double)n});}for(int v:yol[n].via)if(gv[v]>1){ck++;b=1;cl.push_back({2,(v%W)*G,(v/W)*G,(double)n});}if(yol[n].hav&&hs[yol[n].hav]>1){ck+=5;b=1;}if(b||yol[n].h.empty())ad.push_back("cakisma:"+nets[n].ad);}return ck;};
    pres=pm;
    while(!kuy.empty()){ if(chrono::duration<double>(chrono::steady_clock::now()-t0).count()>sure)break; adim++;
      int n=kuy.front();kuy.pop_front();icinde[n]=0;sil(n);rota(n);ekle(n);say[n]++;int w=wc(n);dm++;
      bool cak=0;if(yol[n].hav&&hs[yol[n].hav]>1){hp[yol[n].hav]+=5*hh;for(int m:sira)if(m!=n&&!icinde[m]&&yol[m].hav==yol[n].hav){icinde[m]=1;kuy.push_back(m);}}for(auto&s:yol[n].h)for(int q:s)if(gt[w][q]>1){isr[q]=dm;ht[q]+=hh;cak=1;}for(int v:yol[n].via)if(gv[v]>1){isrv[v]=dm;hv[v]+=2*hh;cak=1;}
      if(cak)for(int m:sira)if(m!=n&&!icinde[m]){bool b=0;for(int q:yol[m].uT[w])if(isr[q]==dm){b=1;break;}if(!b)for(int v:yol[m].uV)if(isrv[v]==dm){b=1;break;}if(b&&yol[n].hav&&yol[m].hav&&yol[n].hav!=yol[m].hav&&izM[n][yol[m].hav]&&izM[m][yol[n].hav]&&rng()%4==0){ // pin takasi
          int a_=yol[n].hav,b_=yol[m].hav;auto In=izL[n],Im=izL[m];sil(n);sil(m);izL[n]={b_};izL[m]={a_};rota(n);ekle(n);rota(m);ekle(m);izL[n]=In;izL[m]=Im;
          for(int z:{n,m})if(!icinde[z]){icinde[z]=1;kuy.push_back(z);}break;}
        if(b){icinde[m]=1;if(rng()%4)kuy.push_back(m);else kuy.push_front(m);}}
      if(kuy.size()<=6||adim%50==0){vector<string> ad;vector<array<double,4>> cl;int ck=puanla(ad,cl);if(ck<eniyi){eniyi=ck;kayit=yol;kot=ad;ckay=cl;}}
      enaz=min(enaz,kuy.size()); if(adim%1200==0&&eniyi>0){for(int n:sira){sil(n);}for(int n:sira){yol[n]=kayit[n];yol[n].uT[0].clear();yol[n].uT[1].clear();yol[n].uV.clear();ekle(n);}fill(ht.begin(),ht.end(),0.f);fill(hv.begin(),hv.end(),0.f);kuy.clear();for(int n:sira){icinde[n]=1;kuy.push_back(n);}shuffle(kuy.begin(),kuy.end(),rng);enaz=1e9;}
      if(adim%400==0){for(auto&x:ht)x*=0.5f;for(auto&x:hv)x*=0.5f;cerr<<"kuyruk "<<kuy.size()<<" en az "<<enaz<<" en iyi "<<eniyi<<"\n";}}
  }
  if(!eniyi){ // ucuncu asama: cakisma yokken yollari kisalt
    for(int n:sira)sil(n);for(int n:sira){yol[n]=kayit[n];yol[n].uT[0].clear();yol[n].uT[1].clear();yol[n].uV.clear();ekle(n);}
    fill(ht.begin(),ht.end(),0.f);fill(hv.begin(),hv.end(),0.f);fill(hp.begin(),hp.end(),0.);pres=1e5;yon=1;yap=1;
    auto uz=[&](Yol&y,int n){double u=0;for(auto&s:y.h)for(size_t i=1;i<s.size();i++){int d=abs(s[i]-s[i-1]);u+=(d==1||d==W)?1:1.4142;}u+=viaM*y.via.size();return u*(nets[n].ad=="XCLK"?1:1);};
    for(int r=0;r<8;r++){shuffle(sira.begin(),sira.end(),rng);for(int n:sira){Yol e=yol[n];sil(n);bool ok=rota(n);ekle(n);bool c=!ok||hs[yol[n].hav]>1&&yol[n].hav;int w=wc(n);for(auto&s:yol[n].h)for(int q:s)if(gt[w][q]>1)c=1;for(int v:yol[n].via)if(gv[v]>1)c=1;
        if(c||(r%2==0?uz(yol[n],n)>uz(e,n)+1e-6:0)){sil(n);yol[n]=e;yol[n].uT[0].clear();yol[n].uT[1].clear();yol[n].uV.clear();ekle(n);}}}
    kayit=yol;for(int n:sira)cerr<<nets[n].ad<<" "<<lround(uz(yol[n],n)*G)<<"/"<<yol[n].via.size()<<"; ";cerr<<"\n";}
  for(auto&q:ckay)printf("C %d %.2f %.2f %d\n",(int)q[0],q[1],q[2],(int)q[3]);
  // GND en son, digerleri sabit engel: ulasilamayan ped bakir dolguya kalir
  for(int n:sira)sil(n);yol=kayit;for(int n:sira){yol[n].uT[0].clear();yol[n].uT[1].clear();yol[n].uV.clear();ekle(n);}
  if(gnd&&!eniyi){for(int w=0;w<2;w++)for(int i=0;i<2*S;i++)if(gt[w][i]&&o[w][i]!=-1)o[w][i]=-1;for(int i=0;i<S;i++)if(gv[i])ov[i]=-1;
    fail=0;atla=true;rota(gnd);cerr<<"GND ulasilamayan ped "<<fail<<"\n";kayit[gnd]=yol[gnd];sira.push_back(gnd);}
  cerr<<"en iyi "<<eniyi;for(auto&s:kot)cerr<<" "<<s;cerr<<"\n";
  for(int n:sira)if(kayit[n].hav)printf("A %d %d\n",n,kayit[n].hav);
  for(int n:sira){for(auto&s:kayit[n].h){if(s.size()<2)continue;size_t i=0;while(i+1<s.size()){int d=s[i+1]-s[i];size_t j=i+1;while(j+1<s.size()&&s[j+1]-s[j]==d)j++;
        auto X=[&](int q){return ((q%S)%W)*G;};auto Y=[&](int q){return ((q%S)/W)*G;};printf("T %d %d %.3f %.3f %.3f %.3f\n",n,s[i]/S,X(s[i]),Y(s[i]),X(s[j]),Y(s[j]));i=j;}}
    set<int> u(kayit[n].via.begin(),kayit[n].via.end());for(int v:u)printf("V %d %.3f %.3f\n",n,(v%W)*G,(v/W)*G);}
  return eniyi?2:0;}
