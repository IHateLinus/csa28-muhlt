"""Study B analysis (22 Dec 2026): side R (release muons in PF) against side M (muhltGlobalMuons in PF), same events. NOT CHECKED.
usage: ana_studyB.py <table dir> > out/studyB_result.txt     Tables from ext_studyB.py, <sample>_<side>_<kind>.csv.
Samples: zmm_*, tt_* (RelVals pre5 D128 PU200), qcd50_*, qcd80_* (QCD MuEnrichedPt5 Fall26 PU200, made with CMSSW_20_0_0_patch2, MD-1).
Both sides: fixed L1 (HM_FIXL1=1, MD-4), demo-dev hltmenu-muhltA. Only the PF muon input differs (and the muon paths, which do not feed these objects).
Definitions in STUDY_B_DESIGN.md and ext_studyB.py. Fractions with 68% Clopper-Pearson intervals. Response correction per side and per bin from
even events (median reco / gen), resolution on odd events = half the 16-84% width of corrected reco / gen over its median. M / R ratio of
resolutions with a paired bootstrap over odd events (200 resamples, 16-84% band); a bin is 'M better' or 'M worse' only when the band excludes 1
(a 1-sigma criterion). Bins with fewer than 20 odd objects are shown as counts only."""
import sys, glob, os, csv, collections
import numpy as np
from scipy.stats import beta
D = sys.argv[1]; rng = np.random.default_rng(12345)
def cp(k, n):
    if not n: return '-'
    lo = beta.ppf(0.16, k, n - k + 1) if k > 0 else 0.; hi = beta.ppf(0.84, k + 1, n - k) if k < n else 1.
    return f'{100 * k / n:.1f}% [{100 * lo:.1f}, {100 * hi:.1f}]'
def read(kind, side):
    R = collections.defaultdict(list)
    for f in sorted(glob.glob(f'{D}/*_{side}_{kind}.csv')):
        s = os.path.basename(f).split('_')[0]
        R[s] += list(csv.DictReader(open(f)))
    return R
def group(s): return {'zmm': 'ZMM', 'tt': 'TTbar', 'qcd50': 'QCD MuEnr 50-80 (Fall26, 20_0_0_patch2)', 'qcd80': 'QCD MuEnr 80-120 (Fall26, 20_0_0_patch2)'}[s]
SAMPLES = ['zmm', 'tt', 'qcd50', 'qcd80']

print('# Study B, PF on our muons (M) against the release (R), same events. NOT CHECKED.')
ev = {s: len(read('met', 'R')[s]) for s in SAMPLES}
print('Events per sample:', ', '.join(f'{group(s)} {ev[s]}' for s in SAMPLES))

# 1. PF muons
print('\n## 1. Generator muons (pT > 3, |eta| < 2.4) found as PF muons (dR < 0.01)')
print('PF muon = a PF muon within dR 0.01. Nearest = the nearest charged PF candidate within 0.01 is a muon (the blind check definition). Double = a PF muon and a PF charged hadron both within 0.01.')
print('| sample | muons | pT GeV | N | PF muon R | PF muon M | nearest is muon R | nearest is muon M | double R | double M | both | R only | M only | charged hadron R | charged hadron M |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
MR, MM = read('muons', 'R'), read('muons', 'M')
for s in SAMPLES:
    for pr, pn in ((1, 'prompt'), (0, 'not prompt')):
        for lo, hi in ((3, 10), (10, 20), (20, 1e9)):
            r = [x for x in MR[s] if int(x['prompt']) == pr and lo <= float(x['pt']) < hi]
            m = [x for x in MM[s] if int(x['prompt']) == pr and lo <= float(x['pt']) < hi]
            assert len(r) == len(m), (s, pr, lo)
            n = len(r)
            if not n: continue
            a = np.array([int(x['pf_mu']) for x in r]); b = np.array([int(x['pf_mu']) for x in m])
            ca = sum(int(x['pf_ch']) for x in r); cb = sum(int(x['pf_ch']) for x in m)
            na = sum(int(x['nearest_id']) == 3 for x in r); nb = sum(int(x['nearest_id']) == 3 for x in m)
            da = sum(int(x['pf_mu']) and int(x['pf_ch']) for x in r); db = sum(int(x['pf_mu']) and int(x['pf_ch']) for x in m)
            print(f'| {group(s)} | {pn} | {lo}-{hi if hi < 1e8 else "inf"} | {n} | {cp(a.sum(), n)} | {cp(b.sum(), n)} | {cp(na, n)} | {cp(nb, n)} | {da} | {db} | {(a & b).sum()} | {(a & ~b.astype(bool)).sum()} | {(b & ~a.astype(bool)).sum()} | {ca} | {cb} |')

# helper for response / resolution
def resol(gen, reco, even):
    ok = reco > 0
    if (ok & even).sum() < 20 or (ok & ~even).sum() < 20: return None
    k = np.median(reco[ok & even] / gen[ok & even]); x = reco[ok & ~even] / k / gen[ok & ~even]
    q16, q50, q84 = np.percentile(x, [16, 50, 84]); return k, q50, (q84 - q16) / 2 / q50
def boot(gen, rr, rm, even, keys):
    o = ~even; u = np.unique(keys[o]); idx = {k: np.where(keys == k)[0] for k in u}; out = []
    kR = np.median(rr[(rr > 0) & even] / gen[(rr > 0) & even]); kM = np.median(rm[(rm > 0) & even] / gen[(rm > 0) & even])
    for _ in range(200):
        sel = np.concatenate([idx[k] for k in rng.choice(u, len(u))])
        a = rr[sel]; b = rm[sel]; g = gen[sel]; w = (a > 0) & (b > 0)
        xa = a[w] / kR / g[w]; xb = b[w] / kM / g[w]
        ra = np.subtract(*np.percentile(xa, [84, 16])) / 2 / np.median(xa); rb = np.subtract(*np.percentile(xb, [84, 16])) / 2 / np.median(xb)
        out.append(rb / ra)
    return np.percentile(out, [16, 50, 84])

# 2. Jets
print('\n## 2. AK4 PUPPI jets (menu JEC) against generator jets, corrected per side to the generator scale on even events, odd events shown')
print('| sample | jets | gen pT GeV | gen abs(eta) | N odd | matched R | matched M | median R | median M | resolution R | resolution M | M/R [16, 84] | call |')
print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
JR, JM = read('jets', 'R'), read('jets', 'M')
for s in SAMPLES:
    for hm, hn in ((1, 'with a gen muon'), (0, 'without')):
        for elo, ehi in ((0, 1.5), (1.5, 3.0), (3.0, 4.7)):
            for lo, hi in ((30, 50), (50, 100), (100, 1e9)):
                r = [x for x in JR[s] if int(x['has_mu']) == hm and elo <= abs(float(x['gen_eta'])) < ehi and lo <= float(x['gen_pt']) < hi]
                m = [x for x in JM[s] if int(x['has_mu']) == hm and elo <= abs(float(x['gen_eta'])) < ehi and lo <= float(x['gen_pt']) < hi]
                assert len(r) == len(m)
                if not r: continue
                g = np.array([float(x['gen_pt']) for x in r]); a = np.array([float(x['reco_pt']) for x in r]); b = np.array([float(x['reco_pt']) for x in m])
                even = np.array([int(x['event']) % 2 == 0 for x in r]); keys = np.array([s + x['event'] for x in r])
                no = (~even).sum(); ma = ((a > 0) & ~even).sum(); mb = ((b > 0) & ~even).sum()
                ra, rb = resol(g, a, even), resol(g, b, even)
                lab = f'| {group(s)} | {hn} | {lo}-{hi if hi < 1e8 else "inf"} | {elo}-{ehi} | {no} | {cp(ma, no)} | {cp(mb, no)} |'
                if ra is None or rb is None: print(lab + ' counts only | | | | | |'); continue
                bb = boot(g, a, b, even, keys); call = 'M better' if bb[2] < 1 else ('M worse' if bb[0] > 1 else 'no difference')
                print(lab + f' {ra[1]:.3f} | {rb[1]:.3f} | {ra[2]:.3f} | {rb[2]:.3f} | {bb[1]:.3f} [{bb[0]:.3f}, {bb[2]:.3f}] | {call} |')

# 3. MET
print('\n## 3. PUPPI MET Type 1 against generator MET. Parallel response corrected per side on even events; odd events shown.')
print('Resolution of a component = half the 16-84% width of (reco - gen) along and across the generator MET direction, in GeV.')
print('| sample | gen MET GeV | N odd | response R | response M | parallel width R | parallel width M | perpendicular width R | perpendicular width M | perp M/R [16, 84] | call |')
print('|---|---|---|---|---|---|---|---|---|---|---|')
ER, EM = read('met', 'R'), read('met', 'M')
def comps(rows, k=None):
    g = np.array([float(x['gen_met']) for x in rows]); gp = np.array([float(x['gen_phi']) for x in rows])
    m = np.array([float(x['met']) for x in rows]); mp = np.array([float(x['met_phi']) for x in rows])
    par = m * np.cos(mp - gp); perp = m * np.sin(mp - gp); return g, par, perp
for s in SAMPLES:
    for lo, hi in ((0, 20), (20, 50), (50, 100), (100, 1e9)):
        r = [x for x in ER[s] if lo <= float(x['gen_met']) < hi]; m = [x for x in EM[s] if lo <= float(x['gen_met']) < hi]
        if not r: continue
        even = np.array([int(x['event']) % 2 == 0 for x in r]); g, pa, qa = comps(r); _, pb, qb = comps(m)
        lab = f'| {group(s)} | {lo}-{hi if hi < 1e8 else "inf"} | {(~even).sum()} |'
        if (~even).sum() < 20 or even.sum() < 20: print(lab + ' counts only | | | | | | | |'); continue
        if lo >= 20:
            ka = np.median(pa[even] / g[even]); kb = np.median(pb[even] / g[even])
        else:
            ka = kb = 1.   # no response correction where generator MET is near 0
        o = ~even; w = lambda x: np.subtract(*np.percentile(x, [84, 16])) / 2
        ra, rb = np.median(pa[o] / ka / np.maximum(g[o], 1e-3)) if lo >= 20 else float('nan'), np.median(pb[o] / kb / np.maximum(g[o], 1e-3)) if lo >= 20 else float('nan')
        keys = np.array([s + x['event'] for x in r]); u = np.unique(keys[o]); idx = {k: np.where(keys == k)[0] for k in u}; bs = []
        for _ in range(200):
            sel = np.concatenate([idx[k] for k in rng.choice(u, len(u))]); bs.append(w(qb[sel]) / w(qa[sel]))
        bb = np.percentile(bs, [16, 50, 84]); call = 'M better' if bb[2] < 1 else ('M worse' if bb[0] > 1 else 'no difference')
        print(lab + f' {ra:.3f} | {rb:.3f} | {w(pa[o] / ka - g[o]):.1f} | {w(pb[o] / kb - g[o]):.1f} | {w(qa[o]):.1f} | {w(qb[o]):.1f} | {bb[1]:.3f} [{bb[0]:.3f}, {bb[2]:.3f}] | {call} |')

# 4. Taus
print('\n## 4. Generator hadronic taus (visible pT > 15) found as HPS taus (dR < 0.2), all HPS and DeepTau loose selected')
print('| sample | visible pT GeV | N | HPS R | HPS M | selected R | selected M |')
print('|---|---|---|---|---|---|---|')
TR, TM = read('taus', 'R'), read('taus', 'M')
for s in SAMPLES:
    for lo, hi in ((15, 30), (30, 1e9)):
        r = [x for x in TR[s] if lo <= float(x['vis_pt']) < hi and abs(float(x['vis_eta'])) < 2.1]; m = [x for x in TM[s] if lo <= float(x['vis_pt']) < hi and abs(float(x['vis_eta'])) < 2.1]
        if not r: continue
        n = len(r); f = lambda L, c: sum(float(x[c]) > 0 for x in L)
        print(f'| {group(s)} | {lo}-{hi if hi < 1e8 else "inf"} | {n} | {cp(f(r, "hps_pt"), n)} | {cp(f(m, "hps_pt"), n)} | {cp(f(r, "sel_pt"), n)} | {cp(f(m, "sel_pt"), n)} |')
print('\nGenerator muons (pT > 3, |eta| < 2.4) with a DeepTau-loose HPS tau within dR < 0.1 (muons faking taus)')
print('| sample | muons | N | R | M |')
print('|---|---|---|---|---|')
FR, FM = read('taufake', 'R'), read('taufake', 'M')
for s in SAMPLES:
    for pr, pn in ((1, 'prompt'), (0, 'not prompt')):
        r = [x for x in FR[s] if int(x['prompt']) == pr]; m = [x for x in FM[s] if int(x['prompt']) == pr]
        if r: print(f'| {group(s)} | {pn} | {len(r)} | {sum(int(x["sel_tau"]) for x in r)} | {sum(int(x["sel_tau"]) for x in m)} |')

# 5. Paths
print('\n## 5. Path decisions, same events (signal-like samples: pass counts only, no rate claim)')
print('| sample | path | events | R | M | both | R only | M only |')
print('|---|---|---|---|---|---|---|---|')
PR, PM = read('paths', 'R'), read('paths', 'M')
for s in SAMPLES:
    a = {(x['event'], x['path']): int(x['accept']) for x in PR[s]}; b = {(x['event'], x['path']): int(x['accept']) for x in PM[s]}
    for p in sorted({k[1] for k in a}):
        ka = [k for k in a if k[1] == p]; ra = sum(a[k] for k in ka); rb = sum(b.get(k, 0) for k in ka); both = sum(a[k] and b.get(k, 0) for k in ka)
        if ra or rb: print(f'| {group(s)} | {p} | {len(ka)} | {ra} | {rb} | {both} | {ra - both} | {rb - both} |')
