"""Extra checks: (a) my crossing point against the stored io_ch_x/y state, (b) M1 muons against tracks and L1, (c) what the fakes are, (d) found by a track not linked to a true muon."""
import pickle, collections, numpy as np, uproot, sys
B='/ceph/users/yagil/muhlt/blind-2026-12-16-stations/'
sys.path.insert(0,B+'check/code'); from extract import *
NEED=lambda p,r:(1,1,2)[r]
L=open(I+'files.txt').read().split('\n')
res=collections.defaultdict(list); m1=collections.Counter(); ratio=[]; kinds=collections.Counter(); lone=collections.Counter(); m1kind=collections.Counter(); okmiss=collections.Counter()
for i in range(110):
    samp,nt,_=L[i].split(); evs,_=pickle.load(open(B+f'check/work/{i}.pkl','rb'))
    d=uproot.open(nt)['probe/t'].arrays(['trk_pt','trk_eta','trk_phi','trk_q','trk_dz','trk_any_pdg','trk_any_bx','trk_any_r','trk_any_pt','trk_tp','io_ch_trk','io_ch_id','io_ch_x','io_ch_y','l1tkfix_pt','l1tkfix_eta','l1tkfix_phi'],library='np')
    for k,e in enumerate(evs):
        g=lambda n:d[n][k]
        te,tp=g('trk_eta').astype(float),g('trk_phi').astype(float)
        if samp!='MinBias':
          for j in range(len(g('io_ch_trk'))):
            t=g('io_ch_trk')[j]; c=CH.get(int(g('io_ch_id')[j]))
            if t<0 or t>=len(te) or c is None or g('trk_tp')[t]<0 or g('trk_pt')[t]<3: continue
            pt=float(g('trk_pt')[t]); b=min(int(abs(te[t])/0.05),51); lab='3-5' if pt<5 else '5-10' if pt<10 else '>10'
            okmiss[c['s'],bool(OK[c['tb'],b])]+=1
            if not OK[c['tb'],b]: continue
            v=direction(A,Bt,c['tb'],b,pt,te[t],tp[t],int(g('trk_q')[t])); o=np.array([0,0,float(g('trk_dz')[t])])
            h=o+((c['p']-o)@c['z'])/(v@c['z'])*v-c['p']
            res[c['s'],lab].append((h@c['x']-g('io_ch_x')[j],h@c['y']-g('io_ch_y')[j]))
        LL=g('l1tkfix_pt')>2; le,lp=g('l1tkfix_eta')[LL].astype(float),g('l1tkfix_phi')[LL].astype(float)
        true=np.concatenate([e['tp'][e['tp'][:,0]>2][:,1:3],e['pu'][(e['pu'][:,0]>2)&(e['pu'][:,3]==0)][:,1:3]])
        def cls(j):
            if abs(g('trk_any_pdg')[j])==13:
                return 'muon bx0 pt>2' if g('trk_any_bx')[j]==0 and g('trk_any_pt')[j]>2 else 'muon other'
            return 'no link' if g('trk_any_pdg')[j]==0 else 'hadron or other'
        def fake(x): return not(len(true) and dr(x[1],x[2],true[:,0],true[:,1]).min()<0.05)
        if e['M1'] is not None:
            for x in e['M1']:
                m1[samp,'muons']+=1
                m1[samp,'L1 within 0.025']+=bool(len(le) and dr(x[1],x[2],le,lp).min()<0.025)
                r=dr(x[1],x[2],te,tp); j=int(np.argmin(r)); near=r[j]<0.01
                m1[samp,'trk within 0.01']+=bool(near)
                if near: ratio.append(x[0]/g('trk_pt')[j]); m1[samp,'that trk pt<=3']+=bool(g('trk_pt')[j]<=3)
                if samp=='MinBias' and fake(x): kinds['M1','odd',cls(j) if near else 'no track']+=1
        for t in e['trk']:
            r=region(t['eta'])
            if bin(t['masks'][r]).count('1')>=NEED(t['pt'],r):
                j=int(np.argmin(dr(t['eta'],t['phi'],te,tp)))
                if samp=='MinBias' and fake((0,t['eta'],t['phi'])): kinds['P','odd' if e['id'][2]%2 else 'even',cls(j)]+=1
                if samp!='MinBias':
                    gd=e['tp'][(e['tp'][:,0]>3)&(abs(e['tp'][:,1])<2.4)&(e['tp'][:,3]<1)]
                    if len(gd) and dr(t['eta'],t['phi'],gd[:,1],gd[:,2]).min()<0.05: lone[samp,'trk_tp>=0' if t['tp']>=0 else 'trk_tp<0']+=1
NM=['MB1','MB2','MB3','MB4','ME1','ME2','ME3','ME4']
print('my crossing minus stored state (cm), tracks linked to a true muon: station, pT, n, dx median, dx half width, dy median, dy half width')
h=lambda a:f'{np.median(a):.2f} {(np.percentile(a,84)-np.percentile(a,16))/2:.2f}'
for (s,l),v in sorted(res.items()): v=np.array(v); print(NM[s],l,len(v),h(v[:,0]),h(v[:,1]))
print('pairs outside / inside the ok table',{NM[s]:(okmiss[s,False],okmiss[s,True]) for s in range(8)})
for a,b in sorted(m1.items()): print('M1',*a,b)
print('M1 pt / trk pt: 1, 50, 99 percentile',np.percentile(ratio,[1,50,99]),'off by >1%',sum(abs(np.array(ratio)-1)>.01),'of',len(ratio))
for a,b in sorted(kinds.items()): print('fakes',*a,b)
print('P muons within 0.05 of a true muon',dict(lone))
