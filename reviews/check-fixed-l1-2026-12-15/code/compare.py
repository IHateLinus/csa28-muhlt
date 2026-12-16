"""Part 2: my per-file tables against studies/io-match/2026-12-15-final-table/out/*.csv, every cell."""
import glob, csv, numpy as np
P='/ceph/users/yagil/muhlt/check-fixed-l1/perfile/'; T='/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-final-table/out/'
O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-fixed-l1-2026-12-15/out/'
NM={'R':0,'R fix':1,'N all':2,'N trigger':3,'N trigger fix':4}; RG=['barrel','overlap','endcap']; PN=['3-4','4-5','5-10','>10']; DS={'BsToMuMu':'RelValBsToMuMu_14TeV','ZMM':'RelValZMM_14','MinBias':'RelValMinBias_14TeV'}
def reg(eta): a=np.abs(eta); return np.where(a<0.83,0,np.where(a<1.24,1,2))
def load(ds):
    mu=[];ob=[];nev=0
    for f in sorted(glob.glob(P+ds+'__*.npz')):
        z=np.load(f); m=z['mu'].copy(); o=z['ob'].copy(); m[:,0]+=nev; o[:,0]+=nev; nev+=int(z['nodd']); mu.append(m); ob.append(o)
    return np.vstack(mu),np.vstack(ob),nev
D={k:load(v) for k,v in DS.items()}; nd=0; nc=0; rows=[]
def cmp(what,mine,theirs):
    global nd,nc; nc+=1; ok=(mine==theirs) if isinstance(mine,int) else abs(mine-theirs)<=5.1e-5
    rows.append([what,mine,theirs,'same' if ok else 'DIFFERENT'])
    if not ok: nd+=1; print('DIFFERENT',what,mine,theirs)
for r in csv.DictReader(open(T+'found.csv')):
    mu=D[r['sample']][0]; k=np.ones(len(mu),bool)
    if r['region']!='all': k&=reg(mu[:,2])==RG.index(r['region'])
    if r['pt']!='all': k&=np.digitize(mu[:,1],[4,5,10])==PN.index(r['pt'])
    cmp(f"found {r['path']} {r['sample']} {r['region']} {r['pt']}",int(mu[k,4+NM[r['path']]].sum()),int(r['found'])); cmp(f"muons {r['path']} {r['sample']} {r['region']} {r['pt']}",int(k.sum()),int(r['muons']))
ob=D['MinBias'][1]; nev=D['MinBias'][2]; seen=set()
for r in csv.DictReader(open(T+'minbias_cells.csv')):
    k=(ob[:,1]==NM[r['path']])&(ob[:,5]==(r['kind']=='real'))&(reg(ob[:,3])==RG.index(r['region']))&(np.digitize(ob[:,2],[4,5,10])==PN.index(r['pt']))
    seen.add((r['path'],r['kind'],r['region'],r['pt'])); cmp(f"minbias cell {r['path']} {r['kind']} {r['region']} {r['pt']}",int(k.sum()),int(r['objects']))
for nm,s in NM.items():      # cells absent from their file must be zero in mine
    for kind in('real','fake'):
        for g in RG:
            for b in PN:
                if (nm,kind,g,b) not in seen:
                    k=(ob[:,1]==s)&(ob[:,5]==(kind=='real'))&(reg(ob[:,3])==RG.index(g))&(np.digitize(ob[:,2],[4,5,10])==PN.index(b)); cmp(f"minbias cell absent in theirs {nm} {kind} {g} {b}",int(k.sum()),0)
per={}
for nm,s in NM.items():
    per[nm]=[np.bincount(ob[(ob[:,1]==s)&(ob[:,5]==v),0].astype(int),minlength=nev) for v in(1,0)]
for r in csv.DictReader(open(T+'minbias.csv')):
    c=per[r['path']][0 if r['quantity'].startswith('real') else 1]
    cmp(f"minbias events {r['path']}",nev,int(r['events'])); cmp(f"minbias {r['path']} {r['quantity']} count",int(c.sum()),int(r['count']))
    cmp(f"minbias {r['path']} {r['quantity']} per event",float(c.mean()),float(r['per_event'])); cmp(f"minbias {r['path']} {r['quantity']} error (theirs ddof 0, mine ddof 1)",float(c.std(ddof=1)/nev**.5),float(r['error']))
for r in csv.DictReader(open(T+'paired.csv')):
    mu=D[r['sample']][0]; k=reg(mu[:,2])==RG.index(r['region']); a=mu[k,4+NM[r['first']]]; b=mu[k,4+NM[r['second']]]
    for nm,(x,y) in(('only_first',(1,0)),('only_second',(0,1)),('both',(1,1)),('none',(0,0))): cmp(f"paired {r['first']}|{r['second']} {r['sample']} {r['region']} {nm}",int(((a==x)&(b==y)).sum()),int(r[nm]))
for other,val,err in(('N trigger fix',0.0473,0.0061),('N all',-0.0549,0.0085)):
    d=per['R fix'][1]-per[other][1]; cmp(f"paired fakes per event R fix - {other}",float(d.mean()),val); cmp(f"paired fakes error R fix - {other}",float(d.std(ddof=1)/nev**.5),err)
csv.writer(open(O+'compare_cells.csv','w')).writerows([['cell','mine','theirs','verdict']]+rows)
print('cells compared',nc,'different',nd)
