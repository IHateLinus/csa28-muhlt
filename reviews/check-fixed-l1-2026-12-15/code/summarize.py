"""Blind check 15 Dec 2026 (fixed L1): tables from the per-file npz. Writes out/*.csv and prints them."""
import glob, numpy as np, csv, os
P='/ceph/users/yagil/muhlt/check-fixed-l1/perfile/'; O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-fixed-l1-2026-12-15/out/'
SETS=['A1','A2','B0','B1','B2']; REG=['all','barrel','overlap','endcap']; PTB=['3-4','4-5','5-10','>10']
def reg(eta): a=np.abs(eta); return np.where(a<0.83,1,np.where(a<1.24,2,3))
def ptb(pt): return np.digitize(pt,[4,5,10])
def load(ds):
    mu=[];ob=[];nev=0;chk=[]
    for k,f in enumerate(sorted(glob.glob(P+ds+'__*.npz'))):
        z=np.load(f); m=z['mu']; o=z['ob']
        m=np.column_stack([m,np.full(len(m),k)]); o=np.column_stack([o,np.full(len(o),k)])
        m[:,0]+=nev; o[:,0]+=nev; nev+=int(z['nodd']); mu.append(m); ob.append(o)
        chk.append([os.path.basename(f)]+[z[x].item() for x in('nev','nodd','nzev','same_order','same_set','ndup','nfixobj','nfixnpz','nfixbad','nfixev_bad','fixmaxd','l3idx_ok')])
    return np.vstack(mu),np.vstack(ob),nev,chk,k+1
def w(name,head,rows):
    with open(O+name,'w',newline='') as f: c=csv.writer(f); c.writerow(head); c.writerows(rows)
    print('\n== '+name); print(','.join(head)); [print(','.join(str(x) for x in r)) for r in rows]
def fmt(x,n=5): return f'{x:.{n}f}'
eff_r=[];eff_p=[];pair=[];fk=[];pfk=[];chkrows=[];ev=[]
for ds in ['RelValBsToMuMu_14TeV','RelValZMM_14','RelValMinBias_14TeV']:
    mu,ob,nev,chk,nf=load(ds); chkrows+=[[ds]+c for c in chk]
    ev.append([ds,nf,nev,len(mu)]+[int((ob[:,1]==s).sum()) for s in range(5)])
    r=reg(mu[:,2]); p=ptb(mu[:,1])
    if ds!='RelValMinBias_14TeV':
        for ir,rn in enumerate(REG):
            k=(r==ir) if ir else np.ones(len(mu),bool); n=int(k.sum())
            for s,sn in enumerate(SETS):
                f=int(mu[k,4+s].sum()); e=f/n; eff_r.append([ds,rn,sn,n,f,fmt(e),fmt(np.sqrt(e*(1-e)/n))])
            for b,bn in ((2,'B0'),(4,'B2'),(3,'B1'),(0,'A1')):
                a2=mu[k,5]; x=mu[k,4+b]; n10=int(((a2==1)&(x==0)).sum()); n01=int(((a2==0)&(x==1)).sum()); d=(n01-n10)/n
                # clustered by event: sum of per-event differences
                evd=np.bincount(mu[k,0].astype(int),weights=(x-a2),minlength=nev); ne=nev
                err_ev=np.sqrt((evd**2).sum()-evd.sum()**2/ne)/n
                pair.append([ds,rn,bn+' minus A2',n,int(((a2==1)&(x==1)).sum()),n10,n01,fmt(d),fmt(np.sqrt(n10+n01-(n01-n10)**2/n)/n),fmt(err_ev)])
        for ib,bn_ in enumerate(PTB):
            k=p==ib; n=int(k.sum())
            for s,sn in enumerate(SETS):
                f=int(mu[k,4+s].sum()); e=f/n; eff_p.append([ds,bn_,sn,n,f,fmt(e),fmt(np.sqrt(e*(1-e)/n))])
            for b,bn in ((2,'B0'),(4,'B2')):
                a2=mu[k,5]; x=mu[k,4+b]; n10=int(((a2==1)&(x==0)).sum()); n01=int(((a2==0)&(x==1)).sum())
                pair.append([ds,'pt '+bn_,bn+' minus A2',n,int(((a2==1)&(x==1)).sum()),n10,n01,fmt((n01-n10)/n),fmt(np.sqrt(n10+n01-(n01-n10)**2/n)/n),''])
    else:
        ro=reg(ob[:,3]); cnt={}
        for ir,rn in enumerate(REG):
            for s,sn in enumerate(SETS):
                k=(ob[:,1]==s)&((ro==ir) if ir else True)
                cf=np.bincount(ob[k&(ob[:,5]==0),0].astype(int),minlength=nev); cr=np.bincount(ob[k&(ob[:,5]==1),0].astype(int),minlength=nev); cnt[rn,sn]=cf
                fk.append([ds,rn,sn,nev,int(cf.sum()),int(cr.sum()),fmt(cf.mean()),fmt(cf.std(ddof=1)/np.sqrt(nev)),fmt(cr.mean()),fmt(cr.std(ddof=1)/np.sqrt(nev)),int((cf>0).sum())])
            for bn in ('B0','B2','B1','A1'):
                d=cnt[rn,bn]-cnt[rn,'A2']; pfk.append([ds,rn,bn+' minus A2',nev,int(cnt[rn,'A2'].sum()),int(cnt[rn,bn].sum()),int(d.sum()),fmt(d.mean()),fmt(d.std(ddof=1)/np.sqrt(nev))])
w('events.csv',['dataset','files','odd_events','true_muons','A1_obj','A2_obj','B0_obj','B1_obj','B2_obj'],ev)
w('eff_by_region.csv',['dataset','region','set','true_muons','found','eff','binom_err'],eff_r)
w('eff_by_ptbin.csv',['dataset','ptbin','set','true_muons','found','eff','binom_err'],eff_p)
w('eff_paired.csv',['dataset','region','difference','true_muons','both','only_A2','only_other','diff','paired_err','paired_err_by_event'],pair)
w('fakes_minbias.csv',['dataset','region','set','odd_events','fakes','real','fakes_per_event','err','real_per_event','err_real','events_with_fake'],fk)
w('fakes_paired.csv',['dataset','region','difference','odd_events','fakes_A2','fakes_other','diff_count','diff_per_event','paired_err'],pfk)
with open(O+'jobcheck_perfile.csv','w',newline='') as f:
    c=csv.writer(f); c.writerow(['dataset','file','nev','nodd','nzev','same_order','same_set','ndup','nfixobj_ntuple','nfixobj_npz','nfix_bad','nfix_ev_bad','fix_maxabsdiff','l3idx_ok']); c.writerows(chkrows)
a=np.array([r[2:] for r in chkrows],float)
print('\njob check over',len(chkrows),'files: events',int(a[:,0].sum()),'odd',int(a[:,1].sum()),'npz events',int(a[:,2].sum()),'files same order',int(a[:,3].sum()),'same set',int(a[:,4].sum()),
      'dup',int(a[:,5].sum()),'l1tkfix objects ntuple',int(a[:,6].sum()),'npz fix rows',int(a[:,7].sum()),'bad',int(a[:,8].sum()),'events bad',int(a[:,9].sum()),'max abs diff',a[:,10].max(),'l3 index ok',int(a[:,11].sum()))
