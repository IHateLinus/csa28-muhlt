"""run.py <sample> <ntuple> <out.npz> [compare]  : candidates and event content of one file"""
import sys, numpy as np, uproot, time, csv
import fast as F
from fast import *
samp,fn,out=sys.argv[1:4]; compare=len(sys.argv)>4 and 'compare' in sys.argv[4:]
for o in ('deta_hz','rank_u','phicorr','notime'):
    if o in sys.argv[4:]: setattr(Opt,o,True)
t0=time.time()
t=uproot.open(fn)['probe/t']
MS=['id','hasphi','haszed','x','y','xerr','yerr','dxdz','dydz','dxdzerr','dydzerr','time']
OTH={'tp':['pt','eta','phi','q','vx','vy'],'l1sa':['pt','eta','phi','q'],'l1tkfix':['pt','eta','phi'],'l3':['pt','eta','phi'],'trk':['pt','eta','phi','q','dz']}
if samp=='MinBias': OTH['pumu']=['pt','eta','phi','bx']
br=['lumi','evt']+['ms_'+k for k in MS]+[o+'_'+k for o in OTH for k in OTH[o]]
X=t.arrays(br,library='np'); nev=len(X['evt'])
ms={k:np.concatenate(X['ms_'+k]).astype(int if k=='id' else float) for k in MS}
off=np.concatenate([[0],np.cumsum([len(x) for x in X['ms_x']])])
S=segments(ms)
save=dict(lumi=X['lumi'].astype(int),evt=X['evt'].astype(int))
for o in OTH:
    L=[len(x) for x in X[o+'_pt']]; cols=[np.repeat(np.arange(nev),L)]+[np.concatenate(X[o+'_'+k]).astype(float) for k in OTH[o]]
    T=np.stack(cols,1)
    if o=='trk': T=T[T[:,1]>3]
    if o=='pumu': T=T[(T[:,1]>2)&(T[:,4]==0)]
    save[o]=T
chicut=np.minimum(CHI2,30) if samp=='MinBias' else CHI2
def evlist(mask): return [off[i]+np.nonzero(mask[off[i]:off[i+1]])[0] for i in range(nev)]
def table(c1,c2):
    rows=[]
    for c in c1+c2:
        rows.append([c['ev'],c['pas'],c.get('k1',np.nan),c.get('k2',np.nan),c.get('k3',np.nan),c['eta'],c['phi'],c.get('d2',np.nan),c.get('d3',np.nan),c.get('sk2',np.nan),c.get('chi22',np.nan),c.get('chi23',np.nan),len(c['segs']),c['nconf'],c.get('n3',0)])
    return np.array(rows,float).reshape(-1,15)
r=reco(S,evlist(S['usable']),chicut); save['cand']=table(*r)
if samp=='MinBias':
    Z=np.load(IN+'tables.npz'); sc=float(Z['scale'])
    Cs=np.full((5,3,8),np.inf);Ct=Cs.copy()
    for q in csv.DictReader(open(IN+'position_cuts.csv')):
        i=['3-4','4-5','5-10','10-200','>200'].index(q['ptbin']); j=['barrel','overlap','endcap'].index(q['region']); s=(int(q['det'])-1)*4+int(q['st'])-1
        Cs[i,j,s]=float(q['Cs'] or 'inf'); Ct[i,j,s]=float(q['Ct'] or 'inf')
    tr=save['trk']; tq=save['l1tkfix']; tq=tq[tq[:,1]>2]
    claimed=np.zeros(len(ms['x']),bool); good=np.zeros(len(tr),bool); gU=good.copy(); gV=good.copy(); nst=np.zeros(len(tr),int); hl1=good.copy()
    segok=S['hasphi']&S['intime']; c=S['ch']; s8=((c[:,0]-1)*4+c[:,1]-1).astype(int); tb=np.where((c[:,0]==2)&(c[:,1]==1)&((c[:,2]==1)|(c[:,2]==4)),8,s8)
    ym=(c[:,0]==2)|(ms['haszed']==1)
    dot=lambda v,i: v[0]*c[g,i]+v[1]*c[g,i+1]+v[2]*c[g,i+2]
    for ev in range(nev):
        ti=np.nonzero(tr[:,0]==ev)[0]; g=off[ev]+np.nonzero(segok[off[ev]:off[ev+1]])[0]; lt=tq[tq[:,0]==ev]
        pas={}
        for i in ti:
            _,pt,eta,phi,qq,dz=tr[i]; b=min(int(abs(eta)/0.05),51); u=1/pt; ipt=0 if pt<4 else 1 if pt<5 else 2 if pt<10 else 3 if pt<=200 else 4; rg=int(region(eta))
            T=tb[g]; 
            def dirv(a,bt):
                a=Z[a][T,b] if False else TA[a][T,b]; bt=TA[bt][T,b]
                ph=phi+qq*(a[:,0]*u+a[:,1]*u**2+a[:,2]*u**3); return np.cos(ph),np.sin(ph),np.sinh(eta)*(1+bt[:,0]*u**2+bt[:,1]*u**3+bt[:,2]*u**4)
            if 'TA' not in globals(): TA={k:Z[k] for k in Z.files}
            v=dirv('A','Bt'); w=dirv('Ad','Bd')
            with np.errstate(all='ignore'):
                O=(-c[g,3],-c[g,4],dz-c[g,5]); lam=-dot(O,12)/dot(v,12); Pnt=[O[j]+lam*v[j] for j in range(3)]
                xt,yt=dot(Pnt,6),dot(Pnt,9); hb,ht,hl=c[g,15],c[g,16],c[g,17]
                hw=hb+(ht-hb)*np.clip((yt+hl)/(2*hl),0,1)
                SS=TA['S'][T,b]; SD=TA['Sd'][T,b]
                dx=np.abs(ms['x'][g]-xt); px=dx/np.sqrt(SS[:,0]+SS[:,1]*u*u+ms['xerr'][g]**2); py=np.where(ym[g],np.abs(ms['y'][g]-yt)/np.sqrt(SS[:,2]+SS[:,3]*u*u+ms['yerr'][g]**2),0)
                wz=dot(w,12); lx,ly=dot(w,6)/wz,dot(w,9)/wz
                ax=np.abs(ms['dxdz'][g]-lx)/np.sqrt(SD[:,0]+SD[:,1]*u*u+ms['dxdzerr'][g]**2); ay=np.where(ym[g],np.abs(ms['dydz'][g]-ly)/np.sqrt(SD[:,2]+SD[:,3]*u*u+ms['dydzerr'][g]**2),0)
            s=s8[g]; DD=TA['D'][ipt,rg][s]
            m=TA['ok'][T,b]&(lam>0)&(np.abs(yt)<hl+5)&(np.abs(xt)<hw+5)&(dx<50)&(px<sc*Cs[ipt,rg,s])&(py<sc*Ct[ipt,rg,s])&(ax<DD[:,0])&(ay<DD[:,1])
            n=len(np.unique(s[m])); nst[i]=n
            hl1[i]=(np.hypot(lt[:,2]-eta,wrap(lt[:,3]-phi))<0.025).any()
            gU[i]=n>=(2 if rg==2 else 1) and hl1[i]; gV[i]=n>=2; good[i]=gU[i] or gV[i]
            if good[i]: claimed[g[m]]=True
    r=reco(S,evlist(S['usable']&~claimed),chicut); save['cand_unclaimed']=table(*r)
    save['trkinfo']=np.stack([nst,hl1,gU,gV,good],1); save['nclaimed']=np.array([claimed.sum(),segok.sum(),S['usable'].sum(),(claimed&S['usable']).sum()])
np.savez(out,**save); print(fn,nev,'time',round(time.time()-t0,1),flush=True)
if compare:
    import slow
    tot={1:0,2:0}; mm={'k1':0,'k2':0,'k3':0,'eta':0,'phi':0,'d2':0}; bad=0; res=[]
    D=save['cand']; big={k:0 for k in mm}; nm=0
    for ev in range(nev):
        h=[{k:(int(ms[k][i]) if k=='id' else float(ms[k][i])) for k in MS} for i in range(off[ev],off[ev+1])]
        o=slow.event(h,chicut.tolist()); d=D[D[:,0]==ev]
        if len(o)!=len(d): bad+=1
        dd=d.tolist()
        for c in o:
            tot[c['pas']]+=1
            q=[x for x in dd if x[1]==c['pas'] and x[12]==len(c['segs']) and abs(x[5]-c['eta'])<1e-6 and abs(wrap(x[6]-c['phi']))<1e-5]
            if not q: nm+=1; continue
            x=q[0]; dd.remove(x)
            for k,j in (('k1',2),('k2',3),('k3',4),('eta',5),('phi',6),('d2',7)):
                v=c.get(k,np.nan)
                if np.isnan(v)!=np.isnan(x[j]): bad+=1
                elif not np.isnan(v):
                    df=abs(wrap(v-x[j])) if k=='phi' else abs(v-x[j]); mm[k]=max(mm[k],df); big[k]+=df>1e-6
    print('COMPARE',samp,'slow cands',tot,'fast',len(D),'unmatched',nm,'bad',bad,'max diff',{k:float(f'{v:.3g}') for k,v in mm.items()},'n>1e-6',big,'time',round(time.time()-t0),flush=True)
