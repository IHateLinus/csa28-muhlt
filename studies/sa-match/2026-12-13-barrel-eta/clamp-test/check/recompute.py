#!/usr/bin/env python3
"""Independent recomputation, A (released_*) vs B (clamped_*), from the raw CSV dumps and the probe ntuples.
Written from the definitions only. Does not use any code or numbers of the study."""
import sys, os
import numpy as np, pandas as pd, uproot, awkward as ak

D = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-barrel-eta/clamp-test')
OUT = os.path.join(D, 'check')
PROBES = ['/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root',
          '/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root']
KEY = ['run', 'lumi', 'evt']
BINS = [(0.0, 0.8), (0.8, 0.9), (0.9, 1.0), (1.0, 1.3)]
DPHI = 0.05

def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi

# ---------------- truth ----------------
rows = []
for f in PROBES:
    t = uproot.open(f)['probe/t']
    a = t.arrays(['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy',
                  'tp_dt1_phi', 'tp_dt2_phi'])
    for i in range(len(a)):
        for j in range(len(a.tp_pt[i])):
            rows.append(dict(run=int(a.run[i]), lumi=int(a.lumi[i]), evt=int(a.evt[i]), j=j,
                             pt=float(a.tp_pt[i][j]), eta=float(a.tp_eta[i][j]), phi=float(a.tp_phi[i][j]),
                             r=float(np.hypot(a.tp_vx[i][j], a.tp_vy[i][j])),
                             dt1=float(a.tp_dt1_phi[i][j]), dt2=float(a.tp_dt2_phi[i][j]),
                             src=os.path.basename(f)))
tp = pd.DataFrame(rows)
nev = tp[KEY].drop_duplicates()
print(f'truth: events in probes = {len(nev)}, unique (run,lumi,evt) = {len(nev)} of {tp.groupby("src")[KEY].apply(lambda x: len(x.drop_duplicates())).to_dict()}')
print(f'truth: all tp entries = {len(tp)}')
sel = tp[(tp.r < 1.0) & (tp.pt > 2.0)].copy()
print(f'truth: prompt (r<1cm) & pt>2 = {len(sel)}')
sel['aeta'] = sel.eta.abs()
sel['hasdt'] = (sel.dt1 > -10) | (sel.dt2 > -10)
for lo, hi in BINS:
    m = (sel.aeta >= lo) & (sel.aeta < hi)
    print(f'truth |eta| [{lo},{hi}): N={m.sum()}  with DT1 or DT2 simhit phi = {(m & sel.hasdt).sum()}')
print(f'truth |eta|>=1.3: N={(sel.aeta>=1.3).sum()}, with DT phi = {((sel.aeta>=1.3)&sel.hasdt).sum()}')

def load_sa(name):
    s = pd.read_csv(os.path.join(D, f'{name}_sa.csv'))
    return s

def associate(sa):
    """For each truth muon, nearest SA (min over DT1/DT2 |dphi|) with |dphi|<0.05. Returns truth table + matched SA."""
    out = []
    g = {k: v for k, v in sa.groupby(KEY)}
    for _, mu in sel.iterrows():
        k = (mu.run, mu.lumi, mu.evt)
        best = None
        if k in g:
            cand = g[k]
            ds = []
            for ref in (mu.dt1, mu.dt2):
                if ref > -10:  # -999 = no sim hit at that station
                    ds.append(np.abs(dphi(cand.phi.values, ref)))
            if ds:
                d = np.min(np.vstack(ds), axis=0)
                i = int(np.argmin(d))
                if d[i] < DPHI:
                    best = (cand.iloc[i], d[i])
        rec = dict(run=mu.run, lumi=mu.lumi, evt=mu.evt, j=mu.j, teta=mu.eta, aeta=mu.aeta, tphi=mu.phi)
        if best is not None:
            c, d = best
            rec.update(matched=True, sa_idx=int(c.idx), sa_eta=float(c.eta), sa_phi=float(c.phi),
                       sa_pt=float(c.pt), sa_hweta=int(c.hwEta), dphi=float(d))
        else:
            rec.update(matched=False)
        out.append(rec)
    return pd.DataFrame(out)

res = {}
for lab, name in (('A', 'released'), ('B', 'clamped')):
    sa = load_sa(name)
    bp = sa[(sa.coll == 'sa_prompt_KTHETA') & (sa.tf == 0)]
    r = associate(bp)
    # double use check: same SA associated to >1 truth muon
    m = r[r.matched]
    dup = m.duplicated(KEY + ['sa_idx'], keep=False).sum()
    print(f'\n=== {lab} ({name}) barrel prompt SA (coll sa_prompt_KTHETA, tf==0): {len(bp)} SA in {len(bp[KEY].drop_duplicates())} events; '
          f'associated truth muons {len(m)}; SA used by >1 truth muon: {dup}')
    print(f'{"bin":>10} {"Ntruth":>6} {"Nassoc":>6} {"oppSign":>7} {"|deta|<0.5":>10} {"median|deta|":>12}')
    for lo, hi in BINS + [(1.3, 9.9)]:
        tb = r[(r.aeta >= lo) & (r.aeta < hi)]
        mb = tb[tb.matched]
        de = (mb.sa_eta - mb.teta).abs()
        opp = (np.sign(mb.sa_eta) * np.sign(mb.teta) < 0).sum()
        med = f'{np.median(de):.4f}' if len(de) else 'n/a'
        print(f'{lo:4.1f}-{hi:<4.1f} {len(tb):6d} {len(mb):6d} {opp:7d} {(de<0.5).sum():10d} {med:>12}')
    r.to_csv(os.path.join(OUT, f'assoc_{lab}.csv'), index=False)
    res[lab] = r

# ---------------- pairing per truth muon ----------------
A, B = res['A'], res['B']
pm = A.merge(B, on=KEY + ['j', 'teta', 'aeta', 'tphi'], suffixes=('_A', '_B'))
assert len(pm) == len(A) == len(B)
print('\n=== pairing per truth muon (prompt, pt>2, all |eta|), by truth |eta| bin')
print(f'{"bin":>10} {"inA":>5} {"inB":>5} {"both":>5} {"Aonly":>5} {"Bonly":>5}')
for lo, hi in BINS + [(1.3, 9.9), (0.0, 9.9)]:
    b = pm[(pm.aeta >= lo) & (pm.aeta < hi)]
    print(f'{lo:4.1f}-{hi:<4.1f} {b.matched_A.sum():5d} {b.matched_B.sum():5d} {(b.matched_A & b.matched_B).sum():5d} '
          f'{(b.matched_A & ~b.matched_B).sum():5d} {(~b.matched_A & b.matched_B).sum():5d}')
ao = pm[pm.matched_A & ~pm.matched_B]
print('A-only truth muons (run lumi evt j truth_eta  A: sa_eta dphi):')
for _, x in ao.sort_values('aeta').iterrows():
    print(f'  {x.run} {x.lumi} {x.evt} {x.j} teta={x.teta:+.4f}  A_sa_eta={x.sa_eta_A:+.4f} dphi={x.dphi_A:.4f}')
bo = pm[~pm.matched_A & pm.matched_B]
print('B-only truth muons:')
for _, x in bo.iterrows():
    print(f'  {x.run} {x.lumi} {x.evt} {x.j} teta={x.teta:+.4f}  B_sa_eta={x.sa_eta_B:+.4f}')
both = pm[pm.matched_A & pm.matched_B]
same = (both.sa_eta_A == both.sa_eta_B) & (both.sa_phi_A == both.sa_phi_B) & (both.sa_pt_A == both.sa_pt_B)
print(f'both-associated: {len(both)}, identical SA (eta,phi,pt) in A and B: {same.sum()}, differ: {(~same).sum()}')
print(f'{"bin":>10} {"both":>5} {"same":>5} {"diffEta":>7}')
for lo, hi in BINS + [(1.3, 9.9)]:
    b = both[(both.aeta >= lo) & (both.aeta < hi)]
    s = same[b.index]
    print(f'{lo:4.1f}-{hi:<4.1f} {len(b):5d} {s.sum():5d} {(b.sa_eta_A != b.sa_eta_B).sum():7d}')
pm.to_csv(os.path.join(OUT, 'paired.csv'), index=False)

# ---------------- stubs ----------------
print('\n=== stubs')
sA = pd.read_csv(os.path.join(D, 'released_stubs.csv'))
sB = pd.read_csv(os.path.join(D, 'clamped_stubs.csv'))
print('collections A:', sA.coll.value_counts().to_dict())
print('collections B:', sB.coll.value_counts().to_dict())
assert list(sA.columns) == list(sB.columns)
k = KEY + ['coll', 'idx']
mg = sA.merge(sB, on=k, how='outer', suffixes=('_A', '_B'), indicator=True)
print('row presence:', mg._merge.value_counts().to_dict())
cols = [c for c in sA.columns if c not in k]
both_rows = mg[mg._merge == 'both']
for coll in sorted(both_rows.coll.unique()):
    x = both_rows[both_rows.coll == coll]
    anydiff = np.zeros(len(x), bool)
    per = {}
    for c in cols:
        d = (x[c + '_A'] != x[c + '_B']).values
        per[c] = int(d.sum())
        anydiff |= d
    print(f'{coll}: rows {len(x)}, rows differing in any column {anydiff.sum()}, per column (non-zero): '
          f'{ {c: n for c, n in per.items() if n} }')
    if anydiff.sum():
        dd = x[anydiff]
        print(f'   differing rows by depth (station): {dd.depth_A.value_counts().sort_index().to_dict()}, '
              f'by etaRegion: {dd.etaRegion_A.value_counts().sort_index().to_dict()}, '
              f'events affected: {len(dd[KEY].drop_duplicates())}')
        print('   first 8 differing rows:')
        show = KEY + ['idx', 'depth_A', 'etaRegion_A'] + [c + s for c in cols if per[c] for s in ('_A', '_B')]
        print(dd[show].head(8).to_string(index=False))

# ---------------- SA totals ----------------
print('\n=== SA totals per collection and tf (A, B, A-B), and events differing')
saA, saB = load_sa('released'), load_sa('clamped')
cA = saA.groupby(['coll', 'tf']).size().rename('A')
cB = saB.groupby(['coll', 'tf']).size().rename('B')
ct = pd.concat([cA, cB], axis=1).fillna(0).astype(int)
ct['A-B'] = ct.A - ct.B
print(ct.to_string())
allev = pd.concat([saA[KEY], saB[KEY], sel[KEY]]).drop_duplicates()
def evdiff(sub):
    """Events where the per-event sorted list of (pt,eta,phi,hwPt,hwEta,hwPhi,tf) differs between A and B."""
    fa = sub(saA); fb = sub(saB)
    def sig(df):
        return {kk: tuple(sorted(map(tuple, g[['pt', 'eta', 'phi', 'hwPt', 'hwEta', 'hwPhi', 'tf']].values.tolist())))
                for kk, g in df.groupby(KEY)}
    ga, gb = sig(fa), sig(fb)
    keys = set(ga) | set(gb)
    nd = sum(1 for kk in keys if ga.get(kk, ()) != gb.get(kk, ()))
    return len(fa), len(fb), nd
groups = {
    'barrel prompt  (sa_prompt_KTHETA, tf==0)': lambda s: s[(s.coll == 'sa_prompt_KTHETA') & (s.tf == 0)],
    'barrel displaced (sa_displaced_KTHETA, tf==0)': lambda s: s[(s.coll == 'sa_displaced_KTHETA') & (s.tf == 0)],
    'forward prompt (sa_prompt_KTHETA, tf in 1-4)': lambda s: s[(s.coll == 'sa_prompt_KTHETA') & s.tf.isin([1, 2, 3, 4])],
    'forward displaced (sa_displaced_KTHETA, tf in 1-4)': lambda s: s[(s.coll == 'sa_displaced_KTHETA') & s.tf.isin([1, 2, 3, 4])],
    'kmtf_prompt_KTHETA': lambda s: s[s.coll == 'kmtf_prompt_KTHETA'],
    'kmtf_displaced_KTHETA': lambda s: s[s.coll == 'kmtf_displaced_KTHETA'],
    'fwd_prompt_KTHETA': lambda s: s[s.coll == 'fwd_prompt_KTHETA'],
    'fwd_displaced_KTHETA': lambda s: s[s.coll == 'fwd_displaced_KTHETA'],
    'sa_prompt_HLT (all tf)': lambda s: s[s.coll == 'sa_prompt_HLT'],
    'sa_displaced_HLT (all tf)': lambda s: s[s.coll == 'sa_displaced_HLT'],
}
print(f'{"group":52s} {"N_A":>5} {"N_B":>5} {"events differing":>16}')
for n, f in groups.items():
    a_, b_, nd = evdiff(f)
    print(f'{n:52s} {a_:5d} {b_:5d} {nd:16d}')
print(f'events with any SA row in A or B: {len(pd.concat([saA[KEY], saB[KEY]]).drop_duplicates())}; truth events: {len(nev)}')
# is sa_prompt_KTHETA tf0 the same objects as kmtf_prompt_KTHETA?
for lab, s in (('A', saA), ('B', saB)):
    x = s[(s.coll == 'sa_prompt_KTHETA') & (s.tf == 0)][KEY + ['pt', 'eta', 'phi']].round(5)
    y = s[s.coll == 'kmtf_prompt_KTHETA'][KEY + ['pt', 'eta', 'phi']].round(5)
    mm = x.merge(y, how='outer', indicator=True)._merge.value_counts().to_dict()
    print(f'{lab}: sa_prompt_KTHETA tf0 vs kmtf_prompt_KTHETA (run,lumi,evt,pt,eta,phi rounded 1e-5): {mm}')
