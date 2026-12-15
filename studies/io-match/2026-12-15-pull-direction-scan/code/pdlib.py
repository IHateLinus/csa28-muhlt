"""Pull / direction scan (15 Dec 2026): shared definitions and fast station-pass evaluation. NOT CHECKED.

Definitions kept from ptbinned-windows (studies/io-match/2026-12-15-ptbinned-windows/code/analyze_ptw.py):
  track-pT bins 3-4, 4-5, 5-10, 10-200, >200 (tracks below 4, incl. 2-3, take 3-4: FIXME as there), track regions by |eta|
  barrel < 0.83, overlap 0.83-1.24, endcap >= 1.24 (|eta| >= 2.4 -> endcap: FIXME as there).
  A station passes when one of its DT/CSC segments passes the cut. Found inside-out (io) = nst >= NST stations pass.
  Flags (track pT > 3): IOu = io; IOs = io and within dR 0.025 of an l1tkc1 L1 tracker muon (in_l1tkc1_c025).
  Thresholds are derived on EVEN events (evt % 2 == 0) of the 7 signal samples pooled, from the best own segment of each prompt
  muon track (cls == 1, own == 1) per station; cells below NMIN = 200 entries take the next source in their chain.
  Counting on ODD events.
"""
import os
import numpy as np, pandas as pd
from scipy.stats import beta

NMIN = 200
PTMIN = 3.0
BINS = ['3-4', '4-5', '5-10', '10-200', '>200']
BEDGE = [3, 4, 5, 10, 200, np.inf]
REGS = ['barrel', 'overlap', 'endcap']
STN = [(1, 1), (1, 2), (1, 3), (1, 4), (2, 1), (2, 2), (2, 3), (2, 4)]
SNAME = ['MB1', 'MB2', 'MB3', 'MB4', 'ME1', 'ME2', 'ME3', 'ME4']
HOME = {1: 'barrel', 2: 'endcap'}
TKEY = ['sample', 'file', 'ev', 'trk']
SAMPLES = ['BsToMuMu', 'Upsilon1S', 'EtaBToJpsiJpsi', 'ZMM', 'WToMuNu', 'ZpToMM_m6000', 'SingleMuPt1000']
PTW = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   '../../2026-12-15-ptbinned-windows/out/run-20261215-1259'))
BIG = 999.0   # |pull| given to pull = -999 (an error is 0): such a segment fails every pull cut


def ptbin(pt):
    return np.select([pt < 4, pt < 5, pt < 10, pt < 200], BINS[:4], BINS[4])


def treg(aeta):
    return np.select([aeta < 0.83, aeta < 1.24], REGS[:2], 'endcap')


def cp(k, n):
    if n == 0:
        return np.nan, np.nan
    lo = 0.0 if k == 0 else beta.ppf(0.16, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.84, k + 1, n - k)
    return lo, hi


def binsxreg_chain(cell):
    """ptbinned-windows chain of a (bin, region) cell: list of (bin, tuple of regions), per detector"""
    b, r = cell
    out = {}
    for det in (1, 2):
        bl = [b] + (['10-200'] if b == '>200' else [])
        ch = []
        for bb in bl:
            nb = 'overlap' if r != 'overlap' else HOME[det]
            ch += [(bb, (r,)), (bb, tuple(sorted({r, nb}))), (bb, tuple(REGS))]
        out[det] = ch
    return out


class Data:
    """segments (DT/CSC) of one sample set joined to the ptbinned tracks; integer track id tid = row of self.T"""

    def __init__(self, run_pd, which):
        S = pd.read_csv(f'{run_pd}/{which}/segments_pd.csv.gz')
        T = pd.read_csv(f'{PTW}/{which}/tracks.csv.gz')
        self.M = pd.read_csv(f'{PTW}/{which}/per_muon.csv.gz')
        self.E = pd.read_csv(f'{PTW}/{which}/per_event.csv.gz')
        X = pd.read_csv(f'{run_pd}/{which}/tracks_extra.csv.gz')
        T = T.merge(X.drop(columns=['evt', 'trk_pt', 'trk_eta', 'trk_tp']), on=TKEY, how='left')
        T['tid'] = np.arange(len(T))
        self.T = T
        S = S.merge(T[TKEY + ['tid']], on=TKEY, how='left')
        self.n_seg_no_track = int(S.tid.isna().sum())
        S = S[S.tid.notna()].copy(); S['tid'] = S.tid.astype(int)
        S['sidx'] = (S.det.values - 1) * 4 + S.st.values - 1     # index in STN
        S['apx'] = np.where(S.pullx <= -998, BIG, S.pullx.abs())
        S['apy'] = np.where(S.pully <= -998, BIG, S.pully.abs())
        S['bin'] = ptbin(S.trk_pt.values); S['reg'] = treg(S.trk_eta.abs().values)
        self.S = S.reset_index(drop=True)
        self.pk = self.S.tid.values * 8 + self.S.sidx.values
        self.nT = len(T)
        self.measy = self.S.measy.values == 1
        m = self.M.merge(T[TKEY + ['tid']], on=TKEY, how='left')
        assert len(m) == len(self.M)
        self.mtid = m.tid.values

    def nst(self, ok):
        """stations passing per track, given a per-segment boolean"""
        u = np.unique(self.pk[ok])
        return np.bincount(u // 8, minlength=self.nT)


def thresholds(S_even_true, cell_of_seg, cells, chains, xvar, yvar, qs, xsel=None):
    """Per cell and station, (Wx, Wy) for every quantile q in qs.
    S_even_true: own segments of prompt muon tracks on even events (cls 1, own 1); cell_of_seg: its cell label (column 'cell');
    chains[cell][det]: list of source cell-sets (each a tuple of cell labels) tried in order, first with >= NMIN entries.
    Best own segment per (track, station) = smallest xvar. Wx = q quantile of xvar of the best segment.
    Wy = q quantile of yvar of the best (smallest xvar) own measuring segment passing Wx. No measuring entries -> no y cut.
    Returns dict q -> DataFrame(index cells, columns (station, 'wx'|'wy'|'nx'|'ny'|'src')).
    """
    s = S_even_true.assign(cell=cell_of_seg)
    best = s.loc[s.groupby(['tid', 'sidx'])[xvar].idxmin()]
    meas = s[s.measy == 1]
    out = {q: {} for q in qs}
    for c in cells:
        for si, (det, st) in enumerate(STN):
            bs = best[best.sidx == si]
            src = None
            for cs in chains[c][det]:
                g = bs[bs.cell.isin(cs)]
                if len(g) >= NMIN:
                    src = (cs, g); break
            if src is None:
                cs = chains[c][det][-1]; src = (cs, bs[bs.cell.isin(cs)])
            cs, g = src
            ms = meas[meas.sidx == si]
            for q in qs:
                wx = float(np.quantile(g[xvar], q)) if len(g) else np.inf
                ysrc = None
                for cs2 in chains[c][det]:
                    e = ms[ms.cell.isin(cs2) & (ms[xvar] < wx)]
                    if len(e):
                        e = e.loc[e.groupby(['tid', 'sidx'])[xvar].idxmin()]
                    if len(e) >= NMIN:
                        ysrc = (cs2, e); break
                if ysrc is None:
                    cs2 = chains[c][det][-1]
                    e = ms[ms.cell.isin(cs2) & (ms[xvar] < wx)]
                    if len(e):
                        e = e.loc[e.groupby(['tid', 'sidx'])[xvar].idxmin()]
                    ysrc = (cs2, e)
                cs2, e = ysrc
                wy = float(np.quantile(e[yvar], q)) if len(e) else np.inf
                out[q][(c, si)] = (wx, wy, len(g), len(e), '+'.join(map(str, cs)), '+'.join(map(str, cs2)))
    return out


def seg_thr(D, cell_col, thr_q):
    """per segment row of D.S: (Wx, Wy) from thr_q[(cell, sidx)]; NaN where the key is missing"""
    cache = D.__dict__.setdefault('_thrcache', {})
    if cell_col not in cache:
        codes, uniq = pd.factorize(D.S[cell_col])
        cache[cell_col] = (codes, list(uniq))
    codes, uniq = cache[cell_col]
    tab = np.full((len(uniq), 8, 2), np.nan)
    for ci, c in enumerate(uniq):
        for si in range(8):
            v = thr_q.get((c, si))
            if v is not None:
                tab[ci, si] = v[:2]
    w = tab[codes, D.S.sidx.values]
    return w[:, 0], w[:, 1]


def track_flags(D, io):
    T = D.T
    p = T.pt.values > PTMIN
    IOu = p & io
    IOs = IOu & (T.in_l1tkc1_c025.values == 1)
    return IOu, IOs


def muon_found(D, flag):
    """per prompt muon of D.M (same row order): found = its track flagged"""
    tid = D.mtid
    f = np.zeros(len(tid), bool); ok = ~np.isnan(tid)
    f[ok] = flag[tid[ok].astype(int)]
    return f
