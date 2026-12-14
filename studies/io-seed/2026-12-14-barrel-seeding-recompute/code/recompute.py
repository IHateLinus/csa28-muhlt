#!/usr/bin/env python3
"""Independent recomputation, io-seed barrel seeding, 2026-12-14.
Written from the definitions in the request only. Reads only per_muon.csv.gz.
Usage: python recompute.py <per_muon.csv.gz> <outdir>
"""
import sys, os
import numpy as np
import pandas as pd
from scipy.stats import beta

inp, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)

def cp68(k, n):
    """68% Clopper-Pearson interval (central, 16%/84% tails)."""
    if n == 0:
        return (np.nan, np.nan)
    lo = 0.0 if k == 0 else beta.ppf(0.16, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.84, k + 1, n - k)
    return (lo, hi)

def frac(mask_num, mask_den):
    n = int(mask_den.sum()); k = int((mask_num & mask_den).sum())
    lo, hi = cp68(k, n)
    return k, n, (k / n if n else np.nan), lo, hi

df = pd.read_csv(inp)
print(f"rows read: {len(df)}")
print("rows per sample (all):"); print(df['sample'].value_counts().sort_index().to_string())

# ---- checks on the raw data ----
num_cols = ['has_trk', 'trk_pt', 'trk_eta', 'in_cone', 'dr_l1tk_own', 'dr_l1tk_any',
            'tp_nl1trk', 'tp_ndt', 'tp_ncsc', 'tp_nst_dt', 'tp_nst_csc', 'dr_l1sb']
for c in num_cols:
    v = pd.to_numeric(df[c], errors='coerce')
    print(f"check {c}: NaN={int(v.isna().sum())} inf={int(np.isinf(v).sum())} "
          f"min={np.nanmin(v[np.isfinite(v)]) if np.isfinite(v).any() else 'n/a'} "
          f"max={np.nanmax(v[np.isfinite(v)]) if np.isfinite(v).any() else 'n/a'}")

d = df[df['has_trk'] == 1].copy()
print(f"\nhas_trk==1: {len(d)} of {len(df)}")
aeta = d['trk_eta'].abs()

# Region from |trk_eta|. Edges: lower edge inclusive.
d['reg'] = np.where(aeta < 0.83, 'barrel',
           np.where((aeta >= 0.83) & (aeta < 1.24), 'overlap',
           np.where((aeta >= 1.24) & (aeta <= 2.4), 'endcap', 'out')))
# pT bin from trk_pt. Lower edge inclusive.
pt = d['trk_pt']
d['ptb'] = np.select([(pt >= 2) & (pt < 3), (pt >= 3) & (pt < 5), (pt >= 5) & (pt < 10),
                      (pt >= 10) & (pt < 20), pt >= 20],
                     ['2-3', '3-5', '5-10', '10-20', '>20'], default='<2')
print("muons with |trk_eta| > 2.4 (region 'out', excluded from region tables):",
      int((d['reg'] == 'out').sum()))
print("muons with trk_pt < 2 (bin '<2', excluded from pT-bin tables):",
      int((d['ptb'] == '<2').sum()))
print("per sample, out-of-range counts:")
print(d.groupby('sample').apply(lambda g: pd.Series({
    'n': len(g), 'eta_out': int((g['reg'] == 'out').sum()), 'pt_lt2': int((g['ptb'] == '<2').sum())})).to_string())

# cross checks of in_cone against dr_l1tk_any
dr_any = pd.to_numeric(d['dr_l1tk_any'], errors='coerce')
dr_own = pd.to_numeric(d['dr_l1tk_own'], errors='coerce')
cone_from_any = (dr_any < 0.02)
print("\ncheck in_cone vs dr_l1tk_any<0.02 (crosstab):")
print(pd.crosstab(d['in_cone'], cone_from_any).to_string())
own_exists = np.isfinite(dr_own)
print("check in_cone vs own L1TkMu exists (crosstab):")
print(pd.crosstab(d['in_cone'], own_exists).to_string())
print("check own L1TkMu inside cone (dr_own<0.02) vs in_cone:")
print(pd.crosstab(d['in_cone'], own_exists & (dr_own < 0.02)).to_string())
print("check dr_l1tk_any <= dr_l1tk_own where own exists: violations =",
      int((own_exists & (dr_any > dr_own + 1e-9)).sum()))
print("check own L1TkMu exists but tp_nl1trk==0:", int((own_exists & (d['tp_nl1trk'] == 0)).sum()))
print("check region column (file) vs my region, disagreements:",
      int((d['region'].astype(str) != d['reg']).sum()) if 'region' in d else 'n/a')

reach = (d['tp_ndt'] + d['tp_ncsc']) > 0
nst = d['tp_nst_dt'] + d['tp_nst_csc']
print("check hits>0 but 0 stations:", int((reach & (nst == 0)).sum()),
      " stations>0 but 0 hits:", int((~reach & (nst > 0)).sum()))

dr_sb = pd.to_numeric(d['dr_l1sb'], errors='coerce')
quant = {
    'in_cone': d['in_cone'] == 1,
    'has_l1trk': d['tp_nl1trk'] > 0,
    'reaches_mu': reach,
    'ge2_stations': nst >= 2,
    'l1sb_dr_lt_0p1': dr_sb < 0.1,
}

# ---- 1. per sample, region, pT bin ----
rows = []
REG = ['barrel', 'overlap', 'endcap']
PTB = ['2-3', '3-5', '5-10', '10-20', '>20']
for s in sorted(d['sample'].unique()):
    for r in REG:
        for b in PTB:
            den = (d['sample'] == s) & (d['reg'] == r) & (d['ptb'] == b)
            row = {'sample': s, 'region': r, 'ptbin': b, 'n': int(den.sum())}
            for q, m in quant.items():
                k, n, f, lo, hi = frac(m, den)
                row[f'{q}_k'] = k; row[f'{q}_frac'] = f; row[f'{q}_lo68'] = lo; row[f'{q}_hi68'] = hi
            rows.append(row)
t1 = pd.DataFrame(rows)
t1.to_csv(os.path.join(outdir, 't1_fractions_sample_region_pt.csv'), index=False)
pd.set_option('display.width', 250)
print("\n=== 1. fractions per sample, region, pT bin  (k/n frac [68% CP]) ===")
for _, r in t1.iterrows():
    if r['n'] == 0:
        print(f"{r['sample']:14s} {r['region']:8s} {r['ptbin']:6s} n=0"); continue
    parts = [f"{q}={r[q+'_k']}/{r['n']}={r[q+'_frac']:.3f}[{r[q+'_lo68']:.3f},{r[q+'_hi68']:.3f}]" for q in quant]
    print(f"{r['sample']:14s} {r['region']:8s} {r['ptbin']:6s} " + "  ".join(parts))

# ---- 2. BsToMuMu barrel 2-5 GeV classes ----
sel = (d['sample'] == 'BsToMuMu') & (d['reg'] == 'barrel') & (d['trk_pt'] >= 2) & (d['trk_pt'] < 5)
g = d[sel]
n2 = len(g)
remaining = pd.Series(True, index=g.index)
classes = [
    ('in cone', g['in_cone'] == 1),
    ('own L1TkMu exists, outside cone', np.isfinite(pd.to_numeric(g['dr_l1tk_own'], errors='coerce'))),
    ('no L1 track', g['tp_nl1trk'] == 0),
    ('L1 track, no own muon-system hit', (g['tp_ndt'] + g['tp_ncsc']) == 0),
    ('reaches only 1 station', (g['tp_nst_dt'] + g['tp_nst_csc']) == 1),
    ('>=2 stations, no own L1TkMu', (g['tp_nst_dt'] + g['tp_nst_csc']) >= 2),
]
rows = []
print(f"\n=== 2. BsToMuMu barrel (|trk_eta|<0.83), 2<=trk_pt<5: n={n2} ===")
for name, m in classes:
    m = m & remaining
    k = int(m.sum()); lo, hi = cp68(k, n2)
    rows.append({'class': name, 'k': k, 'n': n2, 'frac': k / n2 if n2 else np.nan, 'lo68': lo, 'hi68': hi})
    print(f"  {name:36s} {k}/{n2} = {k/n2:.3f} [{lo:.3f},{hi:.3f}]")
    remaining = remaining & ~m
k = int(remaining.sum())
rows.append({'class': 'residual (none of the above)', 'k': k, 'n': n2, 'frac': k / n2 if n2 else np.nan,
             'lo68': cp68(k, n2)[0], 'hi68': cp68(k, n2)[1]})
print(f"  {'residual (none of the above)':36s} {k}/{n2}")
pd.DataFrame(rows).to_csv(os.path.join(outdir, 't2_bs_barrel_2to5_classes.csv'), index=False)

# ---- 3. 99th percentile of dr_l1tk_own per region ----
print("\n=== 3. 99th percentile of dr_l1tk_own, muons whose own L1TkMu exists ===")
print("  percentile: numpy linear interpolation. 68% interval: order statistics from binomial(n, 0.99)")
rows = []
from scipy.stats import binom
def p99_block(vals, label_s, r):
    v = np.sort(vals); n = len(v)
    if n == 0:
        rows.append({'sample': label_s, 'region': r, 'n': 0}); print(f"  {label_s:14s} {r:8s} n=0"); return
    p = np.percentile(v, 99)
    # distribution-free 68% interval on the 99% quantile: ranks from binomial(n,0.99)
    jl = int(binom.ppf(0.16, n, 0.99)); ju = int(binom.ppf(0.84, n, 0.99)) + 1
    lo = v[max(jl - 1, 0)]; hi = v[min(ju - 1, n - 1)]
    n_above_002 = int((v >= 0.02).sum())
    rows.append({'sample': label_s, 'region': r, 'n': n, 'p99': p, 'p99_lo68': lo, 'p99_hi68': hi,
                 'max': v[-1], 'median': np.median(v), 'n_ge_0p02': n_above_002})
    print(f"  {label_s:14s} {r:8s} n={n:5d} p99={p:.4f} [{lo:.4f},{hi:.4f}] median={np.median(v):.4f} "
          f"max={v[-1]:.4f} n(dr>=0.02)={n_above_002}")
own = pd.to_numeric(d['dr_l1tk_own'], errors='coerce')
for r in REG:
    m = (d['reg'] == r) & np.isfinite(own)
    p99_block(own[m].values, 'ALL', r)
for s in sorted(d['sample'].unique()):
    for r in REG:
        m = (d['sample'] == s) & (d['reg'] == r) & np.isfinite(own)
        p99_block(own[m].values, s, r)
pd.DataFrame(rows).to_csv(os.path.join(outdir, 't3_p99_dr_own.csv'), index=False)

# ---- 4. in-cone fraction vs |trk_eta|, trk_pt>5, >=2 stations ----
print("\n=== 4. in-cone fraction vs |trk_eta| (0.1 bins), trk_pt>5, >=2 stations ===")
base = (d['trk_pt'] > 5) & (nst >= 2)
edges = np.round(np.arange(0, 2.41, 0.1), 2)
over = base & (aeta > 2.4)
print(f"  overflow |trk_eta|>2.4 in this selection: {int(over.sum())}")
rows = []
for s in ['ALL'] + sorted(d['sample'].unique()):
    ms = base if s == 'ALL' else base & (d['sample'] == s)
    line = []
    for i in range(len(edges) - 1):
        lo_e, hi_e = edges[i], edges[i + 1]
        inb = (aeta >= lo_e) & ((aeta < hi_e) if i < len(edges) - 2 else (aeta <= hi_e))
        k, n, f, lo, hi = frac(d['in_cone'] == 1, ms & inb)
        rows.append({'sample': s, 'eta_lo': lo_e, 'eta_hi': hi_e, 'k': k, 'n': n, 'frac': f, 'lo68': lo, 'hi68': hi})
        line.append(f"{lo_e:.1f}-{hi_e:.1f}: {k}/{n}" + (f"={f:.3f}[{lo:.3f},{hi:.3f}]" if n else ""))
    print(f"  {s}:")
    for x in line:
        print("     " + x)
pd.DataFrame(rows).to_csv(os.path.join(outdir, 't4_incone_vs_eta.csv'), index=False)
print("\ndone")
