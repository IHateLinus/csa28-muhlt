# Path decisions of the full menu with the option off and on, event by event. usage (env.sh): python3 -B compare.py > compare.txt
import ROOT, os, pickle, re
from DataFormats.FWLite import Events, Handle
W = '/ceph/users/yagil/muhlt/muon-iso-2026-12-28'
def read(tag):
    ev = Events('%s/full/%s/full_tr.root' % (W, tag)); h = Handle('edm::TriggerResults'); D = {}
    for e in ev:
        e.getByLabel(('TriggerResults', '', 'HLTX'), h); t = h.product(); n = e.object().triggerNames(t); a = e.eventAuxiliary().id(); k = (a.run(), a.luminosityBlock(), a.event())
        assert k not in D; D[k] = {str(n.triggerName(i)): t.accept(i) for i in range(t.size())}
    return D
M = 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon'
for s in ('etab', 'tt'):
    if not (os.path.exists('%s/full/%s-on/full_tr.root' % (W, s)) and os.path.exists('%s/full/%s-off/full_tr.root' % (W, s))): print(s, 'not run'); continue
    A, B = read(s + '-off'), read(s + '-on'); assert set(A) == set(B); P = sorted(next(iter(A.values()))); assert all(sorted(x) == P for D in (A, B) for x in D.values())
    print('%s, %d events, %d paths, %d of them HLT_' % (s, len(A), len(P), sum(p.startswith('HLT_') for p in P)))
    for p in P:
        g = sum(B[k][p] and not A[k][p] for k in A); l = sum(A[k][p] and not B[k][p] for k in A)
        if g or l: print('  changes: %s off %d on %d, gained %d lost %d' % (p, sum(x[p] for x in A.values()), sum(x[p] for x in B.values()), g, l))
    print('  decisions compared in the other paths: %d' % (len(A) * (len(P) - 1)))
    for p in P:
        if re.match('HLT_.*Mu', p): print('  %-75s off %4d on %4d' % (p, sum(x[p] for x in A.values()), sum(x[p] for x in B.values())))
    if s == 'etab':   # the same events in the stored production, isolation and filters rerun there (iso/etab.pkl). Events without a muon L1 seed are not in it.
        D = {k[:3]: v for k, v in pickle.load(open(W + '/iso/etab.pkl', 'rb'))[0].items()}; c = [k for k in A if k in D]
        print('  same events in the stored files %d, Mu17_Mu8 decisions that differ off %d on %d' % (len(c), sum(A[k][M] != D[k]['Mu17Mu8off'] for k in c), sum(B[k][M] != D[k]['Mu17Mu8on'] for k in c)))
