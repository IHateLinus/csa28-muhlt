"""Who finds which BsToMuMu muon, release or ours with the same L1, and where ours loses the ones only the release finds. compare.py with one block added. NOT CHECKED. usage: who_finds.py <outdir> <list>"""
"""Today's HLT muons against the new chain, one change at a time (15 Dec 2026). NOT CHECKED.
Same odd events (v14), same muons (prompt, tp_pt > 3, |eta| < 2.4, r < 1 cm), same rules for every setup:
  object = pT > 3. Found = an object within dR 0.05 of the true muon at the vertex.
  MinBias object is real if within dR 0.05 of any true muon (signal or pileup in time, pT > 2, decays in flight included), else fake.
Setups: today = l3_* (seeded by the L1 as released). New = global tracks with segments in >= 2 stations (release propagation, pull cut f = 0.99),
with and without the direction cut (x and y, q = 0.98). New is run near an L1 tracker muon as released (pt > 2, dR < 0.025), near one with the L1 eta fix, and with no L1.
The selection of the tracks is taken from dir_scan.py, unchanged. usage: compare.py <outdir> <list>"""
import sys,os,csv,contextlib,io,numpy as np,uproot,awkward as ak
from collections import Counter
out,lst=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); H=os.path.dirname(os.path.abspath(__file__))
sys.argv=['dir_scan.py',out+'/dirscan',lst]; G={}
with contextlib.redirect_stdout(io.StringIO()) as s: exec(open(H+'/../../2026-12-15-direction-cut/code/dir_scan.py').read(),G)
print([l for l in s.getvalue().splitlines() if "'pull only'" in l or "x and y q=0.98" in l])
D,found=G['D'],G['found']; paths=[l.split()[:2] for l in open(lst) if l.strip()]
BR='evt tp_pt tp_eta tp_phi tp_vx tp_vy trk_pt trk_eta trk_phi l3_pt l3_eta l3_phi l1tk_pt l1tk_eta l1tk_phi l1tkfix_pt l1tkfix_eta l1tkfix_phi pumu_pt pumu_eta pumu_phi pumu_bx'.split()
dR=lambda e1,p1,e2,p2:np.hypot(np.subtract.outer(e1,e2),(np.subtract.outer(p1,p2)+np.pi)%(2*np.pi)-np.pi)
near=lambda e1,p1,e2,p2,c:(dR(e1,p1,e2,p2)<c).any(1) if len(e2) and len(e1) else np.zeros(len(e1),bool)
PB=[3,4,5,10,1e9]; PN=['3-4','4-5','5-10','>10']; RN=['barrel','overlap','endcap']; reg=lambda e:np.where(abs(e)<.83,0,np.where(abs(e)<1.24,1,2))
N=Counter();K=Counter();M=Counter();ev=0; per={}; W=Counter()
for (lab,p),d in zip(paths,D):
    a=uproot.open(p)['probe/t'].arrays(BR,library='np'); F={'nodir':found(d,0,0),'dir':found(d,.98,1)}; o=0
    for i in range(len(a['evt'])):
        x={b:np.asarray(a[b][i]) for b in BR}; nt=len(x['trk_pt']); sl=slice(o,o+nt); o+=nt
        if x['evt']%2==0: continue
        S={}; q=x['l3_pt']>3; S['today']=(x['l3_eta'][q],x['l3_phi'][q])
        for c in ('nodir','dir'):
            k=F[c][sl]; e,ph=x['trk_eta'][k],x['trk_phi'][k]; S['new noL1 '+c]=(e,ph)
            for L in ('l1tk','l1tkfix'):
                z=x[L+'_pt']>2; m=near(e,ph,x[L+'_eta'][z],x[L+'_phi'][z],.025); S[f'new {L} {c}']=(e[m],ph[m])
        if lab=='MinBias':
            ev+=1; t1=x['tp_pt']>2; t2=(x['pumu_pt']>2)&(x['pumu_bx']==0); te=np.r_[x['tp_eta'][t1],x['pumu_eta'][t2]]; tp=np.r_[x['tp_phi'][t1],x['pumu_phi'][t2]]
            for n,(e,ph) in S.items():
                r=near(e,ph,te,tp,.05); M[n,'real']+=int(r.sum()); M[n,'fake']+=int((~r).sum()); per.setdefault(n,[]).append(int((~r).sum()))
                for g in range(3): M[n,'fake '+RN[g]]+=int((~r&(reg(e)==g)).sum())
            continue
        t=(x['tp_pt']>3)&(abs(x['tp_eta'])<2.4)&(np.hypot(x['tp_vx'],x['tp_vy'])<1); e0,p0,pt=x['tp_eta'][t],x['tp_phi'][t],x['tp_pt'][t]; b=np.searchsorted(PB,pt,'right')-1; g=reg(e0)
        for j in range(len(pt)): N[lab,RN[g[j]],PN[b[j]]]+=1
        if lab=='BsToMuMu':
            H2={n:near(e0,p0,e,ph,.05) for n,(e,ph) in S.items()}
            for j in range(len(pt)):
                T,O=H2['today'][j],H2['new l1tk dir'][j]
                z=x['l1tk_pt']>2; L1=near(e0[j:j+1],p0[j:j+1],x['l1tk_eta'][z],x['l1tk_phi'][z],.2)[0]
                w='both' if T and O else 'neither' if not T and not O else 'ours only' if O else 'release only, '+('our matching misses it' if not H2['new noL1 nodir'][j] else 'our direction cut loses it' if not H2['new noL1 dir'][j] else 'our L1 link loses it, L1 muon within 0.2' if L1 else 'our L1 link loses it, no L1 muon within 0.2')
                W[RN[g[j]],PN[b[j]],w]+=1
        for n,(e,ph) in S.items():
            h=near(e0,p0,e,ph,.05)
            for j in np.where(h)[0]: K[n,lab,RN[g[j]],PN[b[j]]]+=1
    assert o==d['nt'],p
w=csv.writer(open(out+'/who_finds.csv','w')); w.writerow(['region','pt','who','muons'])
for q in sorted(W): w.writerow([*q,W[q]])
for g in RN: print(g,{q:sum(v for k,v in W.items() if k[0]==g and k[2]==q) for q in sorted({k[2] for k in W})})
print('END ok')
