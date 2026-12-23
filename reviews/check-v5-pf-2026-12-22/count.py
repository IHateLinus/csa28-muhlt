import csv, sys, collections
from scipy.stats import beta, binom_test
F=sys.argv[1]
rows=[]; bad=[]
with open(F,newline='') as f:
    r=csv.reader(f); hdr=next(r); n=len(hdr)
    for i,row in enumerate(r,start=2):
        if len(row)!=n: bad.append((i,'ncols',len(row))); continue
        rows.append((i,dict(zip(hdr,row))))
print('header cols',n,'data rows',len(rows)+len(bad),'wrong-ncols',bad[:10])
key=lambda d:(d['run'],d['lumi'],d['event'],d['genPt'],d['genEta'])
g=collections.defaultdict(dict); dup=[]; colls=collections.Counter(); odd=[]
for i,d in rows:
    colls[d['coll']]+=1
    for c in ('matched','isMuon','isLoose'):
        if d[c] not in ('0','1'): odd.append((i,c,d[c]))
    try: float(d['genEta']); float(d['genPt'])
    except: odd.append((i,'gen',d['genPt'],d['genEta']))
    k=key(d)
    if d['coll'] in g[k]:
        dup.append((i,k,d['coll'], d==g[k][d['coll']][1]))
    else: g[k][d['coll']]=(i,d)
print('coll values',dict(colls))
print('odd values (first 10)',len(odd),odd[:10])
print('duplicate (gen muon,coll) rows',len(dup),dup[:10])
print('distinct gen muons',len(g))
print('gen muons by set of methods present',collections.Counter(''.join(sorted(v)) for v in g.values()))
print('matched pattern among ABC-present',collections.Counter(tuple(v[c][1]['matched'] for c in 'ABC') for v in g.values() if set(v)>={'A','B','C'}))
def cp(k,N,cl=0.68):
    a=(1-cl)/2
    lo=0 if k==0 else beta.ppf(a,k,N-k+1); hi=1 if k==N else beta.ppf(1-a,k+1,N-k)
    return f"{k} ({100*k/N:.2f}% [{100*lo:.2f}, {100*hi:.2f}])"
den={'barrel':[], 'endcap':[]}
for k,v in g.items():
    if all(c in v and v[c][1]['matched']=='1' for c in 'ABC'):
        den['barrel' if abs(float(k[4]))<1.2 else 'endcap'].append({c:v[c][1] for c in 'ABC'})
for reg,L in den.items():
    N=len(L); print('\n==',reg,'N =',N)
    for c in 'ABC': print(' isMuon',c, cp(sum(d[c]['isMuon']=='1' for d in L),N))
    BnA=sum(d['B']['isMuon']=='1' and d['A']['isMuon']!='1' for d in L)
    AnB=sum(d['A']['isMuon']=='1' and d['B']['isMuon']!='1' for d in L)
    print(' isMuon B not A',BnA,' A not B',AnB)
    for c in 'AB': print(' isLoose',c, cp(sum(d[c]['isLoose']=='1' for d in L),N))
    for c in 'AB': print(' fail isMuon & nMatchesArb==2',c, sum(d[c]['isMuon']!='1' and d[c]['nMatchesArb']=='2' for d in L))
    nd=BnA+AnB
    print(' McNemar exact two-sided p =', binom_test(BnA,nd,0.5) if nd else 'n/a (no discordant)')
    print(' nMatchesArb values A',collections.Counter(d['A']['nMatchesArb'] for d in L).most_common(8))
print('\n-- extra checks')
print('odd value counter (col,value):',collections.Counter((o[1],o[2]) for o in odd if o[1]!='gen'))
for reg,L in den.items():
    for c in 'ABC':
        print(reg,c,'isMuon values',dict(collections.Counter(d[c]['isMuon'] for d in L)),'isMuon x isLoose',dict(collections.Counter((d[c]['isMuon'],d[c]['isLoose']) for d in L)))
    for c in 'AB':
        print(reg,c,'fail isMuon nMatchesArb dist',dict(collections.Counter(d[c]['nMatchesArb'] for d in L if d[c]['isMuon']!='1')))
print('rows with matched=-2 sample:')
for i,d in rows:
    if d['matched']=='-2': print(i,[d[h] for h in hdr][:12]); break
print('eta exactly |1.2|:',sum(abs(float(k[4]))==1.2 for k in g))
print('min/max genPt',min(float(k[3]) for k in g),max(float(k[3]) for k in g),'max|eta|',max(abs(float(k[4])) for k in g))
