"""Blind check of the time cut, 15 Dec 2026. All new code. Reads the per-file tables of perfile.py, writes the tables in out/ and prints them."""
import glob, numpy as np, csv
D='/ceph/users/yagil/muhlt/check-time-cut/perfile/'; O='/home/users/yagil/csa28/exchange/muhlt/reviews/check-time-cut-2026-12-15/out/'
RN=['barrel','overlap','endcap','total']
def reg(e): a=np.abs(e); return np.where(a<0.83,0,np.where(a<1.24,1,2))
def wrap(x): return (x+np.pi)%(2*np.pi)-np.pi
def near(ev1,e1,p1,ev2,e2,p2,cone):
    """for each row of set 1: is a row of set 2 of the same event within the cone. plain loop"""
    res=np.zeros(len(ev1),bool); o=np.argsort(ev2,kind='stable'); s=ev2[o]
    lo=np.searchsorted(s,ev1,'left'); hi=np.searchsorted(s,ev1,'right')
    for n in range(len(ev1)):
        if hi[n]>lo[n]:
            r=o[lo[n]:hi[n]]; res[n]=(np.hypot(e2[r]-e1[n],wrap(p2[r]-p1[n]))<cone).any()
    return res
X={}
for lab in('BsToMuMu','ZMM','MinBias'):
    fs=sorted(glob.glob(D+lab+'_*.npz')); c=[];sg=[];tr=[];tm=[];par=[];nc=0;ne=0
    for f in fs:
        z=np.load(f); n=len(z['evt']); a=z['cand'].copy(); a[:,0]+=ne; c.append(a); s=z['segs'].copy(); s[:,0]+=nc; sg.append(s)
        t=z['tru'].copy(); t[:,0]+=ne; tr.append(t); m=z['tmu'].copy(); m[:,0]+=ne; tm.append(m); par.append(z['evt']%2); nc+=len(a); ne+=n
    X[lab]=dict(c=np.vstack(c),s=np.vstack(sg),t=np.vstack(tr),m=np.vstack(tm),par=np.concatenate(par),nf=len(fs))
    print(lab,'files',len(fs),'events',ne,'even',int((X[lab]['par']==0).sum()),'odd',int((X[lab]['par']==1).sum()),'candidates',nc,'track muons',len(X[lab]['m']))
# candidate columns: ev, evt, form(0 all segments, 1 unclaimed), k, eta, phi0, nseg. segment columns: cand, station(0-3 DT, 4-8 CSC), time, timez, nhitphi, nhit, claimed, haszed
def prep(x):
    c,s,t=x['c'],x['s'],x['t']; x['ev']=c[:,0].astype(int); x['pt']=1/np.maximum(np.abs(c[:,3]),1e-9); x['odd']=x['par'][x['ev']]==1
    dt=s[:,1]<4; x['use']=~dt|((s[:,2]!=-999)&(s[:,2]!=0)); x['dt']=dt
    t2=t[t[:,2]>2]; te=t2[:,0].astype(int); b0=t2[:,6]==0
    x['in']=near(x['ev'],c[:,4],c[:,5],te[b0],t2[b0,3],t2[b0,4],0.2); x['out']=near(x['ev'],c[:,4],c[:,5],te[~b0],t2[~b0,3],t2[~b0,4],0.2)
for x in X.values(): prep(x)
# ---- offsets and window from even events, three samples together
cal=lambda x,p: (x['c'][:,2]==0)&(x['pt']>5)&x['in']&~x['out']&(x['odd']==p)
tdt=[];tcsc=[]
for x in X.values():
    k=cal(x,0)[x['s'][:,0].astype(int)]&x['use']; tdt.append(x['s'][k&x['dt'],2]); tcsc.append(x['s'][k&~x['dt'],2])
tdt=np.concatenate(tdt); tcsc=np.concatenate(tcsc); ODT=float(np.median(tdt)); OCSC=float(np.median(tcsc))
def candtime(x):
    s=x['s']; tt=np.full(len(x['c']),np.nan); nu=np.zeros(len(x['c']),int); v=s[:,2]-np.where(x['dt'],ODT,OCSC); ci=s[:,0].astype(int); o=np.argsort(ci,kind='stable')
    lo=np.searchsorted(ci[o],np.arange(len(x['c'])),'left'); hi=np.searchsorted(ci[o],np.arange(len(x['c'])),'right')
    for n in range(len(x['c'])):
        r=o[lo[n]:hi[n]]; r=r[x['use'][r]]; nu[n]=len(r)
        if len(r): tt[n]=np.median(v[r])
    x['time']=tt; x['nuse']=nu
for x in X.values(): candtime(x)
ct=np.concatenate([x['time'][cal(x,0)] for x in X.values()]); has=np.isfinite(ct); LO,HI=np.percentile(ct[has],[0.5,99.5])
WIN={'no cut':(-1e9,1e9),'derived':(LO,HI),'fixed':(-12.5,12.5)}
def keep(x,w): t=x['time']; return ~np.isfinite(t)|((t>=WIN[w][0])&(t<=WIN[w][1]))
L=open(O+'window.txt','w')
def P(*a):
    s=' '.join(str(v) for v in a); print(s); L.write(s+'\n')
P('usable segments behind the offsets (even): DT %d, CSC %d'%(len(tdt),len(tcsc)))
P('offset DT %.3f ns, offset CSC %.3f ns'%(ODT,OCSC))
P('even-event candidates: %d, with a time %d, without %d'%(len(ct),has.sum(),(~has).sum()))
P('derived window: %.3f to %.3f ns. rms of the candidate time %.2f, 16-84%% half width %.2f'%(LO,HI,ct[has].std(),np.diff(np.percentile(ct[has],[16,84]))[0]/2))
for lab,x in X.items(): P('  even candidates from',lab,int(cal(x,0).sum()))
for p,pn in((0,'even'),(1,'odd')):
    n=sum(int(cal(x,p).sum()) for x in X.values()); nt=sum(int((cal(x,p)&np.isfinite(x['time'])).sum()) for x in X.values())
    for w in('derived','fixed'):
        k=sum(int((cal(x,p)&keep(x,w)).sum()) for x in X.values()); P('%s candidates of this kind: %d (with time %d). %s window keeps %d = %.2f%% , cuts %d'%(pn,n,nt,w,k,100*k/n,n-k))
    for lab,x in X.items(): P('   %s %s: %d, derived keeps %d, fixed keeps %d'%(pn,lab,cal(x,p).sum(),(cal(x,p)&keep(x,'derived')).sum(),(cal(x,p)&keep(x,'fixed')).sum()))
L.close()
# ---- efficiency, odd events
W=csv.writer(open(O+'eff.csv','w')); W.writerow('sample window region true_muons found_track added_standalone track_or_standalone found_standalone_any'.split())
for lab in('BsToMuMu','ZMM'):
    x=X[lab]; t=x['t']; te=t[:,0].astype(int); d=(t[:,1]==1)&(t[:,2]>3)&(np.abs(t[:,3])<2.4)&(t[:,5]<1)&(x['par'][te]==1); t=t[d]; te=te[d]
    m=x['m']; ftrk=near(te,t[:,3],t[:,4],m[:,0].astype(int),m[:,2],m[:,3],0.05); r=reg(t[:,3]); rows=[t[:,0],t[:,2],t[:,3],t[:,4],ftrk]
    for w in WIN:
        s=(x['c'][:,2]==1)&(x['pt']>5)&keep(x,w); fsa=near(te,t[:,3],t[:,4],x['ev'][s],x['c'][s,4],x['c'][s,5],0.2); rows.append(fsa)
        for ir in range(4):
            h=(r==ir)|(ir==3); W.writerow([lab,w,RN[ir],int(h.sum()),int(ftrk[h].sum()),int((fsa&~ftrk)[h].sum()),int((fsa|ftrk)[h].sum()),int(fsa[h].sum())])
    np.savetxt(O+'muons_%s.csv'%lab,np.c_[tuple(rows)],fmt='%d,%.4f,%.4f,%.4f,%d,%d,%d,%d',header='event,pt,eta,phi,found_track,sa_nocut,sa_derived,sa_fixed',comments='')
    # anchor to the earlier blind checks (allowed): all-segment candidates pT>3 within 0.2
    s=(x['c'][:,2]==0)&(x['pt']>3); f0=near(te,t[:,3],t[:,4],x['ev'][s],x['c'][s,4],x['c'][s,5],0.2)
    print('anchor',lab,'true',len(t),'track found by region',[int(ftrk[r==i].sum()) for i in range(3)],int(ftrk.sum()),'| all-segment cand pT>3 found',[int(f0[r==i].sum()) for i in range(3)],int(f0.sum()))
# ---- MinBias, odd events
x=X['MinBias']; nev=int((x['par']==1).sum()); t=x['t']; t2=t[(t[:,2]>2)&(t[:,6]==0)]; m=x['m']; me=m[:,0].astype(int); mo=x['par'][me]==1
treal=near(me,m[:,2],m[:,3],t2[:,0].astype(int),t2[:,3],t2[:,4],0.05); regm=reg(m[:,2])
W=csv.writer(open(O+'minbias.csv','w')); W.writerow('window region odd_events track_fakes track_real sa_real sa_other sa_none sa_fakes fakes_track_plus_sa sa_without_time'.split())
c=x['c']; rc=reg(c[:,4]); base=(c[:,2]==1)&(x['pt']>5)&x['odd']
s0=(c[:,2]==0)&(x['pt']>3)&x['odd']; print('anchor MinBias odd events',nev,'all-segment cand pT>3:',int(s0.sum()),'real',int((s0&x['in']).sum()),'| pT>5:',int((s0&(x['pt']>5)).sum()),'real',int((s0&(x['pt']>5)&x['in']).sum()),'| track fakes',int((mo&~treal).sum()),'track real',int((mo&treal).sum()))
for w in WIN:
    s=base&keep(x,w)
    for ir in range(4):
        h=(rc==ir)|(ir==3); hm=mo&((regm==ir)|(ir==3)); tf=int((hm&~treal).sum()); a=int((s&h&x['in']).sum()); b=int((s&h&~x['in']&x['out']).sum()); n=int((s&h&~x['in']&~x['out']).sum())
        W.writerow([w,RN[ir],nev,tf,int((hm&treal).sum()),a,b,n,b+n,tf+b+n,int((s&h&~np.isfinite(x['time'])).sum())])
cls=np.where(x['in'],0,np.where(x['out'],1,2))
np.savetxt(O+'minbias_candidates.csv',np.c_[c[base,0],c[base,1],x['pt'][base],c[base,4],c[base,5],c[base,6],x['nuse'][base],x['time'][base],cls[base]],fmt='%d,%d,%.3f,%.4f,%.4f,%d,%d,%.3f,%d',header='event,evt,pt,eta,phi0,nseg,nseg_with_time,time_ns,class(0 real 1 other 2 none)',comments='')
L=open(O+'minbias_time.txt','w')
def P(*a):
    s=' '.join(str(v) for v in a); print(s); L.write(s+'\n')
for k,nm in enumerate(('real','other','none')):
    tt=x['time'][base&(cls==k)]; f=np.isfinite(tt); q=np.percentile(tt[f],[5,25,50,75,95]) if f.sum()>4 else [np.nan]*5
    P('%s: %d candidates, %d without time. time 5,25,50,75,95%%: %.1f %.1f %.1f %.1f %.1f. counts in -100,-37.5,-12.5,12.5,37.5,62.5,100: %s under %d over %d'%(nm,len(tt),(~f).sum(),*q,np.histogram(tt[f],[-100,-37.5,-12.5,12.5,37.5,62.5,100])[0].tolist(),(tt[f]<-100).sum(),(tt[f]>=100).sum()))
# ---- real MinBias candidates cut by the derived window
cut=np.where(base&x['in']&~keep(x,'derived'))[0]; ci=x['s'][:,0].astype(int); ta=x['t']
for n in cut:
    r=np.where(ci==n)[0]; tr=ta[(ta[:,0]==c[n,0])&(ta[:,2]>1)]; d=np.hypot(tr[:,3]-c[n,4],wrap(tr[:,4]-c[n,5])); tr=tr[d<0.4]; d=d[d<0.4]
    P('cut real candidate: event %d evt %d pt %.1f eta %.2f phi %.2f time %.1f ns\n   segments (station, time-offset, usable, nhitphi, claimed): %s\n   true muons pT>1 within 0.4 (tp=1/pumu=0, pt, eta, phi, r, bx, dR): %s'%(c[n,0],c[n,1],x['pt'][n],c[n,4],c[n,5],x['time'][n],
        [(int(x['s'][i,1]),round(float(x['s'][i,2]-(ODT if x['dt'][i] else OCSC)),1),bool(x['use'][i]),int(x['s'][i,4]),int(x['s'][i,6])) for i in r],
        [(int(a[1]),round(float(a[2]),2),round(float(a[3]),2),round(float(a[4]),2),round(float(a[5]),1),int(a[6]),round(float(dd),3)) for a,dd in zip(tr,d)]))
rr=base&x['in']&~keep(x,'fixed'); P('real candidates cut by the fixed window: %d, times %s'%(rr.sum(),np.round(np.sort(x['time'][rr]),1).tolist()))
L.close()
for f in('eff.csv','minbias.csv'): print('==',f); print(open(O+f).read())
