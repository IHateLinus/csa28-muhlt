#!/usr/bin/env python3
"""muhlt probe: DeltaR between L1/L2 muon objects and the truth-matched HLT general track.

Plot 1 (case a): L1 tracker muon vs truth-matched general track, both at the origin (track eta, phi at the
                 point of closest approach, L1 eta, phi as given by the GMT).
Plot 2 (case b): L1 standalone muon (prompt collection) and L2 muon vs truth-matched general track, all at the
                 outer tracker surface (OTS, cylinder r=110 cm closed at |z|=270 cm, see probe_cfg.py).

Per truth muon (signal TrackingParticle, |pdgId|=13, with a hit-associated general track):
  dR_min = smallest DeltaR between that track and any object of the given kind in the event.
Also, per object: number of general tracks that are NOT truth-matched to a signal muon, with pT > trkPtMin,
within DeltaR < x, versus x (the pileup load of a cone).

usage: dr_probe.py <probe1.root,probe2.root,...> <outdir> <label>
Writes PNG plots and a CSV table of the per-muon values (the data behind every number).
"""
import sys, os
import numpy as np
import awkward as ak
import uproot
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

TRK_PT_MIN_BKG = 2.0   # pT of non-muon tracks counted in the cone load
TP_PT_MIN = 2.0        # truth muons used in the plots (muons below about 2-3 GeV do not reach the muon system)
DR_MAX = 1.0
NBINS = 50
PT_BINS = [2, 5, 10, 20, 50, 1e9]


def dphi(a, b):
    d = a - b
    return (d + np.pi) % (2 * np.pi) - np.pi


def dr(e1, p1, e2, p2):
    return np.sqrt((e1 - e2) ** 2 + dphi(p1, p2) ** 2)


def main(fn, outdir, label):
    os.makedirs(outdir, exist_ok=True)
    a = ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in fn.split(',')])
    nev = len(a)

    rows = []  # per truth muon
    load = {'l1tk': [], 'l1sa': [], 'l2': []}  # per object: arrays of non-muon track dR
    for i in range(nev):
        e = a[i]
        tp_pt = np.asarray(e.tp_pt); tp_trk = np.asarray(e.tp_trk)
        trk_eta = np.asarray(e.trk_eta); trk_phi = np.asarray(e.trk_phi); trk_pt = np.asarray(e.trk_pt)
        trk_oe = np.asarray(e.trk_ots_eta); trk_op = np.asarray(e.trk_ots_phi); trk_tp = np.asarray(e.trk_tp)
        l1tk_eta = np.asarray(e.l1tk_eta); l1tk_phi = np.asarray(e.l1tk_phi)
        l1tk_tp = np.asarray(e.l1tk_tp) if 'l1tk_tp' in a.fields else np.full(len(l1tk_eta), -1)
        sa_sel = np.asarray(e.l1sa_kind) == 0
        l1sa_oe = np.asarray(e.l1sa_ots_eta)[sa_sel]; l1sa_op = np.asarray(e.l1sa_ots_phi)[sa_sel]
        l2_oe = np.asarray(e.l2_ots_eta); l2_op = np.asarray(e.l2_ots_phi)
        l2_oe_all, l2_op_all = l2_oe, l2_op
        l2_tp_all = np.asarray(e.l2_tp) if 'l2_tp' in a.fields else np.full(len(l2_oe), -1)
        l1sa_oe, l1sa_op = l1sa_oe[l1sa_oe > -900], l1sa_op[l1sa_oe > -900]
        l2_ok = l2_oe > -900
        l2_oe, l2_op = l2_oe[l2_ok], l2_op[l2_ok]

        for k in range(len(tp_pt)):
            j = tp_trk[k]
            r = dict(event=int(e.evt), l1mu_accept=int(np.sum(np.asarray(e.gt_pass)) > 0), tp=k, tp_pt=float(tp_pt[k]), tp_eta=float(e.tp_eta[k]),
                     has_trk=int(j >= 0), trk_pt=np.nan, dr_l1tk=np.nan, dr_l1sa_ots=np.nan, dr_l2_ots=np.nan,
                     trk_ots_ok=0, n_l1tk_truth=int(np.sum(l1tk_tp == k)), dr_l1tk_truth=np.nan,
                     n_l2_truth=int(np.sum(l2_tp_all == k)), dr_l2_truth_ots=np.nan)
            if j >= 0:
                r['trk_pt'] = float(trk_pt[j])
                if len(l1tk_eta):
                    r['dr_l1tk'] = float(dr(trk_eta[j], trk_phi[j], l1tk_eta, l1tk_phi).min())
                tm = l1tk_tp == k  # L1 tracker muons whose L1 track is truth-matched to this muon
                if tm.any():
                    r['dr_l1tk_truth'] = float(dr(trk_eta[j], trk_phi[j], l1tk_eta[tm], l1tk_phi[tm]).min())
                if trk_oe[j] > -900:
                    r['trk_ots_ok'] = 1
                    if len(l1sa_oe):
                        r['dr_l1sa_ots'] = float(dr(trk_oe[j], trk_op[j], l1sa_oe, l1sa_op).min())
                    if len(l2_oe):
                        r['dr_l2_ots'] = float(dr(trk_oe[j], trk_op[j], l2_oe, l2_op).min())
                    tm2 = (l2_tp_all == k) & l2_ok  # L2 muons truth-matched (muon hits) to this muon, with an OTS point
                    if tm2.any():
                        r['dr_l2_truth_ots'] = float(dr(trk_oe[j], trk_op[j], l2_oe_all[tm2], l2_op_all[tm2]).min())
            rows.append(r)

        bkg = (trk_tp < 0) & (trk_pt > TRK_PT_MIN_BKG)
        for m in range(len(l1tk_eta)):
            load['l1tk'].append(dr(trk_eta[bkg], trk_phi[bkg], l1tk_eta[m], l1tk_phi[m]))
        bo = bkg & (trk_oe > -900)
        for m in range(len(l1sa_oe)):
            load['l1sa'].append(dr(trk_oe[bo], trk_op[bo], l1sa_oe[m], l1sa_op[m]))
        for m in range(len(l2_oe)):
            load['l2'].append(dr(trk_oe[bo], trk_op[bo], l2_oe[m], l2_op[m]))

    import csv
    keys = list(rows[0].keys()) if rows else []
    with open(os.path.join(outdir, 'per_muon.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)

    R = {k: np.array([r[k] for r in rows]) for k in keys}
    sel = (R['tp_pt'] > TP_PT_MIN) & (R['has_trk'] == 1)
    ntp = int(((R['tp_pt'] > TP_PT_MIN)).sum())
    nsel = int(sel.sum())
    nacc = int(np.sum([np.sum(np.asarray(x)) > 0 for x in a.gt_pass]))
    summary = [f'{label}: {nev} events ({nacc} with an L1 muon accept), {ntp} truth muons pT>{TP_PT_MIN}, '
               f'{nsel} with a matched general track ({int((sel & (R["l1mu_accept"] == 1)).sum())} in L1-muon-accepted events)']

    xs = np.linspace(0, DR_MAX, 101)

    def panel(fig_name, title, curves, loads):
        fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
        bins = np.linspace(0, DR_MAX, NBINS + 1)
        for name, vals in curves:
            v = vals[sel]
            nnone = int(np.isnan(v).sum())
            vv = np.clip(v[~np.isnan(v)], 0, DR_MAX - 1e-6)  # overflow into last bin
            n_in = int((vv < 0.1).sum())
            ax[0].hist(vv, bins=bins, histtype='step', lw=1.5,
                       label=f'{name}: N={len(vv)}, <0.1: {n_in}, no object: {nnone}')
            summary.append(f'{fig_name} {name}: N={len(vv)} with object, {n_in} at dR<0.1, '
                           f'{int((vv >= DR_MAX - 1e-6).sum())} in overflow, {nnone} with no object')
        ax[0].axvline(0.1, color='k', ls='--', lw=1)
        ax[0].set_yscale('log')
        ax[0].set_xlabel('min $\\Delta R$(object, truth-matched track)  [last bin = overflow]')
        ax[0].set_ylabel('truth muons / 0.02')
        ax[0].legend(fontsize=8)
        for name, L in loads:
            if not L:
                continue
            mean = [np.mean([np.sum(d < x) for d in L]) for x in xs]
            ax[1].plot(xs, mean, label=f'{name}: {len(L)} objects')
        ax[1].axvline(0.1, color='k', ls='--', lw=1)
        ax[1].set_xlabel('$\\Delta R$ cone size')
        ax[1].set_ylabel(f'mean non-muon tracks pT>{TRK_PT_MIN_BKG} GeV in cone')
        ax[1].legend(fontsize=8)
        fig.suptitle(f'{title}\n{label}, truth muons pT>{TP_PT_MIN} GeV (signal TP, hit-matched track)', fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, fig_name + '.png'), dpi=110)
        plt.close(fig)

    n_truth = int((sel & (R['n_l1tk_truth'] > 0)).sum())
    summary.append(f'truth-matched L1 tracker muon exists for {n_truth} of {nsel} truth muons with a matched track')
    # Truth-matched plots: fine bins up to 0.1, overflow counted (A. Yagil, 12 Dec 2026)
    P_MAX, P_BIN = 0.1, 0.002
    W_MAX, W_BIN = 1.0, 0.01

    def truth_plot(fname, key, nkey, objname, where, title):
        v = R[key][sel]
        v = v[~np.isnan(v)]
        n_ovf = int((v >= P_MAX).sum())
        n_none = int((sel & (R[nkey] == 0)).sum())
        # left: fine bins up to 0.1. right: open range up to W_MAX (A. Yagil, 12 Dec 2026, "open plot x-axis range")
        fig, axs = plt.subplots(1, 2, figsize=(14, 4.8))
        n_ovf_w = int((v >= W_MAX).sum())
        for ax, xmax, bw, novf in [(axs[0], P_MAX, P_BIN, n_ovf), (axs[1], W_MAX, W_BIN, n_ovf_w)]:
            ax.hist(v[v < xmax], bins=np.arange(0, xmax + 1e-9, bw), histtype='step', lw=1.5,
                    label=f'truth-matched {objname}: N={len(v)}\nin range: {len(v) - novf}, overflow (dR >= {xmax}): {novf}\n'
                          f'truth muons with no truth-matched {objname}: {n_none}\nmax dR: {v.max() if len(v) else float("nan"):.3f}')
            ax.set_xlim(0, xmax)
            if xmax > P_MAX:
                ax.axvline(P_MAX, color='k', ls='--', lw=1)
            ax.set_xlabel(f'$\\Delta R$({objname}, truth-matched general track), {where}')
            ax.set_ylabel(f'truth muons / {bw}')
            ax.legend(fontsize=8)
        fig.suptitle(f'{title}\n{label}, truth muons pT>{TP_PT_MIN} GeV with a hit-matched track', fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(outdir, fname + '.png'), dpi=110)
        plt.close(fig)
        med = f'{np.median(v):.4f}' if len(v) else '-'
        q90 = f'{np.quantile(v, 0.9):.4f}' if len(v) else '-'
        summary.append(f'{fname} truth-matched {objname}: N={len(v)}, in [0,{P_MAX}): {len(v) - n_ovf}, '
                       f'overflow: {n_ovf}, at dR >= {W_MAX}: {n_ovf_w}, max {v.max() if len(v) else float("nan"):.3f}, no truth-matched object: {n_none}, median {med}, 90% quantile {q90}')

    truth_plot('plot1_l1tk_origin', 'dr_l1tk_truth', 'n_l1tk_truth', 'L1 tk muon', 'at the origin',
               "Plot 1. L1 tracker muon truth-matched via its L1 track, vs the muon's general track")
    truth_plot('plot2_l2_ots', 'dr_l2_truth_ots', 'n_l2_truth', 'L2 muon', 'at the outer tracker surface',
               "Plot 2. L2 muon truth-matched by muon hits, vs the muon's general track, at the outer tracker surface")

    # (v1 nearest-object plot 2 dropped in v3 of the plots: L1 standalone moves to the option-c study)

    # pT-binned medians and counts at 0.1 (counts only, no rates on small samples)
    for name, key in [('l1tk_truth', 'dr_l1tk_truth'), ('l2_truth_ots', 'dr_l2_truth_ots'), ('l1tk', 'dr_l1tk'), ('l1sa_ots', 'dr_l1sa_ots'), ('l2_ots', 'dr_l2_ots')]:
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            s = sel & (R['tp_pt'] >= lo) & (R['tp_pt'] < hi)
            v = R[key][s]
            v = v[~np.isnan(v)]
            med = f'{np.median(v):.3f}' if len(v) else '-'
            summary.append(f'  {name} pT [{lo},{hi if hi < 1e8 else "inf"}): N={len(v)}, '
                           f'dR<0.1: {int((v < 0.1).sum())}, median {med}')
    with open(os.path.join(outdir, 'summary.txt'), 'w') as f:
        f.write('\n'.join(summary) + '\n')
    print('\n'.join(summary))


if __name__ == '__main__':
    main(*sys.argv[1:4])
