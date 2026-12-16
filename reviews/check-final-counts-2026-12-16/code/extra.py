import sys;sys.path.insert(0,'/ceph/users/yagil/muhlt/blind-2026-12-16-final/check/code')
import proc as P,numpy as np,collections,csv
from multiprocessing import Pool
L=[l.split() for l in open(P.INP+'files.txt') if l.strip()];O=P.OUT.replace('parts/','')
def go(i):
    s=L[i][0];C=collections.Counter();pos=[]
    for E in P.events(L[i][1]):
        trk,seg,_=P.build(E);M=P.match(trk,seg);ss=P.cs[seg['ic']]
        st=np.stack([M[:,ss==k].any(1) for k in range(8)],1) if len(ss) else np.zeros((len(trk['pt']),8),bool)
        n=st.sum(1);r=P.reg(trk['eta']);U=n>=np.array([1,1,2])[r]
        tm=seg['time']+np.where(P.cdet[seg['ic']]==1,.014,.174);nov=(P.cdet[seg['ic']]==1)&((seg['time']==0)|(seg['time']<=-998));it=nov|(np.abs(tm)<=12.5)
        n2=np.stack([M[:,(ss==k)&it].any(1) for k in range(8)],1).sum(1) if len(ss) else n;U2=n2>=np.array([1,1,2])[r]
        t2=E['tp_pt']>2;pm=(E['pumu_pt']>2)&(E['pumu_bx']==0);re=np.r_[E['tp_eta'][t2],E['pumu_eta'][pm]];rp=np.r_[E['tp_phi'][t2],E['pumu_phi'][pm]]
        rl=P.anyin(trk['eta'],trk['phi'],re,rp,.05);odd=int(E['evt']%2)
        if s=='MinBias':
            for k in range(3): C[f'{P.RG[k]} U fake, {"odd" if odd else "even"}']+=int((U&~rl&(r==k)).sum());C[f'{P.RG[k]} U fake with the +-12.5 ns window also for tracks, {"odd" if odd else "even"}']+=int((U2&~rl&(r==k)).sum())
            C['U tracks']+=int(U.sum());C['U fakes']+=int((U&~rl).sum())
            C['U tracks 3-4 GeV barrel+overlap matched by DT4 only']+=int((U&(trk['pt']<4)&(r<2)&(n==1)&st[:,3]).sum())
            C['U fakes with trk_tp>=0']+=int((U&~rl&(trk['tp']>=0)).sum());C['U real with trk_tp>=0']+=int((U&rl&(trk['tp']>=0)).sum())
            if U.sum()>1:
                d=P.drmat(trk['eta'][U],trk['phi'][U],trk['eta'][U],trk['phi'][U])+9*np.eye(U.sum());C['U tracks within 0.02 of another U track']+=int((d.min(1)<.02).sum())
            C['U tracks real by chance (truth turned by pi/2)']+=int((U&P.anyin(trk['eta'],trk['phi'],re,rp+np.pi/2,.05)).sum())
            S=P.sa_prep(seg);c=P.sa_run(S,np.ones(len(ss),bool));c=c[c[:,0]>3];C['standalone All pT>3']+=len(c);C['standalone real by chance (truth turned by pi/2)']+=int(P.anyin(c[:,2],c[:,3],re,rp+np.pi/2,.2).sum())
            C['standalone real with dR<0.1']+=int(P.anyin(c[:,2],c[:,3],re,rp,.1).sum());C['standalone real with dR<0.2']+=int(P.anyin(c[:,2],c[:,3],re,rp,.2).sum());C['standalone real with dR<0.3']+=int(P.anyin(c[:,2],c[:,3],re,rp,.3).sum())
        else:
            tmu=(E['tp_pt']>3)&(abs(E['tp_eta'])<2.4)&(np.hypot(E['tp_vx'],E['tp_vy'])<1)
            f=P.anyin(E['tp_eta'][tmu],E['tp_phi'][tmu],trk['eta'][U],trk['phi'][U],.05);g=np.isin(np.flatnonzero(tmu),trk['tp'][U]);f2=P.anyin(E['tp_eta'][tmu],E['tp_phi'][tmu],trk['eta'][U2],trk['phi'][U2],.05)
            for k,v in (('true',len(f)),('found U by dR',f.sum()),('found U by the stored link trk_tp',g.sum()),('both',(f&g).sum()),('found U with the +-12.5 ns window also for tracks',f2.sum())): C[s+' '+k]+=int(v)
            full=dict(pt=E['trk_pt'],eta=E['trk_eta'],phi=E['trk_phi'],q=E['trk_q'],dz=E['trk_dz']);ic,kn=P.cidx(E['io_ch_id']);t=E['io_ch_trk'];h=np.flatnonzero(kn);h=h[(full['pt'][t[h]]>3)&(E['trk_tp'][t[h]]>=0)]
            if len(h):
                c=P.cross(full,t[h],ic[h]);j=ic[h];X=P.cP[j]
                # outward = dy projected on +z sign(eta) for DT, on +r for CSC. bend = dx projected on the azimuthal direction times charge
                ph=np.arctan2(X[:,1],X[:,0]);er=np.stack([np.cos(ph),np.sin(ph),0*ph],1);ep=np.stack([-np.sin(ph),np.cos(ph),0*ph],1)
                dt=P.cdet[j]==1;sy=np.where(dt,np.sign(P.cY[j,2])*np.sign(full['eta'][t[h]]),np.sign((P.cY[j]*er).sum(1)));sx=np.sign((P.cX[j]*ep).sum(1))*full['q'][t[h]]
                pos.append(np.column_stack([np.full(len(h),odd),P.cs[j],full['pt'][t[h]],c['ok'],(c['y']-E['io_ch_y'][h])*sy,(c['x']-E['io_ch_x'][h])*sx]))
    return C,np.concatenate(pos) if pos else np.zeros((0,6))
if __name__=='__main__':
    with Pool(12) as p: R=p.map(go,range(len(L)),chunksize=1)
    T=sum((r[0] for r in R),collections.Counter());
    with open(O+'extra_counts.csv','w') as f:
        w=csv.writer(f);w.writerow(['count','value'])
        for k,v in sorted(T.items()): w.writerow([k,v]);print(k,'|',v)
    a=np.concatenate([r[1] for r in R]);a=a[a[:,3]>0];sn=['DT1','DT2','DT3','DT4','CSC1','CSC2','CSC3','CSC4'];pb=[3,4,5,10,20,1e9]
    with open(O+'extra_position_signed.csv','w') as f:
        w=csv.writer(f);h=['half','station','pT bin','n','outward y median','half width','err','bending x median','half width','err'];w.writerow(h);print('\n| '+' | '.join(h)+' |\n|'+'---|'*10)
        for o in(1,0):
            for s in range(8):
                for b in range(5):
                    q=(a[:,0]==o)&(a[:,1]==s)&(a[:,2]>pb[b])&(a[:,2]<=pb[b+1]);n=q.sum()
                    if n<5: continue
                    row=['odd' if o else 'even',sn[s],['3-4','4-5','5-10','10-20','>20'][b],n]
                    for c in(4,5): v=np.percentile(a[q,c],[16,50,84]);y=(v[2]-v[0])/2;row+=['%.3f'%v[1],'%.3f'%y,'%.3f'%(1.2533*y/np.sqrt(n))]
                    w.writerow(row);print('| '+' | '.join(map(str,row))+' |')
    # from the saved lists
    for s in('BsToMuMu','ZMM'):
        m=np.genfromtxt(O+f'list_mu_{s}.csv',delimiter=',',names=True)
        for o in(1,0):
            q=m['odd']==o
            ad=q&(m['U_L1']==0)&(m['SA_Rest_pt3_L1']>0);print(s,'odd' if o else 'even','missed by U+L1',int((q&(m['U_L1']==0)).sum()),'of them found by U without L1',int((q&(m['U_L1']==0)&(m['U']>0)).sum()),'| added by Rest+L1',int(ad.sum()),'of them U without L1 has it',int((ad&(m['U']>0)).sum()),'| form All+L1 would add',int((q&(m['U_L1']==0)&(m['SA_All_pt3_L1']>0)).sum()),'| added with another true muon within 0.4',int((ad&(m['dR_nearest_true']<.4)).sum()),'| no-L1 added',int((q&(m['U']==0)&(m['SA_Rest_pt3']>0)).sum()),'with another true muon within 0.4',int((q&(m['U']==0)&(m['SA_Rest_pt3']>0)&(m['dR_nearest_true']<.4)).sum()))
    import itertools;pp=[p for p in itertools.combinations(range(9),2) if p!=(4,5)];print('pairs switched off',[p for p,u in zip(pp,P.SC['use']) if not u]);ok=P.T['ok']
    print('ok eta range per table',[(int(i),round(float(np.flatnonzero(ok[i]).min()*.05),2),round(float(np.flatnonzero(ok[i]).max()*.05+.05),2)) for i in range(9)])
