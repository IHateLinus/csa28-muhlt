"""second one-by-one version of sections 2 and 3, pure python, no shared functions. Compares with the csv of stage2_counts.py"""
import numpy as np,glob,math,csv,collections
W='/ceph/users/yagil/muhlt/blind-2026-12-17-timecut-pairs/'; N=collections.Counter()
def dr(a,b):
    d=abs(a[2]-b[2])
    while d>math.pi: d=abs(d-2*math.pi)
    return math.sqrt((a[1]-b[1])**2+d*d)
def rg(e): e=abs(e); return 'barrel' if e<0.83 else 'overlap' if e<1.24 else 'endcap'
def m2(a,b): # via sum of energies
    px=py=pz=E=0
    for m in(a,b):
        p=m[0]*math.cosh(m[1]); px+=m[0]*math.cos(m[2]);py+=m[0]*math.sin(m[2]);pz+=m[0]*math.sinh(m[1]);E+=math.sqrt(p*p+0.10566**2)
    return math.sqrt(E*E-px*px-py*py-pz*pz)
ev=[];dzs=[]
for s in('BsToMuMu','ZMM','MinBias'):
    A=collections.defaultdict(list)
    for r in np.load(W+f'inputs/stored_muons_{s}.npz')['M'].tolist():
        if r[3]>3: A[int(r[0]),int(r[1]),int(r[2])].append((r[3],r[4],r[5],r[6],r[7],True))
    for f in glob.glob(W+f'check/work/slow/{s}_*.npz'):
        z=np.load(f); d={k:z[k].tolist() for k in z.files if k not in('seg','st','sample')}; st=z['st'].tolist(); o=dict(trk=0,l1tkfix=0,tp=0,pumu=0)
        for i in range(len(d['evt'])):
            R={}
            for p in o: R[p]=range(o[p],o[p]+d['n_'+p][i]); o[p]+=d['n_'+p][i]
            odd=d['evt'][i]%2; h='odd' if odd else 'even'
            L=[(0,d['l1tkfix_eta'][j],d['l1tkfix_phi'][j]) for j in R['l1tkfix'] if d['l1tkfix_pt'][j]>2]
            M=collections.defaultdict(list)
            if odd: M['A']=A[d['run'][i],d['lumi'][i],d['evt'][i]]
            for j in R['trk']:
                t=(d['trk_pt'][j],d['trk_eta'][j],d['trk_phi'][j],d['trk_q'][j],d['trk_dz'][j]); r=rg(t[1])
                for w,x in((0,''),(1,'W')):
                    n=sum(st[w][j])
                    if n==0: continue
                    l=any(dr(t,q)<0.025 for q in L); U=n>=(2 if r=='endcap' else 1); V=n>=2; t2=t+(l,)
                    if U and l: M['M1'+x].append(t2)
                    if U and l or V: M['M2'+x].append(t2)
                    if U: M['M3'+x].append(t2)
                    if V: M['M4'+x].append(t2)
            ms=['A']*odd+[a+b for a in('M1','M2','M3','M4') for b in('','W')]
            tp=[(d['tp_pt'][j],d['tp_eta'][j],d['tp_phi'][j],d['tp_q'][j],math.sqrt(d['tp_vx'][j]**2+d['tp_vy'][j]**2)) for j in R['tp']]
            T=[t for t in tp if t[0]>3 and abs(t[1])<2.4 and t[4]<1]
            if s=='MinBias':
                G=[t for t in tp if t[0]>2]+[(0,d['pumu_eta'][j],d['pumu_phi'][j]) for j in R['pumu'] if d['pumu_pt'][j]>2 and d['pumu_bx'][j]==0]
                for m in ms:
                    for u in M[m]: N['real' if any(dr(u,g)<0.05 for g in G) else 'fakes',h,m,rg(u[1])]+=1
            else:
                for t in T:
                    for m in ms: N['found',s,h,m,rg(t[1])]+=any(dr(t,u)<0.05 for u in M[m])
                if not(len(T)==2 and T[0][3]*T[1][3]<0): continue
            for op,m in dict(PA='A',P1='M1',P1W='M1W',P2='M2',P2W='M2W',P3='M3',P3W='M3W').items():
                if m not in ms: continue
                u=M[m]; P=[]
                if s=='MinBias': P=[(u[a],u[b]) for a in range(len(u)) for b in range(a+1,len(u))]
                elif u:
                    c=[min(range(len(u)),key=lambda k:dr(t,u[k])) for t in T]
                    if c[0]!=c[1] and all(dr(t,u[k])<0.05 for t,k in zip(T,c)): P=[(u[c[0]],u[c[1]])]
                P=[(a[3]*b[3]<0,abs(a[4]-b[4]),m2(a,b)) for a,b in P if a[5] or b[5]]
                ev.append((s,h,op,P))
                if op=='P3' and not odd and s!='MinBias': dzs+=[p[1] for p in P if p[0]]
dzs.sort(); x=0.995*(len(dzs)-1); k=int(x); Z=dzs[k]+(x-k)*(dzs[k+1]-dzs[k]); print('Z',Z,len(dzs))
for s,h,op,P in ev:
    c=[p for p in P if p[0] and p[1]<Z]
    for n,v in(('pair',P),('charge_dz',c),('mass_4.5_6.5',[p for p in c if 4.5<p[2]<6.5]),('mass_gt12',[p for p in c if p[2]>12])): N['P',s,h,op,n]+=bool(v)
bad=tot=0
R=lambda f:csv.DictReader(open(W+'check/out/'+f))
for r in R('found.csv'):
    if r['region']!='all' and r['sample']!='both': tot+=1; bad+=N['found',r['sample'],r['half'],r['method'],r['region']]!=int(r['found'])
for r in R('fakes_minbias.csv'):
    if r['region']!='all':
        for k in('real','fakes'): tot+=1; bad+=N[k,r['half'],r['method'],r['region']]!=int(r[k])
for r in R('pairs.csv'):
    if r['sample']!='both': tot+=1; bad+=N['P',r['sample'],r['half'],r['option'],r['cut']]!=int(r['passed'])
print('counts compared',tot,'different',bad)
