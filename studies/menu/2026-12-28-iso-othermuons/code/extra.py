# Release on the same 400 Z events (pre5, release run of 27 Dec), and what the events gained in tt-bar are. usage (env.sh): python3 -B extra.py > out/extra.txt
import pickle, collections, math
W='/ceph/users/yagil/muhlt/muon-iso-2026-12-28'
def wil(k, n):
    p = k / n; d = 1 + 1 / n; c = (p + .5 / n) / d; h = math.sqrt(p * (1 - p) / n + .25 / n / n) / d; return '%d %5.1f [%.1f, %.1f]' % (k, 100 * p, 100 * (c - h), 100 * (c + h))
def sig(r, p):
    g=[x for x in r['gen'] if x[5] in (23,24,15,443) and abs(x[1])<2.4]
    return sum(x[0]>8 for x in g)>=2 and any(x[0]>17 for x in g) if p=='Mu17Mu8' else any(x[0]>24 for x in g)
P=pickle.load(open('/ceph/users/yagil/hltmenu/release-pre5-timing-2026-12-27-v1/zmm-rel/paths.pkl','rb')); N=P['pathnames']; R={tuple(e['id']):e['acc'] for e in P['events']}
D=pickle.load(open(W+'/iso/zmm.pkl','rb'))[0]; assert len(R)==400 and set(k[:3] for k in D)<=set(R)   # the 76 events left out have no muon seed in ours
for p,h,l in (('Mu17Mu8','HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon','pDoubleTkMuon15_7'),('IsoMu24','HLT_IsoMu24_FromL1TkMuon','pSingleTkMuon22')):
    a={k:R[k[:3]][N.index(h)] for k in D}; tot=sum(x[N.index(h)] for x in R.values()); s={k:R[k[:3]][N.index(l)] for k in D}
    print('zmm accepted of 400', p, 'release', tot, 'ours', sum(r[p+'off'] for r in D.values()), 'option', sum(r[p+'on'] for r in D.values()))
    q=[k for k,r in D.items() if sig(r,p) and r['L1'+p] and s[k]]; n=len(q)
    print('   signature and both seeds N %d | release %s | ours %s | option %s' % (n, wil(sum(a[k] for k in q),n), wil(sum(D[k][p+'off'] for k in q),n), wil(sum(D[k][p+'on'] for k in q),n)))
D=pickle.load(open(W+'/iso/tt.pkl','rb'))[0]
for p in ('Mu17Mu8','IsoMu24'):
    c=collections.Counter()
    for r in D.values():
        if r[p+'on'] and not r[p+'off']:
            c['signature' if sig(r,p) else 'one generator muon above 8 GeV from Z, W, tau or J/psi' if any(x[5] in (23,24,15,443) and abs(x[1])<2.4 and x[0]>8 for x in r['gen']) else 'none']+=1
    print('tt gained',p,dict(c))
