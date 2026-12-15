"""Release L3 muons (l3_*, seeded by the released L1) on the same odd events as the pull cut totals. Found = l3_pt > 3 within dR 0.05 of the truth muon (rule of 13 Dec). 15 Dec 2026, NOT CHECKED."""
import uproot,numpy as np,csv,sys
from collections import defaultdict
B=[3,4,5,10,200,1e9]; N=['3-4','4-5','5-10','10-200','>200']; R=['barrel','overlap','endcap']
k=defaultdict(int);n=defaultdict(int);o=ne=0
for l in open('studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt'):
    s,f=l.split()[:2]
    if s not in('BsToMuMu','MinBias'): continue
    a=uproot.open(f)['probe/t'].arrays(['evt','tp_pt','tp_eta','tp_phi','tp_vx','tp_vy','l3_pt','l3_eta','l3_phi'],library='np')
    for i in range(len(a['evt'])):
        if a['evt'][i]%2==0: continue
        q=a['l3_pt'][i]>3; e=a['l3_eta'][i][q]; p=a['l3_phi'][i][q]
        if s=='MinBias': ne+=1; o+=int(q.sum()); continue
        for t in np.where((a['tp_pt'][i]>3)&(abs(a['tp_eta'][i])<2.4)&(np.hypot(a['tp_vx'][i],a['tp_vy'][i])<1))[0]:
            d=np.hypot(e-a['tp_eta'][i][t],(p-a['tp_phi'][i][t]+np.pi)%(2*np.pi)-np.pi); ae=abs(a['tp_eta'][i][t])
            c=(N[np.searchsorted(B,a['tp_pt'][i][t],'right')-1],R[0 if ae<.83 else 1 if ae<1.24 else 2]); n[c]+=1; k[c]+=int((d<.05).any())
print('release BsToMuMu',sum(k.values()),'of',sum(n.values()),'MinBias objects',o,'events',ne,o/ne)
T={(r['ptbin'],r['region']):r for r in csv.DictReader(open('studies/io-match/2026-12-15-pull-direction-scan/recompute-blind/out/table2.csv')) if r['set']=='T f=0.99'}
w=csv.writer(open(sys.argv[1],'w')); w.writerow('ptbin,region,n_release,found_release,n_new,found_new'.split(','))
for b in N:
    for r in R:
        t=T.get((b,r)); w.writerow([b,r,n[b,r],k[b,r],t and t['n'],t and t['k']])
print(open(sys.argv[1]).read() if not w else '')
