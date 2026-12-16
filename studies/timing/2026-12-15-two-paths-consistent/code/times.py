"""CPU ms per event of both paths, 300 events, mean of 2 repeats, first event left out (15 Dec 2026). NOT CHECKED. usage: times.py r1 r2
Reading of the JSON and the log, and the groups of the release modules, are taken from studies/timing/2026-12-15-two-chains/code/analyze.py, unchanged."""
import sys,csv,numpy as np; from collections import OrderedDict,defaultdict
sys.path.insert(0,'/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains/code'); import analyze as A
H='/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent'; A.H=H+'/out/timing/..'; tags=sys.argv[1:]
import json
A.FRAMEWORK+=['pathN']; GEM=('hltGemRecHits','hltGemSegments')
def load(p,s,t):  # same steps as analyze.load, other folders
    j=json.load(open(f'{H}/out/timing/{p}-{s}-{t}/timing.json')); n=j['total']['events']; ids,ev=A.read_log(f'/ceph/users/yagil/muhlt/two-paths-consistent/jobs/{p}-{s}-{t}.log'); assert n==len(ev)==len(ids),(n,len(ev),len(ids))
    return ids,ev,{m['label'].strip():(m['time_thread']-ev[0].get(m['label'].strip(),(0,0))[0])/(n-1) for m in j['modules'] if m['label'].strip() and m['type'].strip() and m['label'].strip() not in A.FRAMEWORK},n
def row(p,m):
    if m=='hltMuonGEMDigis': return '1b unpacking GEM'
    if m in('hltMuonCSCDigis','hltMuonDTDigis'): return '1a unpacking CSC, DT'
    if m in GEM: return '2b GEM hits and segments'
    if m in A.LOCAL: return '2a CSC, DT, RPC hits and segments'
    if m=='muhltMuons': return '3 matching, with the muon object and the L1 label'
    assert p=='R',m; g=A.group('today',m)
    if g.startswith('c. L2'): return '4 L2'
    if g.startswith('d.'): return '5 private tracking inside-out'
    if g.startswith('e.'): return '6 private tracking outside-in'
    if g.startswith('f.'): return '8 muon ID and candidates' if m in('hltPhase2L3Muons','hltPhase2L3MuonCandidates','hltL3fL1TkSingleMu22L3Filtered24Q') else '7a merging' if m=='hltPhase2L3MuonMerged' else '7b global fit' if m=='hltPhase2L3GlbMuon' else '7c release matcher, MuonIdProducer'
    if g.startswith('g.'): return '9 isolation, private tracking'
    return 'x not muon: '+g[4:]
W=csv.writer(open(H+'/out/times.csv','w')); W.writerow(['path','sample','row']+[f'cpu_ms_{t}' for t in tags]+['mean','err_mean_over_events']); wm=csv.writer(open(H+'/out/modules.csv','w')); wm.writerow(['path','sample','row','module']+[f'cpu_ms_{t}' for t in tags])
for s in ('bs','mb'):
    for p in ('R','N'):
        d=[load(p,s,t) for t in tags]; g=defaultdict(lambda:[0.]*len(tags)); pe=defaultdict(lambda:np.zeros(d[0][3]))
        for m in d[0][2]:
            for i in range(len(tags)): g[row(p,m)][i]+=d[i][2][m]; pe[row(p,m)]+=np.array([e.get(m,(0,0))[0] for e in d[i][1]])/len(tags)
            wm.writerow([p,s,row(p,m),m]+[round(x[2][m],4) for x in d])
        core=[k for k in g if k[0] in '12345678']; ng=[k for k in core if k!='2b GEM hits and segments' and k!='1b unpacking GEM']
        sets=[(k,[k]) for k in sorted(g)]+[('SUM without isolation',core),('SUM without GEM hits and segments',[k for k in core if k!='2b GEM hits and segments']),('SUM without any GEM module',ng),('SUM with isolation',core+[k for k in g if k[0]=='9'])]
        print('==',p,s,'events',d[0][3],'same events in all jobs:',all(x[0]==d[0][0] for x in d))
        for nm,ks in sets:
            v=[sum(g[k][i] for k in ks) for i in range(len(tags))]; e=sum(pe[k] for k in ks)[1:]; r=[p,s,nm]+[round(x,3) for x in v]+[round(sum(v)/len(v),3),round(e.std()/len(e)**.5,3)]; W.writerow(r); print('  ',*r[2:])
