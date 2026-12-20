"""Check 2 of the menu plan (20 Dec 2026): path decisions, ours (MUHLT_<path>) against the release, same events, same fixed L1, one job.
Reads TriggerResults of the check 2 outputs. Odd events first (the design cuts were chosen on even events), all events after.
Per sample and path: events with the L1 seed, events passing release and ours, and the 2 x 2 table (both, release only, ours only).
Clopper-Pearson 68% intervals on the fractions. usage: ana_check2.py > ../out/check2.txt. NOT CHECKED."""
import glob
from DataFormats.FWLite import Events, Handle
from scipy.stats import beta
import os
O = os.environ.get('CHECK2_DIR', '/ceph/users/yagil/muhlt/menu-v1/check2')  # CHECK2_DIR: test on other outputs
S = [('ZMM', 'RelValZMM_14'), ('WToMuNu', 'RelValWToMuNu_14TeV'), ('TTbar', 'RelValTTbar_14TeV'), ('MinBias', 'RelValMinBias_14TeV')]
P = [('IsoMu24', 'HLT_IsoMu24_FromL1TkMuon', 'pSingleTkMuon22'), ('Mu37_Mu27', 'HLT_Mu37_Mu27_FromL1TkMuon', 'pDoubleTkMuon15_7'),
     ('Mu17_Mu8', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon', 'pDoubleTkMuon15_7')]


def cp(k, n):
    if not n:
        return '-'
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.
    hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'


h = Handle('edm::TriggerResults')
for parity in ('odd', 'all'):
    print(f'== {parity} events, fixed L1 for release and ours. Fractions of all events of the sample, 68% intervals.')
    print('| sample | path | N events | jobs ok | L1 seed | release | ours | both | release only | ours only |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    for sn, sd in S:
        files = sorted(glob.glob(f'{O}/{sd}/*/out.root'))
        ok = [f for f in files if 'RUN END rc=0' in open(f.replace('out.root', 'job.log')).read()]
        c = {p[0]: [0] * 6 for p in P}
        n = 0
        for f in ok:
            for e in Events(f):
                if parity == 'odd' and e.eventAuxiliary().event() % 2 == 0:
                    continue
                e.getByLabel(('TriggerResults', '', 'MUHLT'), h)
                tr = h.product()
                nm = e.object().triggerNames(tr)
                d = {nm.triggerName(i): bool(tr.accept(i)) for i in range(tr.size())}
                n += 1
                for pn, pp, l1 in P:
                    r, o = d[pp], d['MUHLT_' + pp]
                    x = c[pn]
                    x[0] += d[l1]; x[1] += r; x[2] += o; x[3] += r and o; x[4] += r and not o; x[5] += o and not r
        for pn, pp, l1 in P:
            x = c[pn]
            print(f'| {sn} | {pn} | {n} | {len(ok)} of {len(files)} | {x[0]} | {x[1]}, {cp(x[1], n)} | {x[2]}, {cp(x[2], n)} | {x[3]} | {x[4]} | {x[5]} |')
