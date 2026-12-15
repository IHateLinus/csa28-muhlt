#!/usr/bin/env python3
"""Pull scan of the unseeded / seeded inside-out matching per track-pT bin x region (15 Dec 2026). NOT CHECKED.

Request: A. Yagil 15 Dec ~13:16 PT, "an efficiency-against-objects curve per bin x region, scanning a pull cut and a direction
cut on the stored ntuples, with the cut derived on even events and tested on odd". README: ../README.md.
No segment direction is stored in probe-v13 (io_seg_* has dx, dy, pull x, pull y, hit counts, truth link, mask): direction cut
NOT done (no proxy).

Families (thresholds per station and cell = track-pT bin x track region, derived on even signal events as in pdlib):
  W<n>   window |dx| < Wx(q), |dy| < Wy(q) for segments that measure y; >= n stations pass. W2 at q = 0.995 = ptbinned binsxreg.
  P<n>   pull |pull x| < Px(q), |pull y| < Py(q) (y-measuring segments); best own segment = smallest |pull x|; >= n stations.
  WP<n>  binsxreg window (q = 0.995) AND pull at q, in the same segment; >= n stations.
  C2     binsxreg window, >= 2 stations, and chi2/ndf < c(q). chi2 = sum over passing stations of the smallest
         (pull x^2 + pull y^2 if the segment measures y) among its window-passing segments, ndf = sum of (1 + measures y).
         c(q) = q quantile of chi2/ndf of even-event prompt-muon tracks found by binsxreg in the cell (fallback: bin, all
         regions; >200 -> 10-200, when below 200 tracks).
q grid: QS below. Counting on ODD events. Signal efficiency per truth cell (truth pT bin, truth region), denominator prompt
muons tp_pt > 3, |eta| < 2.4, r < 1 cm; 68% Clopper-Pearson. MinBias objects per event per track cell (track pT > 3), 68%
bootstrap over events (2000, seed 1). Endcap slices of |eta| 1.24-1.6, 1.6-2.0, 2.0-2.4 for 3-4 and 4-5 GeV are extra cells
(truth |eta| for signal, track |eta| for MinBias), thresholds those of the endcap cell.
Working points: per cell, family and mode, the smallest q whose EVEN-event efficiency of the reference sample (BsToMuMu below
10 GeV, ZMM 10-200, SingleMuPt1000 > 200) is >= f x the even-event efficiency of binsxreg, f = 1, 0.99, 0.98, 0.95; its
odd-event efficiency and MinBias objects are reported. Totals combine the per-cell working points (each track gets the
thresholds of its cell at that cell's q).
usage: scan_pd.py <run dir>   (writes <run>/ana/)
"""
import sys, os
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pdlib as L   # noqa: E402

QS = [0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.92, 0.94, 0.95, 0.96, 0.97, 0.975, 0.98, 0.985, 0.99, 0.9925, 0.995, 0.9965,
      0.998, 0.999]
Q0 = 0.995
FS = [1.0, 0.99, 0.98, 0.95]
NB = 2000
CELLS = [f'{b}|{r}' for b in L.BINS for r in L.REGS]
SLICES = [(1.24, 1.6), (1.6, 2.0), (2.0, 2.4)]
XCELLS = [f'{b}|endcap {lo}-{hi}' for b in ('3-4', '4-5') for lo, hi in SLICES]
REFS = {'3-4': 'BsToMuMu', '4-5': 'BsToMuMu', '5-10': 'BsToMuMu', '10-200': 'ZMM', '>200': 'SingleMuPt1000'}
FAMS = ['W1', 'W2', 'W3', 'P1', 'P2', 'P3', 'WP1', 'WP2', 'WP3', 'C2']


def chains_bxr():
    ch = {}
    for c in CELLS:
        x = L.binsxreg_chain(tuple(c.split('|')))
        ch[c] = {det: [tuple(f'{bb}|{rr}' for rr in regs) for bb, regs in x[det]] for det in x}
    return ch


def xcell_of(pt_bin, reg, aeta):
    """extra endcap slice label or '' """
    out = np.full(len(aeta), '', dtype=object)
    for b in ('3-4', '4-5'):
        for lo, hi in SLICES:
            out[(pt_bin == b) & (reg == 'endcap') & (aeta >= lo) & (aeta < hi)] = f'{b}|endcap {lo}-{hi}'
    return out


class Counter:
    def __init__(self, Ds, Dm):
        self.Ds, self.Dm = Ds, Dm
        m = Ds.M
        self.mtb = pd.cut(m.tp_pt, L.BEDGE, right=False, labels=L.BINS).astype(str).values
        self.mcell = self.mtb + '|' + m.region.values
        self.mx = xcell_of(self.mtb, m.region.values, m.tp_eta.abs().values)
        self.msel = m.tp_pt.values > 3
        self.modd = (m.evt.values % 2 == 1)
        self.msmp = m['sample'].values
        T = Dm.T
        E = Dm.E[Dm.E.evt % 2 == 1].reset_index(drop=True)
        self.nev = len(E)
        idx = {k: i for i, k in enumerate(zip(E.file, E.ev))}
        odd = T.evt.values % 2 == 1
        self.todd = odd
        self.tei = np.array([idx.get((f, e), -1) for f, e in zip(T.file, T.ev)])
        tb = L.ptbin(T.pt.values); tr = L.treg(np.abs(T.eta.values))
        tcell = tb + '|' + tr
        tx = xcell_of(tb, tr, np.abs(T.eta.values))
        self.allc = CELLS + XCELLS + ['all>3']
        ci = {c: i for i, c in enumerate(self.allc)}
        self.tci = np.array([ci[c] for c in tcell]); self.txi = np.array([ci.get(c, -1) for c in tx])
        self.tpt = T.pt.values > L.PTMIN
        rng = np.random.default_rng(1)
        self.Wb = np.stack([np.bincount(rng.integers(0, self.nev, self.nev), minlength=self.nev) for _ in range(NB)]).astype(float)

    def minbias(self, flag):
        """per cell: objects, per event, lo, hi (odd events)"""
        nc = len(self.allc)
        f = flag & self.todd & self.tpt
        M = np.zeros((self.nev, nc))
        np.add.at(M, (self.tei[f], self.tci[f]), 1)
        xs = f & (self.txi >= 0)
        np.add.at(M, (self.tei[xs], self.txi[xs]), 1)
        M[:, -1] = M[:, :len(CELLS)].sum(axis=1)
        bs = self.Wb @ M / self.nev
        return {c: (int(M[:, i].sum()), M[:, i].sum() / self.nev, np.percentile(bs[:, i], 16), np.percentile(bs[:, i], 84))
                for i, c in enumerate(self.allc)}

    def signal(self, found):
        """per cell and sample: (k_odd, n_odd, k_even, n_even)"""
        out = {}
        for smp in L.SAMPLES:
            s0 = self.msel & (self.msmp == smp)
            for c in self.allc:
                if c == 'all>3':
                    s = s0
                elif c in XCELLS:
                    s = s0 & (self.mx == c)
                else:
                    s = s0 & (self.mcell == c)
                so, se = s & self.modd, s & ~self.modd
                out[(c, smp)] = (int(found[so].sum()), int(so.sum()), int(found[se].sum()), int(se.sum()))
        return out


def seg_pass_family(D, fam, thrW, thrP, q, chi2cut=None):
    """per-segment pass and nst requirement for family fam at quantile q"""
    S = D.S
    n = int(fam[-1])
    if fam.startswith('WP'):
        wx, wy = L.seg_thr(D, 'cell', thrW[Q0]); px, py = L.seg_thr(D, 'cell', thrP[q])
        ok = (S.dx.values < wx) & (~D.measy | (S.dy.values < wy)) & (S.apx.values < px) & (~D.measy | (S.apy.values < py))
    elif fam.startswith('W'):
        wx, wy = L.seg_thr(D, 'cell', thrW[q])
        ok = (S.dx.values < wx) & (~D.measy | (S.dy.values < wy))
    elif fam.startswith('P'):
        px, py = L.seg_thr(D, 'cell', thrP[q])
        ok = (S.apx.values < px) & (~D.measy | (S.apy.values < py))
    return ok, n


def chi2_stat(D, thrW):
    """per track: (nst binsxreg, chi2/ndf over passing stations)"""
    S = D.S
    wx, wy = L.seg_thr(D, 'cell', thrW[Q0])
    ok = (S.dx.values < wx) & (~D.measy | (S.dy.values < wy))
    c2 = S.apx.values ** 2 + np.where(D.measy, S.apy.values ** 2, 0.0)
    nd = 1 + D.measy.astype(int)
    d = pd.DataFrame({'pk': D.pk[ok], 'c2': c2[ok], 'nd': nd[ok]})
    d = d.loc[d.groupby('pk').c2.idxmin()]
    tid = d.pk.values // 8
    C = np.bincount(tid, weights=d.c2.values, minlength=D.nT); N = np.bincount(tid, weights=d.nd.values, minlength=D.nT)
    nst = np.bincount(tid, minlength=D.nT)
    with np.errstate(invalid='ignore', divide='ignore'):
        r = np.where(N > 0, C / N, np.inf)
    return nst, r


def main():
    run = sys.argv[1]; out = f'{run}/ana'; os.makedirs(out, exist_ok=True)
    Ds = L.Data(run, 'signal'); Dm = L.Data(run, 'minbias')
    for D in (Ds, Dm):
        D.S['cell'] = D.S.bin + '|' + D.S.reg
    ch = chains_bxr()
    S = Ds.S
    ev = S[(S.cls == 1) & (S.own == 1) & (S.evt % 2 == 0)]
    evc = (ev.bin + '|' + ev.reg).values
    thrW = L.thresholds(ev, evc, CELLS, ch, 'dx', 'dy', QS)
    thrP = L.thresholds(ev, evc, CELLS, ch, 'apx', 'apy', QS)
    rows = []
    for nm, th in (('window', thrW), ('pull', thrP)):
        for q in QS:
            for (c, si), v in th[q].items():
                rows.append({'kind': nm, 'q': q, 'cell': c, 'station': L.SNAME[si], 'x_cut': v[0], 'y_cut': v[1], 'n_x': v[2],
                             'n_y': v[3], 'x_src': v[4], 'y_src': v[5]})
    pd.DataFrame(rows).to_csv(f'{out}/thresholds.csv', index=False, float_format='%.5g')
    print('thresholds done', flush=True)

    K = Counter(Ds, Dm)
    # chi2 statistic and its per-cell cuts
    c2s = chi2_stat(Ds, thrW); c2m = chi2_stat(Dm, thrW)
    T = Ds.T
    tcell = L.ptbin(T.pt.values) + '|' + L.treg(np.abs(T.eta.values))
    mu_tid = Ds.mtid[(Ds.M.evt.values % 2 == 0) & ~np.isnan(Ds.mtid)].astype(int)
    mu_tid = np.unique(mu_tid)
    selt = mu_tid[(c2s[0][mu_tid] >= 2) & (T.pt.values[mu_tid] > 2)]
    c2cut = {q: {} for q in QS}
    c2src = {}
    for c in CELLS:
        b, r = c.split('|')
        srcs = [[c], [f'{b}|{x}' for x in L.REGS]] + ([[f'10-200|{r}'], [f'10-200|{x}' for x in L.REGS]] if b == '>200' else [])
        for sc in srcs:
            v = c2s[1][selt[np.isin(tcell[selt], sc)]]
            if len(v) >= L.NMIN:
                break
        c2src[c] = ('+'.join(sc), len(v))
        for q in QS:
            c2cut[q][c] = float(np.quantile(v, q)) if len(v) else np.inf
    pd.DataFrame([{'q': q, 'cell': c, 'chi2ndf_cut': c2cut[q][c], 'src': c2src[c][0], 'n': c2src[c][1]} for q in QS for c in CELLS]
                 ).to_csv(f'{out}/chi2_cuts.csv', index=False, float_format='%.5g')

    def flags_for(D, c2, fam, qmap):
        """qmap: cell -> q (per-cell working points) or a single q"""
        qm = qmap if isinstance(qmap, dict) else {c: qmap for c in CELLS}
        if fam == 'C2':
            tc = L.ptbin(D.T.pt.values) + '|' + L.treg(np.abs(D.T.eta.values))
            cut = np.array([c2cut[qm[c]][c] for c in tc])
            io = (c2[0] >= 2) & (c2[1] < cut)
        else:
            if len(set(qm.values())) == 1:
                q = next(iter(qm.values()))
                ok, n = seg_pass_family(D, fam, thrW, thrP, q)
            else:   # per-cell q: merge threshold dicts
                tW = {Q0: thrW[Q0]}; tP = {}
                mW = {k: thrW[qm[k[0]]][k] for k in thrW[Q0]}; mP = {k: thrP[qm[k[0]]][k] for k in thrP[Q0]}
                tW['m'] = mW; tP['m'] = mP
                if fam.startswith('W') and not fam.startswith('WP'):
                    tW = {'m': mW}
                ok, n = seg_pass_family(D, fam, tW, tP, 'm')
            io = D.nst(ok) >= n
        return L.track_flags(D, io)

    rows = []
    for fam in FAMS:
        for q in QS:
            fs = flags_for(Ds, c2s, fam, q); fm = flags_for(Dm, c2m, fam, q)
            for mi, mode in enumerate(('unseeded', 'seeded')):
                sig = K.signal(L.muon_found(Ds, fs[mi])); mb = K.minbias(fm[mi])
                for (c, smp), (ko, no, ke, ne) in sig.items():
                    lo, hi = L.cp(ko, no); o, pe, blo, bhi = mb[c]
                    rows.append({'family': fam, 'mode': mode, 'q': q, 'cell': c, 'sample': smp, 'k_odd': ko, 'n_odd': no,
                                 'eff_odd': ko / no if no else np.nan, 'eff_lo': lo, 'eff_hi': hi, 'k_even': ke, 'n_even': ne,
                                 'eff_even': ke / ne if ne else np.nan, 'mb_objects': o, 'mb_per_event': pe, 'mb_lo': blo,
                                 'mb_hi': bhi, 'mb_events': K.nev})
        print(f'{fam} done', flush=True)
    C = pd.DataFrame(rows)
    C.to_csv(f'{out}/curves.csv.gz', index=False, float_format='%.6g')

    # ---- working points at equal efficiency
    ref = C[(C.family == 'W2') & (C.q == Q0)]
    wrows = []
    qsel = {}
    for mode in ('unseeded', 'seeded'):
        for c in CELLS + XCELLS:
            b = c.split('|')[0]; smp = REFS[b]
            r0 = ref[(ref['mode'] == mode) & (ref.cell == c) & (ref['sample'] == smp)].iloc[0]
            for fam in FAMS:
                cc = C[(C.family == fam) & (C['mode'] == mode) & (C.cell == c) & (C['sample'] == smp)].sort_values('q')
                for f in FS:
                    tgt = f * r0.eff_even
                    ok = cc[cc.eff_even >= tgt - 1e-12]
                    x = ok.iloc[0] if len(ok) else cc.iloc[-1]
                    qsel[(mode, c, fam, f)] = float(x.q)
                    wrows.append({'mode': mode, 'cell': c, 'ref_sample': smp, 'family': fam, 'f': f,
                                  'binsxreg_eff_even': r0.eff_even, 'binsxreg_eff_odd': r0.eff_odd, 'binsxreg_k_odd': r0.k_odd,
                                  'binsxreg_n_odd': r0.n_odd, 'binsxreg_mb_objects': r0.mb_objects,
                                  'binsxreg_mb_per_event': r0.mb_per_event, 'target_eff_even': tgt, 'reached': int(len(ok) > 0),
                                  'q': x.q, 'eff_even': x.eff_even, 'k_odd': x.k_odd, 'n_odd': x.n_odd, 'eff_odd': x.eff_odd,
                                  'eff_lo': x.eff_lo, 'eff_hi': x.eff_hi, 'mb_objects': x.mb_objects,
                                  'mb_per_event': x.mb_per_event, 'mb_lo': x.mb_lo, 'mb_hi': x.mb_hi})
    WP = pd.DataFrame(wrows); WP.to_csv(f'{out}/working_points.csv', index=False, float_format='%.6g')

    # ---- totals with per-cell working points (15 cells only)
    trows = []
    for mode in ('unseeded', 'seeded'):
        mi = 0 if mode == 'unseeded' else 1
        for fam in FAMS:
            for f in FS:
                qm = {c: qsel[(mode, c, fam, f)] for c in CELLS}
                fs = flags_for(Ds, c2s, fam, qm); fm = flags_for(Dm, c2m, fam, qm)
                sig = K.signal(L.muon_found(Ds, fs[mi])); mb = K.minbias(fm[mi])['all>3']
                for smp in L.SAMPLES:
                    ko, no, ke, ne = sig[('all>3', smp)]; lo, hi = L.cp(ko, no)
                    trows.append({'mode': mode, 'family': fam, 'f': f, 'sample': smp, 'k_odd': ko, 'n_odd': no, 'eff_odd': ko / no,
                                  'eff_lo': lo, 'eff_hi': hi, 'mb_objects': mb[0], 'mb_per_event': mb[1], 'mb_lo': mb[2],
                                  'mb_hi': mb[3], 'q_per_cell': ';'.join(f'{c}:{qm[c]}' for c in CELLS)})
        print(f'totals {mode} done', flush=True)
    pd.DataFrame(trows).to_csv(f'{out}/totals_wp.csv', index=False, float_format='%.6g')
    print('SCAN END ok', flush=True)


if __name__ == '__main__':
    main()
