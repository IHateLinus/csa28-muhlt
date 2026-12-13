# gmt-dedup: copy of sa-loss code/eff_fake.py (same definitions), collections of the dedup outputs, plus found muons lost.
# Efficiency, duplicates and unmatched SA muons per gmtbypass variant.
# Truth: signal-interaction muon TPs of the probe-v7 ntuples (pT>0.5 stored). Prompt truth: r_vtx<1 cm, pT>2.
# A prompt truth muon is found by a collection if an SA prompt muon is within dR<0.1 of its mean sim-hit position at ME2 or at MB2
# (those that exist; if neither exists, ME1 or MB1). Duplicates: number of such SA minus 1.
# Unmatched SA: no signal muon TP (any pT>=0.5, any vertex) has a station position (ME1, ME2, MB1, MB2) within dR<0.3.
# usage: python3 eff_fake.py <sample> <bypass csv> <ntuple files...>
import sys, uproot, numpy as np, pandas as pd
sample, fcsv, nt = sys.argv[1], sys.argv[2], sys.argv[3:]
sa = pd.read_csv(fcsv, dtype={'stub_layers': str})
evs = sa[sa.coll == '_event_'][['run', 'lumi', 'evt']]; sa = sa[sa.coll != '_event_']
colls = ['r120bz', 'r120bzoff', 'r120bzd1', 'r120bzd30', 'r120bzd30e']
G = dict(tuple(sa.groupby(['run', 'lumi', 'evt'])))
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
def region(ae): return 'barrel' if ae < 0.83 else ('overlap' if ae < 1.24 else ('endcap' if ae < 2.4 else None))
BINS = {'barrel': [0, 0.83], 'overlap': [0.83, 0.9, 1.0, 1.1, 1.24], 'endcap': [1.24, 1.6, 2.0, 2.2, 2.4]}
tru, unm, nevt = [], [], 0
evset = set(map(tuple, evs.values))
for f in nt:
    t = uproot.open(f)['probe/t']
    br = ['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy'] + [f'tp_{s}_{c}' for s in ('csc1', 'csc2', 'dt1', 'dt2') for c in ('eta', 'phi')]
    A = t.arrays(br, library='np')
    for i in range(len(A['run'])):
        k = (int(A['run'][i]), int(A['lumi'][i]), int(A['evt'][i]))
        assert k in evset, ('event missing in bypass output', k)
        nevt += 1
        s = G.get(k, sa.iloc[:0])
        pos = {st: (A[f'tp_{st}_eta'][i], A[f'tp_{st}_phi'][i]) for st in ('csc1', 'csc2', 'dt1', 'dt2')}
        allpos = [(e, p) for st in pos for e, p in zip(*pos[st]) if e > -900]
        for c in colls:
            x = s[s.coll == c]
            for _, m in x.iterrows():
                ok = any(np.hypot(m.eta - e, dphi(m.phi, p)) < 0.3 for e, p in allpos)
                if not ok:
                    unm.append(dict(sample=sample, coll=c, key=k, tf=m.tf, pt=m.pt, eta=m.eta))
        for j in range(len(A['tp_pt'][i])):
            pt = A['tp_pt'][i][j]; eta = A['tp_eta'][i][j]
            if not (np.hypot(A['tp_vx'][i][j], A['tp_vy'][i][j]) < 1 and pt > 2): continue
            reg = region(abs(eta))
            if reg is None: continue
            refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc2', 'dt2') if pos[st][0][j] > -900]
            if not refs: refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc1', 'dt1') if pos[st][0][j] > -900]
            r = dict(sample=sample, key=k, reg=reg, eta=eta, pt=pt, hasref=len(refs) > 0)
            for c in colls:
                x = s[s.coll == c]
                n = 0
                for _, m in x.iterrows():
                    if any(np.hypot(m.eta - e, dphi(m.phi, p)) < 0.1 for e, p in refs): n += 1
                r['n_' + c] = n
            tru.append(r)
T = pd.DataFrame(tru); U = pd.DataFrame(unm)
T.to_csv(fcsv.replace('.csv', '') + '_truth.csv', index=False); U.to_csv(fcsv.replace('.csv', '') + '_unmatched.csv', index=False)
print(f'##### sample {sample}: events {nevt}, prompt truth muons (pT>2) {len(T)}, without any station position {int((~T.hasref).sum())}')
T = T[T.hasref]
def fmt(k, n): return f'{k}/{n} ({100.*k/n:.1f}%)' if n else '0/0'
for reg in ['barrel', 'overlap', 'endcap']:
    d = T[T.reg == reg]
    if len(d) == 0: continue
    b = BINS[reg]; d = d.assign(ab=pd.cut(d.eta.abs(), b, right=False))
    rows = []
    for c in colls:
        row = {'coll': c, 'all': fmt(int((d['n_' + c] > 0).sum()), len(d))}
        for ab, dd in d.groupby('ab', observed=True):
            row[str(ab)] = fmt(int((dd['n_' + c] > 0).sum()), len(dd))
        found = d[d['n_' + c] > 0]
        row['dup (found w/ >=2 SA)'] = f"{int((found['n_' + c] >= 2).sum())}/{len(found)}"
        rows.append(row)
    print(f'--- {reg}: efficiency found/N (dR<0.1 at ME2/MB2), duplicates'); print(pd.DataFrame(rows).to_string(index=False))
print(f'--- unmatched SA muons (no signal muon TP station position within dR<0.3), total and per event (events {nevt}), by SA track finder')
rows = []
for c in colls:
    u = U[U.coll == c] if len(U) else U
    ntot = int((sa.coll == c).sum())
    row = {'coll': c, 'SA total': ntot, 'unmatched': len(u), 'per event': f'{len(u)/nevt:.3f}'}
    for nm, tfs in [('BMTF', [0]), ('OMTF', [1, 2]), ('EMTF', [3, 4])]:
        row['unm ' + nm] = int(u.tf.isin(tfs).sum()) if len(u) else 0
        row['all ' + nm] = int(((sa.coll == c) & sa.tf.isin(tfs)).sum())
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
print('--- found muons lost by the new cleaning (found by r120bz, not found by the variant), and gained; per region')
rows = []
for c in colls[1:]:
    row = {'coll': c}
    for reg in ['barrel', 'overlap', 'endcap']:
        d = T[T.reg == reg]
        row[reg + ' lost'] = int(((d['n_r120bz'] > 0) & (d['n_' + c] == 0)).sum())
        row[reg + ' gained'] = int(((d['n_r120bz'] == 0) & (d['n_' + c] > 0)).sum())
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
print('--- SA muons removed by the variant relative to r120bz, by track finder (counts over all events)')
rows = []
for c in colls[1:]:
    row = {'coll': c}
    for nm, tfs in [('BMTF', [0]), ('OMTF', [1, 2]), ('EMTF', [3, 4])]:
        row[nm + ' r120bz->var'] = f"{int(((sa.coll == 'r120bz') & sa.tf.isin(tfs)).sum())}->{int(((sa.coll == c) & sa.tf.isin(tfs)).sum())}"
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
