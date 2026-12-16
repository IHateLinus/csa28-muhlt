import pickle,glob,csv,math,os,sys,collections
import numpy as np
B='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/check/'
sys.path.insert(0,B+'code'); from extract import dr,region
evs=[]
fs=sorted(glob.glob(B+'work/*.pkl'),key=lambda f:int(os.path.basename(f)[:-4])); assert len(fs)==110
infos=[]
for f in fs: e,i=pickle.load(open(f,'rb')); evs+=e; infos.append((e[0]['samp'],i))
seen=collections.Counter((e['samp'],)+e['id'] for e in evs); print('duplicate events',sum(v-1 for v in seen.values()))
print('file totals',{k:sum(i[k] for _,i in infos) for k in infos[0][1]})
SIG=['BsToMuMu','ZMM']; MET=['M1','P','Q','R','S','T']; RN=['barrel','overlap','endcap']; PAR=['odd','even']
NEED={'P':lambda p,r:(1,1,2)[r],'Q':lambda p,r:2,'R':lambda p,r:1,'S':lambda p,r:(1,1,2)[r] if p<5 else 2,'T':lambda p,r:1 if p<5 else 2}
pc=lambda m: bin(m).count('1')
def out(name,head,rows):
    with open(B+'out/'+name+'.csv','w',newline='') as f: w=csv.writer(f); w.writerow(head); w.writerows(rows)
    print('\n## '+name+'.csv'); print(' | '.join(head))
    for r in rows: print(' | '.join(str(x) for x in r))
EMPTY=np.zeros((0,3))
def sel(e,m):
    if m=='M1': return np.array(e['M1'],float).reshape(-1,3) if e['M1'] is not None else None
    return np.array([(t['pt'],t['eta'],t['phi']) for t in e['trk'] if pc(t['masks'][region(t['eta'])])>=NEED[m](t['pt'],region(t['eta']))],float).reshape(-1,3)
TM=[];MU=[]  # true muons; muons of methods in MinBias
evn=collections.Counter()
for ie,e in enumerate(evs):
    par=PAR[0] if e['id'][2]%2 else PAR[1]; e['par']=par; evn[e['samp'],par]+=1
    e['sel']={m:sel(e,m) for m in MET}
    if par=='even': assert e['M1'] is None
    tp=e['tp']; good=tp[(tp[:,0]>3)&(abs(tp[:,1])<2.4)&(tp[:,3]<1)]; e['good']=good
    if e['samp'] in SIG:
        tr=e['trk']
        # question 5: region for the station rule (and, second reading, also for the cuts) from nearest true muon
        def alt(cuts):
            o=[]
            for t in tr:
                r=region(good[np.argmin(dr(t['eta'],t['phi'],good[:,1],good[:,2])),1]) if len(good) else region(t['eta'])
                if pc(t['masks'][r if cuts else region(t['eta'])])>=NEED['P'](t['pt'],r): o.append((t['pt'],t['eta'],t['phi']))
            return np.array(o,float).reshape(-1,3)
        a1,a2=alt(False),alt(True)
        hit=lambda s,g: bool(len(s) and dr(s[:,1],s[:,2],g[1],g[2]).min()<0.05)
        for g in good:
            row=dict(samp=e['samp'],par=par,ev=ie,pt=g[0],eta=g[1],reg=region(g[1]))
            for m in MET: row[m]=None if e['sel'][m] is None else hit(e['sel'][m],g)
            row['Palt1'],row['Palt2']=hit(a1,g),hit(a2,g)
            row['trkreg']=region(e['sel']['P'][np.argmin(dr(e['sel']['P'][:,1],e['sel']['P'][:,2],g[1],g[2])),1]) if row['P'] else None
            TM.append(row)
    else:
        t=np.concatenate([tp[tp[:,0]>2][:,1:3],e['pu'][(e['pu'][:,0]>2)&(e['pu'][:,3]==0)][:,1:3]])
        for m in MET:
            if e['sel'][m] is None: continue
            for x in e['sel'][m]:
                MU.append((ie,par,m,region(x[1]),bool(len(t) and dr(x[1],x[2],t[:,0],t[:,1]).min()<0.05),x[0],x[1],x[2]))
out('files_check',['sample','files','events','odd','even','M1 events','M1 events not in ntuple','odd events without M1','even events with M1'],
  [(s,sum(a==s for a,_ in infos),*[sum(f(i) for a,i in infos if a==s) for f in (lambda i:i['n'],lambda i:i['odd'],lambda i:i['n']-i['odd'],lambda i:i['nedm'],lambda i:i['extra'],lambda i:i['oddmiss'],lambda i:i['evenin'])]) for s in SIG+['MinBias']])
REGS=[('all',None)]+[(n,i) for i,n in enumerate(RN)]
cnt=lambda s,p,r,f=lambda t:True:[t for t in TM if t['samp']==s and t['par']==p and (r is None or t['reg']==r) and f(t)]
rows=[]
for s in SIG: 
    for p in PAR: rows.append((s,p,evn[s,p],*[len(cnt(s,p,r)) for _,r in REGS]))
for p in PAR:
    c=[0]*4
    for e in evs:
        if e['samp']=='MinBias' and e['par']==p:
            for g in e['good']: c[0]+=1; c[1+region(g[1])]+=1
    rows.append(('MinBias (same selection)',p,evn['MinBias',p],*c))
out('1_events_true',['sample','half','events']+['true '+n for n,_ in REGS],rows)
eff=lambda k,n: (k,n,f'{100*k/n:.2f}',f'{100*math.sqrt(k*(n-k)/n)/n:.2f}') if n else (0,0,'-','-')
H=['found','true','percent','binomial error']
out('2a_found',['sample','half','region','method']+H,[(s,p,n,m)+eff(sum(t[m] for t in q),len(q)) for s in SIG for p in PAR for n,r in REGS for q in [cnt(s,p,r)] for m in MET if not(m=='M1' and p=='even')])
PB=[('3-4',3,4),('4-5',4,5),('5-10',5,10),('>10',10,1e9)]
out('2b_found_ptbins_BsToMuMu',['half','true pT','region','method']+H,[(p,bn,n,m)+eff(sum(t[m] for t in q),len(q)) for p in PAR for bn,lo,hi in PB for n,r in REGS for q in [cnt('BsToMuMu',p,r,lambda t:lo<=t['pt']<hi)] for m in MET if not(m=='M1' and p=='even')])
def cerr(v,N): v=np.array(list(v),float); return math.sqrt(max((v**2).sum()-v.sum()**2/N,0))
def per(m,p,r,real): 
    c=collections.Counter()
    for x in MU:
        if x[2]==m and x[1]==p and (r is None or x[3]==r) and x[4]==real: c[x[0]]+=1
    return c
rows=[]
for p in PAR:
    N=evn['MinBias',p]
    for n,r in REGS:
        for m in MET:
            if m=='M1' and p=='even': continue
            a,f=per(m,p,r,True),per(m,p,r,False); na,nf=sum(a.values()),sum(f.values())
            rows.append((p,n,m,na,f'{cerr(a.values(),N):.1f}',nf,f'{cerr(f.values(),N):.1f}',len(f),max(f.values(),default=0),f'{1000*nf/N:.2f}',f'{1000*cerr(f.values(),N)/N:.2f}'))
out('3_minbias',['half','region','method','real','err','fake','err','events with a fake','most fakes in one event','fakes per 1000 events','err'],rows)
rows=[];frows=[]
for o,ps in (('M1',['odd']),('Q',PAR),('R',PAR),('S',PAR)):
    for p in ps:
        for n,r in REGS:
            q=cnt('BsToMuMu',p,r); g=sum(t['P'] and not t[o] for t in q); l=sum(t[o] and not t['P'] for t in q)
            k=len(q); dd=g-l; er=math.sqrt(g+l-dd*dd/k)
            rows.append((f'P - {o}',p,n,k,sum(t['P'] for t in q),sum(t[o] for t in q),g,l,dd,f'{er:.1f}',f'{100*dd/k:.2f}',f'{100*er/k:.2f}'))
            N=evn['MinBias',p]; z=[]
            for real in (False,True):
                a,b=per('P',p,r,real),per(o,p,r,real); v=[a[i]-b[i] for i in set(a)|set(b)]
                z+=[sum(a.values()),sum(b.values()),sum(v),f'{cerr(v,N):.1f}']
            frows.append((f'P - {o}',p,n,*z))
out('4a_paired_found_BsToMuMu',['pair','half','region','true','found P','found other','gained by P','lost by P','net','err','net percent of true','err'],rows)
out('4b_paired_minbias',['pair','half','region','fake P','fake other','difference','err','real P','real other','difference','err'],frows)
out('5a_region_migration',['sample','half','true region','track region','muons found by P'],[(s,p,RN[a],RN[b],sum(t['trkreg']==b for t in cnt(s,p,a))) for s in SIG for p in PAR for a in range(3) for b in range(3)])
rows=[]
for s in SIG:
    for p in PAR:
        for n,r in REGS:
            q=cnt(s,p,r); P=[t for t in q if t['P']]
            rows.append((s,p,n,len(q),len(P),sum(t['trkreg']!=t['reg'] for t in P),sum(t['Palt1'] for t in q),sum(t['Palt1'] and not t['P'] for t in q),sum(t['P'] and not t['Palt1'] for t in q),sum(t['Palt2'] for t in q)))
out('5b_true_region_rule',['sample','half','true region','true','found P','of these in another track region','found P with true region in station rule','gained','lost','found if cuts also use the true region'],rows)
# 6 sanity
rows=[]
NM=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4']
v=collections.defaultdict(list)
for e in evs:
    if e['samp'] not in SIG: continue
    for t in e['trk']:
        if t['tp']<0: continue
        best={}
        for s,my,px,py,ax,ay in t['ms']:
            if s not in best or abs(px)<abs(best[s][1]): best[s]=(my,px,py,ax,ay)
        lab='3-5' if t['pt']<5 else '5-10' if t['pt']<10 else '>10'
        for s,b in best.items(): v[s,lab].append(b)
w=lambda a: (f'{np.median(a):.2f}',f'{(np.percentile(a,84)-np.percentile(a,16))/2:.2f}') if len(a)>19 else ('few','few')
for (s,l),b in sorted(v.items()):
    b=np.array(b,float); yy=b[b[:,0]==1]
    rows.append((NM[s],l,len(b),*w(b[:,1]),*w(b[:,3]),len(yy),*w(yy[:,2]),*w(yy[:,4])))
out('6a_pulls_linked_tracks',['station','track pT','tracks','px med','px width','ax med','ax width','with y','py med','py width','ay med','ay width'],rows)
rows=[]
for s in SIG+['MinBias']:
    for c in range(9):
        x=[t for e in evs if e['samp']==s for t in e['trk'] if pc(t['masks'][region(t['eta'])])==c]
        if x: rows.append((s,c,sum(t['tp']>=0 for t in x),sum(t['tp']<0 for t in x)))
out('6b_stations_matched',['sample','stations matched','L1-linked tracks with trk_tp>=0','L1-linked tracks with trk_tp<0'],rows)
rows=[]
for m in MET:
    for s in SIG:
        n2=sum((dr(e['sel'][m][:,1],e['sel'][m][:,2],g[1],g[2])<0.05).sum()>1 for e in evs if e['samp']==s and e['sel'][m] is not None and len(e['sel'][m]) for g in e['good'])
        rows.append((m,s,n2))
    c=0
    for e in evs:
        x=e['sel'][m]
        if e['samp']=='MinBias' and x is not None:
            for i in range(len(x)): c+=any(dr(x[i,1],x[i,2],x[j,1],x[j,2])<0.05 for j in range(i))
    rows.append((m,'MinBias extra muons within 0.05 of another',c))
out('6c_duplicates',['method','sample','true muons with more than one muon within 0.05'],rows)
# ceiling: what limits P
rows=[]
for s in SIG:
    for p in PAR:
        for n,r in REGS:
            q=0;k=0
            for e in evs:
                if e['samp']==s and e['par']==p:
                    for g in e['good']:
                        if r is None or region(g[1])==r:
                            k+=1; q+=any(dr(t['eta'],t['phi'],g[1],g[2])<0.05 for t in e['trk'])
            rows.append((s,p,n,k,q))
out('6d_L1_linked_track_exists',['sample','half','region','true','with L1-linked track pT>3 within 0.05'],rows)
out('3x_minbias_muon_list',['run','lumi','event','half','method','region','real','pt','eta','phi'],[(*evs[x[0]]['id'],x[1],x[2],RN[x[3]],int(x[4]),*[f'{a:.4f}' for a in x[5:]]) for x in MU])
out('2x_true_muon_list',['sample','run','lumi','event','half','pt','eta','region']+MET,[(t['samp'],*evs[t['ev']]['id'],t['par'],f"{t['pt']:.4f}",f"{t['eta']:.4f}",RN[t['reg']],*['' if t[m] is None else int(t[m]) for m in MET]) for t in TM])
