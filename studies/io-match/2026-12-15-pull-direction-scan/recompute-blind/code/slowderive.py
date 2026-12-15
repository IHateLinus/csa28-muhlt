"""Separate plain-python derivation of a few R and T cells."""
import csv,gzip,math
from collections import defaultdict
P='/ceph/users/yagil/muhlt/blind-2026-12-15-matchcuts/'
def q(v,f):
    v=sorted(v); h=(len(v)-1)*f; i=int(h); return v[i]+(h-i)*(v[min(i+1,len(v)-1)]-v[i])
rows=defaultdict(list)
for r in csv.DictReader(gzip.open(P+'signal/segments.csv.gz','rt')):
    if r['own']=='1' and r['is_true_muon_track']=='1' and int(r['evt'])%2==0: rows[(r['sample'],r['file'],r['ev'],r['trk'],r['det'],r['st'])].append(r)
def cell(x,y,f,det,st,plo,phi,elo,ehi):
    X=[];H=[]
    for k,g in rows.items():
        if k[4]!=det or k[5]!=st or not(plo<=float(g[0]['trk_pt'])<phi and elo<=abs(float(g[0]['trk_eta']))<ehi): continue
        d=[z for z in g if z[x]!='']
        if d: X.append(min(float(z[x]) for z in d))
        h=[z for z in d if z['has_v']=='1']
        if h: b=min(h,key=lambda z:float(z[x])); H.append((float(b[x]),b[y]))
    cx=q(X,f); Y=[float(b) for a,b in H if a<cx and b!='']; return len(X),cx,len(Y),q(Y,f)
print('R 3-4 endcap 2/1',cell('u','v',.995,'2','1',0,4,1.24,9)); print('R 4-5 endcap 2/4',cell('u','v',.995,'2','4',4,5,1.24,9))
print('R 5-10 endcap 1/1 pooled with overlap, Cx only',cell('u','v',.995,'1','1',5,10,.83,9)); print('R 5-10 endcap 1/1 all regions, Cy source, own Cx',cell('u','v',.995,'1','1',5,10,0,9))
print('T q.9925 3-4 endcap 2/1',cell('s','t',.9925,'2','1',0,4,1.24,9)); print('T q.99 10-200 barrel 1/2',cell('s','t',.99,'1','2',10,200,0,.83))
