#!/usr/bin/env python3
"""muhlt probe: truth muons with no truth-matched L1 tracker muon, versus truth pT, and their muon hits.

Per truth muon (signal TrackingParticle, |pdgId|=13, pT > TP_PT_MIN):
  l1tk     : an L1 tracker muon whose L1 track has this muon as principal TP (TTTrackAssociationMap)
  l1trk    : an L1 track (l1tTTTracksFromTrackletEmulation, the GMT tkMuon input) with this muon as principal TP
  hits     : muon PSimHits of the muon itself (|particleType| 13, its SimTrack ids), DT CSC RPC GEM ME0
  nst      : distinct DT stations + distinct CSC stations (RPC, GEM, ME0 not counted in nst)
  l1sa     : an L1 standalone muon (prompt collection) within DeltaR < 0.5 of the truth muon, both at the vertex
             (rule proposed 12 Dec 17:33 PT, accepted "OK with larger DR", A. Yagil 12 Dec)
  l2       : an L2 muon truth-matched by muon hits (MuonAssociatorByHits)
  trk      : a hit-associated HLT general track

usage: missing_l1.py <probe1.root,probe2.root,...> <outdir> <label>
Writes per_muon.csv (data behind every number), summary.txt and PNG plots.
"""
import sys, os, csv
import numpy as np
import awkward as ak
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import beta

TP_PT_MIN = 2.0
PT_BINS = [2, 5, 10, 20, 50, 1e9]
ETA_BINS = [0, 0.8, 1.2, 2.4, 9]   # DT barrel, DT/CSC overlap, CSC endcap, beyond 2.4
SA_DR = 0.5


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def cp(k, n, cl=0.6827):
    """Clopper-Pearson interval."""
    if n == 0:
        return (np.nan, np.nan)
    a = (1 - cl) / 2
    lo = beta.ppf(a, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - a, k + 1, n - k) if k < n else 1.0
    return lo, hi


def main(fn, outdir, label):
    os.makedirs(outdir, exist_ok=True)
    a = ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in fn.split(',')])
    rows = []
    for e in a:
        tp_pt = np.asarray(e.tp_pt)
        l1tk_tp = np.asarray(e.l1tk_tp)
        l2_tp = np.asarray(e.l2_tp)
        sa = np.asarray(e.l1sa_kind) == 0
        sa_eta = np.asarray(e.l1sa_eta)[sa]; sa_phi = np.asarray(e.l1sa_phi)[sa]; sa_pt = np.asarray(e.l1sa_pt)[sa]
        sa_ok = sa_pt > 0
        sa_eta, sa_phi = sa_eta[sa_ok], sa_phi[sa_ok]
        for k in range(len(tp_pt)):
            if tp_pt[k] <= TP_PT_MIN:
                continue
            eta, phi = float(e.tp_eta[k]), float(e.tp_phi[k])
            dsa = np.sqrt((sa_eta - eta) ** 2 + dphi(sa_phi, phi) ** 2) if len(sa_eta) else np.array([])
            ndt, ncsc, nrpc, ngem, nme0 = (int(e[b][k]) for b in ('tp_ndt', 'tp_ncsc', 'tp_nrpc', 'tp_ngem', 'tp_nme0'))
            rows.append(dict(
                event=int(e.evt), l1mu_accept=int(np.sum(np.asarray(e.gt_pass)) > 0), tp=k,
                tp_pt=float(tp_pt[k]), tp_eta=eta, tp_phi=phi, tp_motherId=int(e.tp_motherId[k]),
                tp_vxy=float(np.hypot(e.tp_vx[k], e.tp_vy[k])), tp_vz=float(e.tp_vz[k]),
                has_trk=int(e.tp_trk[k] >= 0),
                n_l1tk=int(np.sum(l1tk_tp == k)), n_l1trk=int(e.tp_nl1trk[k]), l1trk_pt=float(e.tp_l1trk_pt[k]),
                n_l1sa_dr05=int(np.sum(dsa < SA_DR)), dr_l1sa_min=float(dsa.min()) if len(dsa) else np.nan,
                n_l2=int(np.sum(l2_tp == k)),
                ndt=ndt, ncsc=ncsc, nrpc=nrpc, ngem=ngem, nme0=nme0,
                nst_dt=int(e.tp_nst_dt[k]), nst_csc=int(e.tp_nst_csc[k]), nst_rpc=int(e.tp_nst_rpc[k]),
                nst_gem=int(e.tp_nst_gem[k]),
                nst=int(e.tp_nst_dt[k]) + int(e.tp_nst_csc[k]),
                nhits_mu=ndt + ncsc + nrpc + ngem + nme0))
    keys = list(rows[0].keys())
    with open(os.path.join(outdir, 'per_muon.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    R = {k: np.array([r[k] for r in rows]) for k in keys}
    aeta = np.abs(R['tp_eta'])
    miss = R['n_l1tk'] == 0
    out = [f'{label}: {len(a)} events, {len(rows)} truth muons pT>{TP_PT_MIN} GeV (signal TP), '
           f'{int(R["has_trk"].sum())} with a hit-matched general track']

    def table(title, base):
        out.append('')
        out.append(title)
        out.append('pT bin | N | with L1 tk | missing L1 tk | of missing: any muon hit, >=1 st, >=2 st, >=3 st '
                   '| of missing: L1 track, L1 SA dR<0.5, truth L2 | of with-L1tk: >=2 st')
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            s = base & (R['tp_pt'] >= lo) & (R['tp_pt'] < hi)
            m = s & miss
            g = s & ~miss
            out.append(f'[{lo},{hi if hi < 1e8 else "inf"}) | {s.sum()} | {g.sum()} | {m.sum()} | '
                       f'{(m & (R["nhits_mu"] > 0)).sum()}, {(m & (R["nst"] >= 1)).sum()}, {(m & (R["nst"] >= 2)).sum()}, '
                       f'{(m & (R["nst"] >= 3)).sum()} | {(m & (R["n_l1trk"] > 0)).sum()}, {(m & (R["n_l1sa_dr05"] > 0)).sum()}, '
                       f'{(m & (R["n_l2"] > 0)).sum()} | {(g & (R["nst"] >= 2)).sum()}')

    allm = np.ones(len(rows), bool)
    table('All truth muons pT>2, |eta| any', allm)
    for lo, hi in zip(ETA_BINS[:-1], ETA_BINS[1:]):
        table(f'|eta| in [{lo},{hi})', (aeta >= lo) & (aeta < hi))

    # Plot: fraction with a truth L1 tk muon vs truth pT, all muons and muons with hits in >= 2 stations
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.8))
    edges = np.array(PT_BINS[:-1] + [200.])
    centers = np.sqrt(edges[:-1] * edges[1:])
    for ax, (elo, ehi, ename) in zip(axs, [(0, 2.4, '|eta|<2.4'), (0, 0.8, '|eta|<0.8'), (0.8, 2.4, '0.8<|eta|<2.4')]):
        reg = (aeta >= elo) & (aeta < ehi)
        for cut, lab, mk in [(reg, 'all truth muons', 'o'), (reg & (R['nst'] >= 2), 'muon hits in >=2 DT/CSC stations', 's')]:
            ys, lo_, hi_, ns = [], [], [], []
            for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
                s = cut & (R['tp_pt'] >= lo) & (R['tp_pt'] < hi)
                n = int(s.sum()); kk = int((s & ~miss).sum())
                ns.append(n)
                if n:
                    l, h = cp(kk, n); ys.append(kk / n); lo_.append(kk / n - l); hi_.append(h - kk / n)
                else:
                    ys.append(np.nan); lo_.append(0); hi_.append(0)
            off = 1.0 if mk == 'o' else 1.06
            ax.errorbar(centers * off, ys, yerr=[lo_, hi_], fmt=mk, capsize=3,
                        label=f'{lab} (N per bin {ns})')
        ax.set_xscale('log')
        ax.set_xticks(edges); ax.set_xticklabels(['2', '5', '10', '20', '50', '>50'])
        ax.set_ylim(0, 1.05)
        ax.set_xlabel('truth muon pT [GeV] (last bin: pT > 50, drawn to 200)')
        ax.set_ylabel('fraction with a truth-matched L1 tk muon')
        ax.set_title(ename, fontsize=9)
        ax.legend(fontsize=7, loc='lower right')
    fig.suptitle(f'Truth muons with a truth-matched L1 tracker muon, vs truth pT. Error bars 68% Clopper-Pearson\n'
                 f'{label}, signal muons pT>{TP_PT_MIN} GeV', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'missing_l1tk_vs_pt.png'), dpi=110)
    plt.close(fig)

    # Plot: number of DT/CSC stations with hits, missing vs found, pT > 5
    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    s5 = (R['tp_pt'] > 5) & (aeta < 2.4)
    bins = np.arange(-0.5, 9.5, 1)
    ax.hist(R['nst'][s5 & ~miss], bins=bins, histtype='step', lw=1.5, label=f'with L1 tk muon: N={int((s5 & ~miss).sum())}')
    ax.hist(R['nst'][s5 & miss], bins=bins, histtype='step', lw=1.5, label=f'missing L1 tk muon: N={int((s5 & miss).sum())}')
    ax.set_xlabel('distinct DT + CSC stations with sim hits of the muon')
    ax.set_ylabel('truth muons')
    ax.legend(fontsize=8)
    ax.set_title(f'{label}, signal muons pT>5 GeV, |eta|<2.4', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'missing_l1tk_nst.png'), dpi=110)
    plt.close(fig)

    with open(os.path.join(outdir, 'summary.txt'), 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('\n'.join(out))


if __name__ == '__main__':
    main(*sys.argv[1:4])
