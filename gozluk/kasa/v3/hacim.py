# STL hacmi (mm³): kontrol.sh için
import sys,re
t=open(sys.argv[1],errors='ignore').read()
v=[tuple(map(float,m)) for m in re.findall(r'vertex\s+(\S+)\s+(\S+)\s+(\S+)',t)]
V=0
for i in range(0,len(v),3):
    a,b,c=v[i:i+3]
    V+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
print(round(abs(V),4))
