from lib2 import *
import collections
for s in SAMP:
    ev,A=load(s); keys=[e['key'] for e in ev]; odd=[e for e in ev if e['odd']]
    print('==',s,'events',len(ev),'unique',len(set(keys)),'odd',len(odd),'A events',len(A),'A events not in ntuples',len(set(A)-set(keys)),'A evts even',sum(k[2]%2==0 for k in A),'A rows',sum(map(len,A.values())),'with pt>3',sum((np.array(v)[:,0]>3).sum() for v in A.values()))
    a=np.concatenate([e['A'] for e in odd]); print(' A |eta|max',abs(a[:,1]).max(),'pt min',a[:,0].min(),'trk etamax',max(abs(e['trk'][:,1]).max() for e in ev if len(e['trk'])))
    # coverage per file
    f=collections.defaultdict(lambda:[0,0,0,0])
    for e in odd:
        x=f[e['file']]; x[0]+=1; x[1]+=e['nA']>0; x[2]+=len(e['A']); x[3]+=len(e['M1'])
    z=np.array(list(f.values())); print(' files',len(z),'files without A muon',(z[:,1]==0).sum(),'\n  odd events per file',z[:,0].tolist(),'\n  A muons per file',z[:,2].tolist(),'\n  M1 per file',z[:,3].tolist())
    # nearest track of A muon
    dd=[];dp=[];dr=[];dup=0
    for e in odd:
        if len(e['A']) and len(e['trk']):
            r=dR(e['A'][:,1],e['A'][:,2],e['trk'][:,1],e['trk'][:,2]); j=r.argmin(1); dr+=r.min(1).tolist()
            for i,k in enumerate(j):
                if r[i,k]<0.01: dd.append(e['A'][i,4]-e['trk'][k,4]); dp.append(e['A'][i,0]/e['trk'][k,0])
    print(' A to nearest track dR>0.01 :',(np.array(dr)>0.01).mean(),' dz A-trk pct',np.percentile(dd,[0,1,16,50,84,99,100]).round(4),'ptratio',np.percentile(dp,[1,16,50,84,99]).round(3))
    for k in ['A','M1','M2','M3','M4','M1W','M3W']:
        n=0
        for e in odd:
            m=e[k]; 
            if len(m)>1: r=dR(m[:,1],m[:,2],m[:,1],m[:,2]); n+=(r[np.triu_indices(len(m),1)]<0.02).sum()
        print('  close pairs dR<0.02',k,n,'of muons',sum(len(e[k]) for e in odd))
    print(' n true per event',collections.Counter(len(truemu(e)) for e in ev),'tp per event all',np.mean([len(e['tp']) for e in ev]),'pumu',np.mean([len(e['pu']) for e in ev]), 'pu bx',collections.Counter(np.concatenate([e['pu'][:,3] for e in ev]).astype(int).tolist()).most_common(20))
    print(' pu r pct',np.percentile(np.concatenate([e['pu'][:,4] for e in ev]),[5,50,95]), 'pu ptmin',np.concatenate([e['pu'][:,0] for e in ev]).min(),'tp ptmin',min(e['tp'][:,0].min() for e in ev if len(e['tp'])))
