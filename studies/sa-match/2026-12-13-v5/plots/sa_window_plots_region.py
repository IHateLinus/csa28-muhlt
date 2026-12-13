#!/usr/bin/env python3
"""muhlt sa-match 2026-12-13-v5 plots, one region per figure, large fonts for slides (13 Dec 2026).

Same data, associations and counts as sa_window_plots.py in this folder (imported from it, unchanged). Only the layout
changes: plot 1 (dphi and deta, true track against other tracks) and plot 2 (efficiency and tracks inside against the cut)
are drawn for one region at a time, the five samples side by side, with large fonts and short labels.
Made for the deck pass of 13 Dec 2026 (the 15 and 12 panel figures were not readable at slide size).

Region = track finder of the SA muon: barrel = KMTF SA (phi at MB1), overlap = OMTF SA, endcap = EMTF++ SA (phi at ME2).
Short names in the figures:
  truth-matched SA  dR(SA, truth) < 0.1, truth eta at the vertex and truth phi at the SA station (T in sa_window_plots.py)
  loose in phi      nearest SA in eta within 0.3 and |dphi| < 1 to the truth (D)
  loose in eta      nearest SA in phi within 0.05 at the SA station, |deta| < 0.5 (P); barrel scan |deta| < 1.0 (PW)
The CSVs written here (p1_hist_<region>.csv, p2_scan_<region>.csv) must equal the rows of p1_hist.csv and p2_scan.csv for
that region; the script compares them and prints the result (run_region.log).
usage: sa_window_plots_region.py <outdir> [barrel,overlap,endcap]    (cmsenv python, about 1 minute)
"""
import sys, os, csv
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sa_window_plots as W
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

S = W.S
RNAME = {'barrel': 'bmtf', 'overlap': 'omtf', 'endcap': 'emtf'}
RTXT = {'bmtf': 'Barrel, KMTF SA muons', 'omtf': 'Overlap, OMTF SA muons', 'emtf': 'Endcap, EMTF++ SA muons'}
COND = 'CMSSW_20_1_0_pre5, PU200, D128. Prompt truth muons, pT > 2 GeV. Tracks pT > 2 GeV.'
plt.rcParams.update({'font.size': 15, 'axes.titlesize': 16, 'axes.labelsize': 15, 'xtick.labelsize': 13,
                     'ytick.labelsize': 13, 'legend.fontsize': 13})


def main(outdir, regions):
    names = [s[0] for s in W.SAMPLES]
    NEV, MU, NB = {}, {}, {}
    for name, refdir, files in W.SAMPLES:
        NEV[name], MU[name], NB[name], chk = W.run_sample(name, refdir, files)
        print(f'{name}: {NEV[name]} events, per_muon.csv check {chk["mismatch"]} differing of {chk["rows"]}')

    def prompt(r):
        return r['tp_r'] < 1.0

    def popT(n, reg):
        return [(MU[n][im], istrue, dE, dP) for lab, im, istrue, dE, dP in NB[n]
                if lab == 'T' and prompt(MU[n][im]) and MU[n][im]['T_tf'] == reg]

    for rkey in regions:
        reg = RNAME[rkey]
        # ---------------- plot 1, one figure per variable, five samples in a row -----------------------------------
        H = []
        for var in ('dphi', 'deta'):
            fig, axs = plt.subplots(1, 5, figsize=(20, 4.6), sharey=True)
            for ic, n in enumerate(names):
                ax = axs[ic]
                # histogram code copied from sa_window_plots.py plot 1, unchanged
                if var == 'dphi':
                    lim, bw, cut, other = 0.4, 0.01, W.WIN_P, W.WIN_E[reg]
                else:
                    lim = 1.0 if reg == 'bmtf' else 0.4
                    bw = 0.025 if reg == 'bmtf' else 0.01
                    cut, other = W.WIN_E[reg], W.WIN_P
                bins = np.arange(-lim, lim + bw / 2, bw)
                ctr = 0.5 * (bins[1:] + bins[:-1])
                sig, oth, nsig_all, nsig_other_out, nmu = [], [], 0, 0, 0
                for r, istrue, dE, dP in popT(n, reg):
                    nmu += 1
                    x, y = (dP, dE) if var == 'dphi' else (dE, dP)
                    pas = np.abs(y) < other
                    if istrue.any():
                        nsig_all += 1
                        if pas[istrue][0]:
                            sig.append(x[istrue][0])
                        else:
                            nsig_other_out += 1
                    oth.append(x[pas & ~istrue])
                oth = np.concatenate(oth) if oth else np.array([])
                sig = np.array(sig)

                def h(v):
                    c, _ = np.histogram(np.clip(v, bins[0] + 1e-9, bins[-1] - 1e-9), bins=bins)
                    return c, int((v < bins[0]).sum()), int((v > bins[-1]).sum())
                cs, us, os_ = h(sig); co, uo, oo = h(oth)
                lab = 'D' if var == 'dphi' else 'P'
                lv = np.array([r[f'{lab}_dp' if var == 'dphi' else f'{lab}_de'] for r in MU[n]
                               if prompt(r) and r[f'{lab}_tf'] == reg and r[f'{lab}_trkok'] == 1
                               and abs(r[f'{lab}_de' if var == 'dphi' else f'{lab}_dp']) < other])
                cl, ul, ol = h(lv)
                for i in range(len(ctr)):
                    H.append([var, n, reg, f'{bins[i]:.4f}', f'{bins[i + 1]:.4f}', int(cs[i]), int(cl[i]), int(co[i])])
                H.append([var, n, reg, 'underflow', '', us, ul, uo]); H.append([var, n, reg, 'overflow', '', os_, ol, oo])
                # drawing, new layout
                ax.stairs(co, bins, fill=True, color='#b0b0b0', alpha=0.7, label='other tracks')
                ax.stairs(cl, bins, color=W.COL[n], ls='--', lw=1.8, label='true track, loose association')
                filled = cs >= W.LOWN
                nz = cs > 0
                ax.errorbar(ctr[nz & filled], cs[nz & filled], yerr=np.sqrt(cs[nz & filled]), fmt=W.MRK[n], color=W.COL[n], ms=6,
                            label='true track, truth-matched SA')
                ax.errorbar(ctr[nz & ~filled], cs[nz & ~filled], yerr=np.sqrt(cs[nz & ~filled]), fmt=W.MRK[n], mfc='white',
                            color=W.COL[n], ms=6)
                ax.axvline(-cut, color='#c00000', lw=1.5); ax.axvline(cut, color='#c00000', lw=1.5)
                ax.set_yscale('log'); ax.set_ylim(0.4, 4000)
                ax.set_xlim(bins[0], bins[-1]); ax.set_xticks([-0.5, 0, 0.5] if lim > 0.5 else [-0.2, 0, 0.2])
                nin_cut = int(((np.abs(sig) < cut)).sum())
                nlin = int((np.abs(lv) < cut).sum())
                ax.set_title(f'{n}, {NEV[n]} events', fontsize=15)
                ax.text(0.03, 0.97, f'truth-matched: {nin_cut} of {nsig_all} inside\nloose: {nlin} of {len(lv)} inside\nother tracks: {len(oth)}',
                        transform=ax.transAxes, va='top', ha='left', fontsize=13,
                        bbox=dict(facecolor='white', edgecolor='#cccccc', alpha=0.9))
                ax.set_xlabel('dphi [rad]' if var == 'dphi' else 'deta')
                if ic == 0:
                    ax.set_ylabel('tracks per bin')
            h_, l_ = axs[0].get_legend_handles_labels()
            otxt = f'|deta| < {W.WIN_E[reg]}' if var == 'dphi' else f'|dphi| < {W.WIN_P}'
            fig.suptitle(f'{RTXT[reg]}. {var} between the SA muon and the tracks that pass {otxt}. Red lines, the window. Edge bins hold the overflow.\n'
                         f'{COND} Not independently checked.', fontsize=14, y=0.995)
            fig.legend(h_, l_, loc='upper center', ncol=3, bbox_to_anchor=(0.5, 0.905), frameon=False, fontsize=14)
            fig.subplots_adjust(top=0.72, bottom=0.15, left=0.05, right=0.99, wspace=0.08)
            for ext in ('png', 'pdf'):
                fig.savefig(os.path.join(outdir, f'p1_{var}_true_vs_other_{rkey}.{ext}'), dpi=90)
            plt.close(fig)
        with open(os.path.join(outdir, f'p1_hist_{rkey}.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['variable', 'sample', 'region', 'bin_lo', 'bin_hi', 'true_track_T', 'true_track_loose', 'other_tracks'])
            w.writerows(H)

        # ---------------- plot 2, 2 x 2: efficiency (top) and mean tracks inside (bottom), dphi (left) and deta (right)
        S2 = []
        scans = {'dphi': np.round(np.arange(0.01, 0.2001, 0.005), 4),
                 'deta_b': np.round(np.concatenate([np.arange(0.05, 1.0001, 0.025), [99.]]), 4),
                 'deta_e': np.round(np.arange(0.01, 0.3001, 0.005), 4)}
        fig, axs = plt.subplots(2, 2, figsize=(14, 9.5))
        for ic, var in enumerate(('dphi', 'deta')):
            sc = scans['dphi'] if var == 'dphi' else (scans['deta_b'] if reg == 'bmtf' else scans['deta_e'])
            xs = np.where(sc > 50, 1.1, sc)
            chosen = W.WIN_P if var == 'dphi' else W.WIN_E[reg]
            for n in names:
                # scan code copied from sa_window_plots.py plot 2, unchanged
                lab = 'D' if var == 'dphi' else ('PW' if reg == 'bmtf' else 'P')
                rs0 = [r for r in MU[n] if prompt(r) and r[f'{lab}_tf'] == reg and r['tp_trk'] >= 0]
                nbad = sum(1 for r in rs0 if r[f'{lab}_trkok'] != 1)
                if var == 'dphi':
                    rs = [r for r in rs0 if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_de']) < W.WIN_E[reg]]
                else:
                    rs = [r for r in rs0 if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_dp']) < W.WIN_P]
                nout = len(rs0) - nbad - len(rs)
                N = len(rs)
                eff, effk, meanT = [], [], []
                T = popT(n, reg); NT = len(T)
                for c in sc:
                    ce, cpp = (W.WIN_E[reg], c) if var == 'dphi' else (c, W.WIN_P)
                    kk = sum(1 for r in rs if abs(r[f'{lab}_de']) < ce and abs(r[f'{lab}_dp']) < cpp)
                    effk.append(kk); eff.append(kk / N if N else np.nan)
                    nin = [int(((np.abs(dE) < ce) & (np.abs(dP) < cpp)).sum()) for r, istrue, dE, dP in T]
                    meanT.append(np.mean(nin) if NT else np.nan)
                    lo, hi = W.cp(kk, N)
                    S2.append([var, reg, n, lab, f'{c:g}', kk, N, f'{lo:.4f}', f'{hi:.4f}', NT, f'{meanT[-1]:.4f}', nbad, nout])
                low = N < W.LOWN
                axs[0, ic].plot(xs, eff, marker=W.MRK[n], ms=6, color=W.COL[n], mfc='white' if low else W.COL[n], lw=1.8,
                                label=f'{n}  {effk[list(sc).index(chosen)]}/{N}')
                axs[1, ic].plot(xs, meanT, marker=W.MRK[n], ms=6, color=W.COL[n], mfc='white' if NT < W.LOWN else W.COL[n], lw=1.8,
                                label=f'{n}  {meanT[list(sc).index(chosen)]:.2f}')
            for row in (0, 1):
                ax = axs[row, ic]
                ax.axvline(chosen, color='#c00000', lw=1.5)
                ax.set_xlabel(f'window |{var}|' + ('  (1.1 = no eta cut)' if (var == 'deta' and reg == 'bmtf') else ''))
                ax.legend(loc='lower right' if row == 0 else 'upper left', fontsize=12.5,
                          title='at the chosen window' if row == 0 else 'mean at the chosen window', title_fontsize=12.5)
            if var == 'deta' and reg == 'bmtf':
                for row in (0, 1):
                    axs[row, ic].axvline(0.2, color='#888888', ls=':', lw=1.5)
            axs[0, ic].set_ylim(0.5 if reg != 'bmtf' else 0.5, 1.02); axs[1, ic].set_ylim(0, axs[1, ic].get_ylim()[1] * 2.3)
            axs[0, ic].set_title(f'{var} window, the other window fixed', fontsize=15)
        axs[0, 0].set_ylabel('true track inside, fraction')
        axs[1, 0].set_ylabel('tracks inside per SA muon')
        loose = ('Loose association, for dphi the SA nearest in eta within 0.3 and |dphi| < 1,\nfor deta the SA nearest in phi within 0.05 and '
                 + ('|deta| < 1.0' if reg == 'bmtf' else '|deta| < 0.5'))
        fig.suptitle(f'{RTXT[reg]}. Top, share of truth muons with the true track inside, loose association.\n'
                     f'Bottom, mean number of tracks inside around the truth-matched SA muon. Red line, the chosen window.\n'
                     f'{loose}.\n{COND} Not independently checked.', fontsize=12.5)
        fig.subplots_adjust(top=0.83, bottom=0.07, left=0.07, right=0.985, hspace=0.3, wspace=0.18)
        for ext in ('png', 'pdf'):
            fig.savefig(os.path.join(outdir, f'p2_scan_eff_ntrk_{rkey}.{ext}'), dpi=90)
        plt.close(fig)
        with open(os.path.join(outdir, f'p2_scan_{rkey}.csv'), 'w', newline='') as f:
            w = csv.writer(f); w.writerow(['variable', 'region', 'sample', 'assoc', 'cut', 'true_inside_k', 'N', 'cp68_lo', 'cp68_hi', 'N_T', 'mean_tracks_inside_T', 'excluded_no_valid_true_track', 'excluded_outside_other_cut'])
            w.writerows(S2)

        # ---------------- compare with the original CSVs -------------------------------------------------------------
        for new, old in ((f'p1_hist_{rkey}.csv', 'p1_hist.csv'), (f'p2_scan_{rkey}.csv', 'p2_scan.csv')):
            a = list(csv.reader(open(os.path.join(outdir, new))))
            ref = list(csv.reader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), old))))
            ri = ref[0].index('region')
            b = [ref[0]] + [r for r in ref[1:] if r[ri] == reg]
            print(f'{new} vs {old} rows of region {reg}: {len(a) - 1} vs {len(b) - 1}, identical: {a == b}')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2].split(',') if len(sys.argv) > 2 else ['barrel', 'overlap', 'endcap'])
