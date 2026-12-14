#!/usr/bin/env python3
"""muhlt io-seed v1 (14 Dec 2026). Inside-out path B: L1 seeds against the truth muon's own HLT general track.

Question: per prompt truth muon, is there an L1 seed of each kind truth-matched to it, and where does the muon's own
general track lie relative to that seed. Measurement only, no window is chosen here.

Seeds, each kind separately:
  (a) L1 tracker muons l1tk_*. Truth: l1tk_tp == truth index (L1 track truth link, written by the ntuple).
      If more than one l1tk points to the same truth muon, the one nearest in dR to the truth muon at the vertex is used
      (choice), and the multiplicity is stored.
  (b) L1 standalone muons from the GMT bypass list l1sb_*, prompt list only (l1sb_kind == 0, choice: kind 1 is the
      displaced list). Truth: the rule of code/analysis/sa_match.py step 4 (A. Yagil 13 Dec 09:38 PT), copied below in
      sa_truth_dr(): dR(SA, truth at the SA reference station) < 0.1 with deta = eta(SA) - eta(truth at the vertex),
      dphi = phi(SA) - phi(truth sim-hit position at the station); stations bmtf DT st1 (DT st2 if no DT st1 hits),
      omtf min over DT st1, DT st2, CSC st1, CSC st2, emtf CSC st2; nearest SA per truth muon; SA with pt <= 0 skipped.
Denominator: truth muons tp_pt > 2, |tp_eta| < 2.4, sqrt(tp_vx^2 + tp_vy^2) < 1 cm. Regions by truth |eta|:
  barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4.
Own track: tp_trk (best-quality hit association of the ntuple), index into trk_.
Distances:
  (a) at the origin: deta = l1tk_eta - trk_eta, dphi = l1tk_phi - trk_phi (both directions at the vertex).
  (b) at the outer tracker surface (OTS, cylinder r 110 cm closed by |z| = 270 cm): deta = l1sb_eta - trk_ots_eta,
      dphi = l1sb_phi - trk_ots_phi. The SA has no position at the OTS in the ntuple: its eta is vertex-like and its phi
      is defined at the muon station (bmtf MB1, see ntuple header), so this compares the SA as stored with the track at
      the OTS. Labelled on the plots.
  (b-mu) diagnostic: SA against the track at the SA's muon surface, as in sa_match.py step 5 (bmtf MB1, omtf and emtf
      ME2), deta = l1sb_eta - trk_eta (vertex), dphi = l1sb_phi - trk_<surf>_phi. Tracks are only propagated there when
      pT > 2 and within |deta| < 0.5 of a prompt SA or truth muon (ntuple preselection).
Window scan: circular dR < w in the same coordinates as the distance; fraction of seeds whose own track is inside, and
  mean number of general tracks with trk_pt > 2 GeV inside (own track included), per seed.
Fakes: seeds truth-matched to no truth muon stored in the ntuple (signal muons with pT >= 0.5 GeV), per event.

usage: io_seed.py <probe.root> <outdir> <label>
"""
import sys, os, csv, math
import numpy as np
import awkward as ak
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TP_PT_MIN, TP_ETA_MAX, TP_R_MAX = 2.0, 2.4, 1.0
TRK_PT_MIN = 2.0                       # general tracks counted in the window scan
REG_EDGES = (0.83, 1.24)
REGIONS = ['barrel', 'overlap', 'endcap']
PT_BINS = [(0, 2), (2, 5), (5, 10), (10, 20), (20, 50), (50, 1e9)]   # track pT; 0-2 kept so nothing is dropped
PT_LABEL = ['<2', '2-5', '5-10', '10-20', '20-50', '>50']
COLORS = ['#7f7f7f', '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
WGRID = [0.002, 0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.7, 1.0]
# copied from code/analysis/sa_match.py (13 Dec 2026)
SA_TRUTH_DR = 0.1
REF_OF_TF = {0: ['dt1'], 1: ['dt1', 'dt2', 'csc1', 'csc2'], 2: ['dt1', 'dt2', 'csc1', 'csc2'], 3: ['csc2'], 4: ['csc2']}
SURF_OF_TF = {0: 'mb1', 1: 'me2', 2: 'me2', 3: 'me2', 4: 'me2'}
TF_NAME = {0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'}

BR = (['tp_pt', 'tp_eta', 'tp_phi', 'tp_q', 'tp_vx', 'tp_vy', 'tp_trk', 'tp_ots_eta', 'tp_ots_phi']
      + [f'tp_{s}_{c}' for s in ('dt1', 'dt2', 'csc1', 'csc2') for c in ('eta', 'phi')]
      + ['trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_tp', 'trk_ots_eta', 'trk_ots_phi',
         'trk_mb1_eta', 'trk_mb1_phi', 'trk_me2_eta', 'trk_me2_phi']
      + ['l1tk_pt', 'l1tk_eta', 'l1tk_phi', 'l1tk_q', 'l1tk_tp', 'l1tk_tp_pdg']
      + ['l1sb_pt', 'l1sb_eta', 'l1sb_phi', 'l1sb_q', 'l1sb_kind', 'l1sb_tf', 'run', 'lumi', 'evt'])


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def region(aeta):
    return 0 if aeta < REG_EDGES[0] else (1 if aeta < REG_EDGES[1] else 2)


def ptbin(pt):
    for i, (lo, hi) in enumerate(PT_BINS):
        if lo <= pt < hi:
            return i
    return -1


def sa_truth_dr(e, t, j):
    """sa_match.py step 4 rule: smallest dR of SA j to truth muon t over the SA's reference stations (inf if none)."""
    stations = REF_OF_TF[int(e['l1sb_tf'][j])]
    if stations == ['dt1'] and e['tp_dt1_eta'][t] < -900:
        stations = ['dt2']
    dmin = np.inf
    for st in stations:
        if e[f'tp_{st}_eta'][t] > -900:
            dmin = min(dmin, float(np.hypot(e['l1sb_eta'][j] - e['tp_eta'][t], dphi(e['l1sb_phi'][j], e[f'tp_{st}_phi'][t]))))
    return dmin


def cp(k, n, cl=0.6827):
    """Clopper-Pearson interval."""
    from scipy.stats import beta
    if n == 0:
        return (np.nan, np.nan)
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else beta.ppf(a, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k)
    return (lo, hi)


def main(fn, outdir, label):
    os.makedirs(outdir, exist_ok=True)
    A = uproot.open(fn)['probe/t'].arrays(BR, library='np')
    nev = len(A['tp_pt'])
    muons, seeds = [], []
    for ie in range(nev):
        e = {k: np.asarray(A[k][ie]) for k in BR}
        ntp = len(e['tp_pt'])
        tpt, teta, tphi = e['trk_pt'], e['trk_eta'], e['trk_phi']
        sel2 = tpt > TRK_PT_MIN
        ots_ok = e['trk_ots_eta'] > -900
        # (b) SA truth: per SA, nearest truth muon by the rule (any stored truth muon), and per truth muon nearest SA
        sb_idx = np.where((e['l1sb_kind'] == 0) & (e['l1sb_pt'] > 0))[0]
        sb_dr = np.full((ntp, len(sb_idx)), np.inf)
        for t in range(ntp):
            for jj, j in enumerate(sb_idx):
                sb_dr[t, jj] = sa_truth_dr(e, t, j)
        # muons
        for t in range(ntp):
            pt, eta = float(e['tp_pt'][t]), float(e['tp_eta'][t])
            r = float(np.hypot(e['tp_vx'][t], e['tp_vy'][t]))
            if not (pt > TP_PT_MIN and abs(eta) < TP_ETA_MAX and r < TP_R_MAX):
                continue
            it = int(e['tp_trk'][t])
            row = dict(event=ie, run=int(e['run']), lumi=int(e['lumi']), evt=int(e['evt']), tp=t, tp_pt=pt, tp_eta=eta,
                       tp_phi=float(e['tp_phi'][t]), tp_q=int(e['tp_q'][t]), tp_r=r, region=REGIONS[region(abs(eta))],
                       trk=it, trk_pt=float(tpt[it]) if it >= 0 else np.nan,
                       trk_eta=float(teta[it]) if it >= 0 else np.nan, trk_phi=float(tphi[it]) if it >= 0 else np.nan,
                       trk_ots_eta=float(e['trk_ots_eta'][it]) if it >= 0 else np.nan,
                       trk_ots_phi=float(e['trk_ots_phi'][it]) if it >= 0 else np.nan)
            # (a)
            ja = np.where(e['l1tk_tp'] == t)[0]
            row['a_n'] = len(ja)
            row['a_seed'] = -1
            for c in ('pt', 'eta', 'phi', 'deta', 'dphi', 'dr'):
                row[f'a_{c}'] = np.nan
            if len(ja):
                d = np.hypot(e['l1tk_eta'][ja] - eta, dphi(e['l1tk_phi'][ja], e['tp_phi'][t]))
                j = int(ja[np.argmin(d)])
                row['a_seed'] = j
                row['a_pt'], row['a_eta'], row['a_phi'] = float(e['l1tk_pt'][j]), float(e['l1tk_eta'][j]), float(e['l1tk_phi'][j])
                if it >= 0:
                    row['a_deta'] = float(e['l1tk_eta'][j] - teta[it])
                    row['a_dphi'] = float(dphi(e['l1tk_phi'][j], tphi[it]))
                    row['a_dr'] = float(np.hypot(row['a_deta'], row['a_dphi']))
            # (b)
            ok = np.where(sb_dr[t] < SA_TRUTH_DR)[0] if len(sb_idx) else np.array([], int)
            row['b_n'] = len(ok)
            row['b_seed'] = -1
            for c in ('pt', 'eta', 'phi', 'tf', 'truth_dr', 'deta_ots', 'dphi_ots', 'dr_ots', 'deta_mu', 'dphi_mu', 'dr_mu'):
                row[f'b_{c}'] = np.nan
            if len(ok):
                jj = int(ok[np.argmin(sb_dr[t][ok])])
                j = int(sb_idx[jj])
                row['b_seed'] = j
                row['b_pt'], row['b_eta'], row['b_phi'] = float(e['l1sb_pt'][j]), float(e['l1sb_eta'][j]), float(e['l1sb_phi'][j])
                row['b_tf'] = int(e['l1sb_tf'][j])
                row['b_truth_dr'] = float(sb_dr[t][jj])
                if it >= 0 and ots_ok[it]:
                    row['b_deta_ots'] = float(e['l1sb_eta'][j] - e['trk_ots_eta'][it])
                    row['b_dphi_ots'] = float(dphi(e['l1sb_phi'][j], e['trk_ots_phi'][it]))
                    row['b_dr_ots'] = float(np.hypot(row['b_deta_ots'], row['b_dphi_ots']))
                sf = SURF_OF_TF[row['b_tf']]
                if it >= 0 and e[f'trk_{sf}_eta'][it] > -900:
                    row['b_deta_mu'] = float(e['l1sb_eta'][j] - teta[it])
                    row['b_dphi_mu'] = float(dphi(e['l1sb_phi'][j], e[f'trk_{sf}_phi'][it]))
                    row['b_dr_mu'] = float(np.hypot(row['b_deta_mu'], row['b_dphi_mu']))
            muons.append(row)
        # seeds: every l1tk and every prompt l1sb, with the track counts in the window grid
        denom = set(r_['tp'] for r_ in muons if r_['event'] == ie)
        for j in range(len(e['l1tk_pt'])):
            t = int(e['l1tk_tp'][j])
            d = np.hypot(e['l1tk_eta'][j] - teta[sel2], dphi(e['l1tk_phi'][j], tphi[sel2]))
            s = dict(event=ie, kind='a', coord='origin', seed=j, pt=float(e['l1tk_pt'][j]), eta=float(e['l1tk_eta'][j]),
                     phi=float(e['l1tk_phi'][j]), tf=-1, tp=t, tp_pdg=int(e['l1tk_tp_pdg'][j]), in_denom=int(t in denom))
            for w in WGRID:
                s[f'n_{w:g}'] = int(np.sum(d < w))
            seeds.append(s)
        for jj, j in enumerate(sb_idx):
            t = int(np.argmin(sb_dr[:, jj])) if ntp and np.min(sb_dr[:, jj]) < SA_TRUTH_DR else -1
            m = sel2 & ots_ok
            d = np.hypot(e['l1sb_eta'][j] - e['trk_ots_eta'][m], dphi(e['l1sb_phi'][j], e['trk_ots_phi'][m]))
            s = dict(event=ie, kind='b', coord='ots', seed=int(j), pt=float(e['l1sb_pt'][j]), eta=float(e['l1sb_eta'][j]),
                     phi=float(e['l1sb_phi'][j]), tf=int(e['l1sb_tf'][j]), tp=t, tp_pdg=0, in_denom=int(t in denom))
            for w in WGRID:
                s[f'n_{w:g}'] = int(np.sum(d < w))
            seeds.append(s)
            sf = SURF_OF_TF[int(e['l1sb_tf'][j])]
            m = sel2 & (e[f'trk_{sf}_eta'] > -900)
            d = np.hypot(e['l1sb_eta'][j] - teta[m], dphi(e['l1sb_phi'][j], e[f'trk_{sf}_phi'][m]))
            s = dict(s, coord='muonsurf')
            for w in WGRID:
                s[f'n_{w:g}'] = int(np.sum(d < w))
            seeds.append(s)
    write_csv(os.path.join(outdir, 'per_muon.csv'), muons)
    write_csv(os.path.join(outdir, 'per_seed.csv'), seeds)
    summarize(muons, seeds, nev, outdir, label)


def write_csv(path, rows):
    with open(path, 'w', newline='') as f:
        keys = list(dict.fromkeys(k for r in rows for k in r))
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)


def cols(rows, k):
    return np.array([r[k] for r in rows], dtype=float)


def summarize(muons, seeds, nev, outdir, label):
    out = [f'{label}: {nev} events, {len(muons)} prompt truth muons (pT > 2, |eta| < 2.4, r < 1 cm)']
    reg = np.array([r['region'] for r in muons])
    has_trk = cols(muons, 'trk') >= 0
    has = {'a': cols(muons, 'a_seed') >= 0, 'b': cols(muons, 'b_seed') >= 0}
    # 1. counts
    cnt = []
    out.append('1. Seed truth-matched to the muon, with the muon\'s own track existing or not (counts [M]).')
    out.append('   kind region     N  seed&trk seed&notrk noseed&trk noseed&notrk  >1seed')
    for kd in ('a', 'b'):
        for rn in REGIONS + ['all']:
            m = np.ones(len(muons), bool) if rn == 'all' else reg == rn
            c = dict(kind=kd, region=rn, N=int(m.sum()), seed_trk=int((m & has[kd] & has_trk).sum()),
                     seed_notrk=int((m & has[kd] & ~has_trk).sum()), noseed_trk=int((m & ~has[kd] & has_trk).sum()),
                     noseed_notrk=int((m & ~has[kd] & ~has_trk).sum()), multi=int((m & (cols(muons, f'{kd}_n') > 1)).sum()))
            cnt.append(c)
            out.append(f'   {kd}    {rn:8s} {c["N"]:5d} {c["seed_trk"]:8d} {c["seed_notrk"]:10d} {c["noseed_trk"]:10d} '
                       f'{c["noseed_notrk"]:12d} {c["multi"]:7d}')
    write_csv(os.path.join(outdir, 'counts.csv'), cnt)
    # 2. distance quantiles
    tpt = cols(muons, 'trk_pt')
    ptb = np.array([ptbin(p) if not np.isnan(p) else -1 for p in tpt])
    q = []
    out.append('2. |deta|, |dphi|, dR between the seed and the own track: N, then 68/95/99 % quantiles and max of dR, '
               'by region and track pT [M].')
    for case, kd, keys in (('a origin', 'a', ('a_deta', 'a_dphi', 'a_dr')),
                           ('b OTS (SA as stored vs track at OTS)', 'b', ('b_deta_ots', 'b_dphi_ots', 'b_dr_ots')),
                           ('b muon surface (SA vs track at MB1/ME2)', 'b', ('b_deta_mu', 'b_dphi_mu', 'b_dr_mu'))):
        dr = cols(muons, keys[2])
        nseedtrk = has[kd] & has_trk
        out.append(f'  {case}: seed and track {int(nseedtrk.sum())}, with a value {int((~np.isnan(dr)).sum())}')
        for rn in REGIONS + ['all']:
            for ib in range(len(PT_BINS)):
                m = (np.ones(len(muons), bool) if rn == 'all' else reg == rn) & (ptb == ib) & ~np.isnan(dr)
                v = {k: np.abs(cols(muons, k)[m]) for k in keys}
                row = dict(case=case, region=rn, trk_pt=PT_LABEL[ib], N=int(m.sum()))
                for k, kn in zip(keys, ('abs_deta', 'abs_dphi', 'dr')):
                    for p in (68, 95, 99):
                        row[f'{kn}_q{p}'] = float(np.percentile(v[k], p)) if m.sum() else np.nan
                    row[f'{kn}_max'] = float(v[k].max()) if m.sum() else np.nan
                q.append(row)
                if m.sum():
                    out.append(f'    {rn:8s} pT {PT_LABEL[ib]:6s} N {int(m.sum()):4d}  dR q68 {row["dr_q68"]:.4f} '
                               f'q95 {row["dr_q95"]:.4f} q99 {row["dr_q99"]:.4f} max {row["dr_max"]:.4f}  '
                               f'|deta| q95 {row["abs_deta_q95"]:.4f} |dphi| q95 {row["abs_dphi_q95"]:.4f}')
    write_csv(os.path.join(outdir, 'quantiles.csv'), q)
    # 3. window scan
    scan = []
    sk = {(s['kind'], s['coord']) for s in seeds}
    out.append('3. Window scan dR < w: fraction of muons with seed and own track whose track is inside (k/N), mean number '
               'of tracks pT > 2 inside per seed: truth-matched seeds of denominator muons, and all seeds [M].')
    for case, kd, coord, drk in (('a origin', 'a', 'origin', 'a_dr'), ('b OTS', 'b', 'ots', 'b_dr_ots'),
                                 ('b muonsurf', 'b', 'muonsurf', 'b_dr_mu')):
        S = [s for s in seeds if s['kind'] == kd and s['coord'] == coord]
        # map (event, seed) -> track counts
        smap = {(s['event'], s['seed']): s for s in S}
        dr = cols(muons, drk)
        for rn in REGIONS + ['all']:
            rm = (np.ones(len(muons), bool) if rn == 'all' else reg == rn) & ~np.isnan(dr)
            for ib in list(range(len(PT_BINS))) + [-9]:
                m = rm & ((ptb == ib) if ib != -9 else np.ones(len(muons), bool))
                idx = np.where(m)[0]
                for w in WGRID:
                    k = int(np.sum(dr[idx] < w))
                    n = len(idx)
                    lo, hi = cp(k, n)
                    nin = np.array([smap[(muons[i]['event'], int(muons[i][f'{kd}_seed']))][f'n_{w:g}'] for i in idx], float)
                    scan.append(dict(case=case, population='matched', region=rn, trk_pt=PT_LABEL[ib] if ib != -9 else 'all',
                                     w=w, k=k, N=n, frac=k / n if n else np.nan, frac_lo=lo, frac_hi=hi,
                                     mean_ntrk=nin.mean() if n else np.nan,
                                     mean_ntrk_err=nin.std(ddof=1) / math.sqrt(n) if n > 1 else np.nan))
            # all seeds of that kind, region by seed |eta|
            Sr = [s for s in S if rn == 'all' or REGIONS[region(abs(s['eta']))] == rn]
            for w in WGRID:
                nin = np.array([s[f'n_{w:g}'] for s in Sr], float)
                scan.append(dict(case=case, population='all seeds (seed |eta|)', region=rn, trk_pt='all', w=w, k=-1,
                                 N=len(Sr), frac=np.nan, frac_lo=np.nan, frac_hi=np.nan,
                                 mean_ntrk=nin.mean() if len(Sr) else np.nan,
                                 mean_ntrk_err=nin.std(ddof=1) / math.sqrt(len(Sr)) if len(Sr) > 1 else np.nan))
        for rn in REGIONS + ['all']:
            rows = [r for r in scan if r['case'] == case and r['region'] == rn and r['trk_pt'] == 'all']
            mt = {r['w']: r for r in rows if r['population'] == 'matched'}
            al = {r['w']: r for r in rows if r['population'] != 'matched'}
            out.append(f'  {case} {rn}: w: k/N own inside, mean ntrk matched, mean ntrk all seeds (N all {al[WGRID[0]]["N"]})')
            out.append('    ' + '; '.join(f'{w:g}: {mt[w]["k"]}/{mt[w]["N"]} {mt[w]["mean_ntrk"]:.2f} {al[w]["mean_ntrk"]:.2f}'
                                          for w in WGRID))
    write_csv(os.path.join(outdir, 'scan.csv'), scan)
    # 4. fakes
    fk = []
    out.append('4. Seeds per event: all, truth-matched to a denominator muon, to another stored truth muon, to none (fake) [M].')
    for kd, coord in (('a', 'origin'), ('b', 'ots')):
        S = [s for s in seeds if s['kind'] == kd and s['coord'] == coord]
        for rn in REGIONS + ['all']:
            Sr = [s for s in S if rn == 'all' or REGIONS[region(abs(s['eta']))] == rn]
            nf = sum(1 for s in Sr if s['tp'] < 0)
            row = dict(kind=kd, region=rn, events=nev, seeds=len(Sr), matched_denom=sum(1 for s in Sr if s['in_denom']),
                       matched_other=sum(1 for s in Sr if s['tp'] >= 0 and not s['in_denom']), fake=nf,
                       fake_per_event=nf / nev,
                       fake_events_ge1=len({s['event'] for s in Sr if s['tp'] < 0}))
            if kd == 'a':
                row['fake_l1trk_tp_muon'] = sum(1 for s in Sr if s['tp'] < 0 and abs(s['tp_pdg']) == 13)
                row['fake_l1trk_tp_other'] = sum(1 for s in Sr if s['tp'] < 0 and s['tp_pdg'] != 0 and abs(s['tp_pdg']) != 13)
                row['fake_l1trk_no_tp'] = sum(1 for s in Sr if s['tp'] < 0 and s['tp_pdg'] == 0)
            fk.append(row)
            out.append('   ' + ' '.join(f'{k} {v:.3f}' if isinstance(v, float) else f'{k} {v}' for k, v in row.items()))
    write_csv(os.path.join(outdir, 'fakes.csv'), fk)
    with open(os.path.join(outdir, 'summary.txt'), 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('\n'.join(out))
    plots(muons, scan, outdir, label, reg, ptb)


def hist_ovf(ax, v, lo, hi, nb, color, lab):
    """Step histogram with explicit underflow and overflow bins (one bin width each, outside [lo, hi])."""
    w = (hi - lo) / nb
    edges = np.concatenate([[lo - w], np.linspace(lo, hi, nb + 1), [hi + w]])
    vc = np.clip(v, lo - w / 2, hi + w / 2)
    h, _ = np.histogram(vc, edges)
    uf, of = int(np.sum(v < lo)), int(np.sum(v >= hi))
    ax.stairs(h, edges, color=color, label=f'{lab}: N {len(v)}, uf {uf}, of {of}')
    return edges


def plots(muons, scan, outdir, label, reg, ptb):
    sel = 'prompt truth muons pT>2, |eta|<2.4, r<1 cm, with seed and own track'
    for name, keys, rng, title in (
            ('dist_a_origin', ('a_deta', 'a_dphi', 'a_dr'), (0.2, 0.3),
             '(a) L1 tracker muon (l1tk_tp truth) vs own general track, at the origin'),
            ('dist_a_origin_zoom', ('a_deta', 'a_dphi', 'a_dr'), (0.02, 0.03),
             '(a) L1 tracker muon (l1tk_tp truth) vs own general track, at the origin. Zoom of dist_a_origin'),
            ('dist_b_ots', ('b_deta_ots', 'b_dphi_ots', 'b_dr_ots'), (1.0, 1.5),
             '(b) L1 SA bypass prompt (sa_match rule) as stored vs own track at the OTS (r 110, |z| 270 cm). SA phi is at the muon station'),
            ('dist_b_muonsurf', ('b_deta_mu', 'b_dphi_mu', 'b_dr_mu'), (0.5, 0.7),
             '(b, diagnostic) L1 SA bypass prompt vs own track at the SA muon surface (bmtf MB1, omtf/emtf ME2), deta vs track at vertex')):
        fig, axs = plt.subplots(3, 3, figsize=(19, 14))
        for ir, rn in enumerate(REGIONS):
            for ic, k in enumerate(keys):
                ax = axs[ir, ic]
                v = np.array([r[k] for r in muons], float)
                lo, hi = (-rng[0], rng[0]) if ic < 2 else (0, rng[1])
                nb = 80 if ic < 2 else 60
                for ib in range(len(PT_BINS)):
                    m = (reg == rn) & (ptb == ib) & ~np.isnan(v)
                    if m.sum():
                        edges = hist_ovf(ax, v[m], lo, hi, nb, COLORS[ib], f'trk pT {PT_LABEL[ib]}')
                w = (hi - lo) / nb
                ax.axvline(lo, ls=':', c='grey', lw=0.8); ax.axvline(hi, ls=':', c='grey', lw=0.8)  # range edges; outer bins = under/overflow in series colour (A. Yagil 08:09 rule)
                ax.set_yscale('log'); ax.set_xlim(lo - w, hi + w)
                ax.set_xlabel(k + '  (outer bins: underflow, overflow)'); ax.set_ylabel('truth muons / bin')
                ax.set_title(f'{rn} truth |eta| ' + {'barrel': '< 0.83', 'overlap': '0.83-1.24', 'endcap': '1.24-2.4'}[rn], fontsize=10)
                ax.legend(fontsize=7)
        fig.suptitle(f'{label}. {title}\n{sel}. CMSSW_20_1_0_pre5 PU200 D128, probe-v11b-pilot. Not checked.', fontsize=11)
        fig.tight_layout(); fig.savefig(os.path.join(outdir, name + '.png'), dpi=90); plt.close(fig)
    for case, name in (('a origin', 'scan_a_origin'), ('b OTS', 'scan_b_ots'), ('b muonsurf', 'scan_b_muonsurf')):
        fig, axs = plt.subplots(2, 4, figsize=(22, 10))
        for ic, rn in enumerate(REGIONS + ['all']):
            rows = [r for r in scan if r['case'] == case and r['region'] == rn]
            for ib, pl in enumerate(PT_LABEL + ['all']):
                rr = [r for r in rows if r['population'] == 'matched' and r['trk_pt'] == pl]
                if not rr or rr[0]['N'] == 0:
                    continue
                c = COLORS[ib] if ib < len(PT_LABEL) else 'k'
                x = np.array([r['w'] for r in rr])
                f = np.array([r['frac'] for r in rr]); lo = np.array([r['frac_lo'] for r in rr]); hi = np.array([r['frac_hi'] for r in rr])
                axs[0, ic].errorbar(x, f, yerr=[f - lo, hi - f], color=c, marker='o', ms=3, label=f'trk pT {pl} (N {rr[0]["N"]})')
                mn = np.array([r['mean_ntrk'] for r in rr]); er = np.array([r['mean_ntrk_err'] for r in rr])
                axs[1, ic].errorbar(x, mn, yerr=er, color=c, marker='o', ms=3, label=f'matched seeds, trk pT {pl}')
            ra = [r for r in rows if r['population'] != 'matched']
            if ra and ra[0]['N']:
                axs[1, ic].errorbar([r['w'] for r in ra], [r['mean_ntrk'] for r in ra], yerr=[r['mean_ntrk_err'] for r in ra],
                                    color='k', ls='--', marker='s', ms=3, label=f'all seeds of this kind, seed |eta| region (N {ra[0]["N"]})')
            for a in axs[:, ic]:
                a.set_xscale('log'); a.set_xlabel('window dR < w'); a.grid(alpha=0.3)
            axs[1, ic].set_yscale('log')
            axs[0, ic].set_ylabel('fraction with own track inside (68% CP)'); axs[0, ic].set_ylim(0, 1.02)
            axs[1, ic].set_ylabel('mean general tracks pT>2 inside per seed')
            axs[0, ic].set_title(rn); axs[0, ic].legend(fontsize=7); axs[1, ic].legend(fontsize=6)
        fig.suptitle(f'{label}. Window scan, {case}. Muons: {sel}. CMSSW_20_1_0_pre5 PU200 D128. Not checked.', fontsize=11)
        fig.tight_layout(); fig.savefig(os.path.join(outdir, name + '.png'), dpi=90); plt.close(fig)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
