# gmt-dedup: which track-finder pairs make the duplicates, per collection; details of found muons lost by a variant;
# whether the dedup variants differ from each other at all.
# Same truth and matching rule as eff_dedup.py (prompt TP, pT>2, |eta|<2.4, dR<0.1 at ME2/MB2, else ME1/MB1).
# usage: python3 dup_types.py <sample> <dedup csv> <ntuple files...>
import sys, itertools, collections, uproot, numpy as np, pandas as pd
sample, fcsv, nt = sys.argv[1], sys.argv[2], sys.argv[3:]
sa = pd.read_csv(fcsv, dtype={'stub_layers': str}); sa = sa[sa.coll != '_event_']
colls = ['r120bz', 'r120bzd1', 'r120bzd30', 'r120bzd30e']
for c in colls[2:]:
    a = sa[sa.coll == 'r120bzd1'].drop(columns='coll').values.tolist(); b = sa[sa.coll == c].drop(columns='coll').values.tolist()
    print(f'{sample}: r120bzd1 vs {c} identical rows: {a == b} ({len(a)} vs {len(b)})')
G = dict(tuple(sa.groupby(['run', 'lumi', 'evt'])))
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
TF = {0: 'KMTF', 1: 'OMTF', 2: 'OMTF', 3: 'EMTF', 4: 'EMTF'}
cnt = {c: collections.Counter() for c in colls}
for f in nt:
    t = uproot.open(f)['probe/t']
    br = ['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'] + [f'tp_{s}_{c}' for s in ('csc1', 'csc2', 'dt1', 'dt2') for c in ('eta', 'phi')]
    A = t.arrays(br, library='np')
    for i in range(len(A['run'])):
        k = (int(A['run'][i]), int(A['lumi'][i]), int(A['evt'][i]))
        s = G.get(k)
        if s is None: continue
        pos = {st: (A[f'tp_{st}_eta'][i], A[f'tp_{st}_phi'][i]) for st in ('csc1', 'csc2', 'dt1', 'dt2')}
        for j in range(len(A['tp_pt'][i])):
            pt = A['tp_pt'][i][j]; eta = A['tp_eta'][i][j]
            if not (np.hypot(A['tp_vx'][i][j], A['tp_vy'][i][j]) < 1 and pt > 2 and abs(eta) < 2.4): continue
            refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc2', 'dt2') if pos[st][0][j] > -900]
            if not refs: refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc1', 'dt1') if pos[st][0][j] > -900]
            if not refs: continue
            M = {}
            for c in colls:
                x = s[s.coll == c]
                M[c] = x[[any(np.hypot(m.eta - e, dphi(m.phi, p)) < 0.1 for e, p in refs) for _, m in x.iterrows()]]
                if len(M[c]) >= 2:
                    for a, b in itertools.combinations(M[c].itertuples(), 2):
                        q = 'same hwQual' if a.hwQual == b.hwQual else 'diff hwQual'
                        cnt[c]['-'.join(sorted([TF[a.tf], TF[b.tf]])) + ' ' + q] += 1
            if len(M['r120bz']) and not len(M['r120bzd1']):
                print(f'LOST {sample} {k} truth pt {pt:.2f} eta {eta:.3f} phi {A["tp_phi"][i][j]:.3f} refs {[(round(float(e),3), round(float(p),3)) for e, p in refs]}')
                print('  matched in r120bz:'); print(M['r120bz'].to_string())
                print('  all SA of the event in r120bz and r120bzd1:'); print(s[s.coll.isin(['r120bz', 'r120bzd1'])].to_string())
for c in colls:
    print(f'{sample} {c}: duplicate SA pairs (same truth muon) by TF pair and quality tie: {dict(sorted(cnt[c].items()))}')
