"""Own summary tables from the per-file tables (15 Dec 2026). Writes out/my_found.csv, out/my_minbias.csv, out/my_paired.csv and the per-muon and per-object tables."""
import glob,os,sys,numpy as np,csv
D='/ceph/users/yagil/muhlt/check-two-paths/perfile-vec/'; O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-two-paths-2026-12-15/out/'
RN=['barrel <0.83','overlap 0.83-1.24','endcap >1.24','all']; PB=[(3,4),(4,5),(5,10),(10,1e9),(3,1e9)]; PN=['3-4','4-5','5-10','>10','all']; MN=['A','B1','B2']
def reg(e): a=np.abs(e); return np.where(a<0.83,0,np.where(a<1.24,1,2))
def wil(k,n):
    if n==0: return 0,0,0
    z=1; p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*np.sqrt(p*(1-p)/n+z*z/4/n/n)/(1+z*z/n); return p,c-h,c+h
S={}
for lab in('BsToMuMu','ZMM','MinBias'):
    fs=sorted(glob.glob(D+lab+'_*.npz')); mu=[];ob=[];nodd=0;nev=0
    for i,f in enumerate(fs):
        z=np.load(f); m=z['mu']; o=z['ob']; mu.append(np.c_[np.full(len(m),i),m]); ob.append(np.c_[np.full(len(o),i),o]); nodd+=int(z['nodd']); nev+=int(z['nev'])
    S[lab]=(np.vstack(mu),np.vstack(ob),nodd,nev,len(fs)); print(lab,'files',len(fs),'events',nev,'odd',nodd,'true muons',len(S[lab][0]))
    np.savetxt(O+f'my_muons_{lab}.csv',S[lab][0],fmt='%d,%d,%.4f,%.4f,%.4f,%d,%d,%d',header='file,evt,pt,eta,phi,foundA,foundB1,foundB2',comments='')
    np.savetxt(O+f'my_objects_{lab}.csv',S[lab][1],fmt='%d,%d,%d,%.4f,%.4f,%.4f,%d',header='file,evt,method(0=A 1=B1 2=B2),pt,eta,phi,real',comments='')
wf=csv.writer(open(O+'my_found.csv','w')); wf.writerow('sample region ptbin n_true A B1 B2 effA effB1 effB2 errA errB1 errB2'.split())
wp=csv.writer(open(O+'my_paired.csv','w')); wp.writerow('sample region ptbin n_true A B2 onlyA onlyB2 A_minus_B2 err A_minus_B1 onlyA_vsB1 onlyB1'.split())
for lab in('BsToMuMu','ZMM'):
    m=S[lab][0]; pt,eta=m[:,2],m[:,3]; r=reg(eta); f=m[:,5:8].astype(int)
    for ir in range(4):
        for ip in range(5):
            k=((r==ir)|(ir==3))&(pt>=PB[ip][0])&(pt<PB[ip][1]); n=k.sum(); c=f[k].sum(0); e=[wil(x,n) for x in c]
            wf.writerow([lab,RN[ir],PN[ip],n]+list(c)+['%.4f'%x[0] for x in e]+['%.4f'%((x[2]-x[1])/2) for x in e])
            a,b2,b1=f[k,0],f[k,2],f[k,1]; oa=int((a&~b2&1).sum()); ob_=int((b2&~a&1).sum()); d=oa-ob_; err=np.sqrt(max(oa+ob_-d*d/max(n,1),0))
            wp.writerow([lab,RN[ir],PN[ip],n,c[0],c[2],oa,ob_,d,'%.1f'%err,int(c[0]-c[1]),int((a&~b1&1).sum()),int((b1&~a&1).sum())])
m,o,nodd,nev,nf=S['MinBias']
wm=csv.writer(open(O+'my_minbias.csv','w')); wm.writerow('etacut method region n_events fakes fakes_per_event err real real_per_event err events_with_fake'.split())
key=(o[:,0]*10**7+o[:,1]).astype(np.int64)
for ec,en in((99,'none'),(2.4,'|eta|<2.4')):
    for im in range(3):
        for ir in range(4):
            k=(o[:,2]==im)&((reg(o[:,4])==ir)|(ir==3))&(np.abs(o[:,4])<ec); row=[en,MN[im],RN[ir],nodd]
            for real in(0,1):
                kk=k&(o[:,6]==real); u,c=np.unique(key[kk],return_counts=True); row+=[int(kk.sum()),'%.5f'%(kk.sum()/nodd),'%.5f'%(np.sqrt((c.astype(float)**2).sum())/nodd)]
                if real==0: nfe=len(u)
            wm.writerow(row+[nfe])
# also real objects and fakes in the signal samples, same definitions, for information
for lab in('BsToMuMu','ZMM'):
    o=S[lab][1]; print(lab,'objects: fakes / real per method',[(int(((o[:,2]==i)&(o[:,6]==0)).sum()),int(((o[:,2]==i)&(o[:,6]==1)).sum())) for i in range(3)],'odd events',S[lab][2])
