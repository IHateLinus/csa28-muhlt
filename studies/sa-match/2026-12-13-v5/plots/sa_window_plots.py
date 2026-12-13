#!/usr/bin/env python3
"""muhlt sa-match 2026-12-13-v5 plots: why the L1 SA muon to general track matching windows (13 Dec 2026).

Request of A. Yagil, 13 Dec 2026 12:46 PT, "no plots tio justify cuts. or failures. or dup cut."
Windows (decided, code/analysis/sa_match.py): |dphi| < 0.08 at the SA surface (barrel SA, bmtf: MB1 cylinder;
overlap omtf and endcap emtf: ME2 plane), |deta| < 0.5 barrel, < 0.1 overlap and endcap, deta = eta(SA) - eta(track at
the vertex), tracks pT > 2 GeV, prompt truth muons (production radius < 1 cm). Region = SA track finder.

Everything is computed from the same ntuples as studies/sa-match/2026-12-13-v5 and v5-more, with the definitions and
constants imported from code/analysis/sa_match.py (unchanged). The three SA associations of sa_match.py are re-done
here, line by line (the lines are cited), and checked per truth muon against the committed per_muon.csv:
  T  truth rule (sa_match.py lines 120-134): dR(SA, truth at the SA station) < 0.1. The decided truth match.
     It bounds |deta(SA, truth at vertex)| and |dphi(SA, truth at station)| below 0.1, so it cannot show tails.
  D  diagnostic association (lines 105-112): nearest SA in eta within 0.3, |dphi| < 1.0 to the truth muon at the vertex
     or at one of its stations. Loose in phi, used to see the dphi tail.
  P  phi-only association (lines 136-145): nearest SA in phi within 0.05 of the truth at the SA station, with
     |deta(SA, truth at vertex)| < 0.5. Loose in eta, used to see the deta tail (step 5b).
  PW the same as P with |deta| < 1.0 (sensitivity made for these plots only, not a decided definition), to see whether
     anything lies between 0.5 and 1.0 in the barrel.
usage: sa_window_plots.py <outdir>     (cmsenv python; reads ntuples, writes PNG, PDF, CSV, check.txt)
"""
import sys, os, csv
import numpy as np
import awkward as ak
import uproot
sys.path.insert(0, os.path.expanduser('~/csa28/exchange/muhlt/code/analysis'))
assert 'WIN_DETA_BARREL' not in os.environ and 'SA_TRUTH_DR' not in os.environ and os.environ.get('SA_LIST', 'l1sa') == 'l1sa'
import sa_match as S
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.stats import beta

V7, V8 = '/ceph/users/yagil/muhlt/probe-v7/', '/ceph/users/yagil/muhlt/probe-v8/'
REPO = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match/')
# sample, reference study (per_muon.csv, summary.txt), ntuples in the order of the reference run
SAMPLES = [
    ('SingleMuPt10', '2026-12-13-v5/singlemupt10', [V7 + 'singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root',
                                                    V7 + 'singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root']),
    ('SingleMuPt100', '2026-12-13-v5-more/singlemupt100', [V8 + 'singlemupt100-pre5-pu200-d128-f1to3/probe_numEvent300.root',
                                                           V8 + 'singlemupt100-pre5-pu200-d128-f4to5/probe_numEvent200.root']),
    ('ZMM', '2026-12-13-v5/zmm', [V7 + 'zmm-pre5-pu200-d128-f1to3/probe_numEvent300.root',
                                  V7 + 'zmm-pre5-pu200-d128-f4to5/probe_numEvent200.root']),
    ('TTbar', '2026-12-13-v5/ttbar', [V7 + 'ttbar-pre5-pu200-d128-f2/probe_numEvent100.root',
                                      V7 + 'ttbar-pre5-pu200-d128-f3/probe_numEvent100.root']),
    ('BsToMuMu', '2026-12-13-v5-more/bstomumu', [V8 + 'bstomumu-pre5-pu200-d128-f1/probe_numEvent100.root',
                                                 V8 + 'bstomumu-pre5-pu200-d128-f2/probe_numEvent100.root']),
]
# categorical slots 1, 2, 3, 6, 7 of the dataviz reference palette, each sample also has its own marker
COL = {'SingleMuPt10': '#257de0', 'SingleMuPt100': '#f47230', 'ZMM': '#00b894', 'TTbar': '#008a17', 'BsToMuMu': '#6a4ce2'}
MRK = {'SingleMuPt10': 'o', 'SingleMuPt100': 's', 'ZMM': '^', 'TTbar': 'D', 'BsToMuMu': 'v'}
REG = {'bmtf': 'barrel (BMTF SA, MB1)', 'omtf': 'overlap (OMTF SA, ME2)', 'emtf': 'endcap (EMTF SA, ME2)'}
REG_KEYS = ['bmtf', 'omtf', 'emtf']
WIN_E = {'bmtf': S.WIN_DETA[0], 'omtf': S.WIN_DETA[1], 'emtf': S.WIN_DETA[3]}
WIN_P = S.WIN_DPHI
COND = 'CMSSW_20_1_0_pre5, PU200, D128. Prompt truth muons (production r < 1 cm), truth pT > 2 GeV, tracks pT > 2 GeV.'
LOWN = 5  # bins or points with fewer entries than this are drawn open and called low count


def assoc(e, t, sa, ref, pw_eta):
    """The SA associations of sa_match.py for truth muon t (copied, line numbers of sa_match.py in comments)."""
    # D, lines 105-112
    best, bde = -1, S.SA_DETA
    for j in range(len(sa['pt'])):
        if sa['pt'][j] <= 0:
            continue
        de = abs(sa['eta'][j] - ref['vtx'][0])
        close = any(abs(S.dphi(sa['phi'][j], ref[s][1])) < S.SA_DPHI_LOOSE for s in S.REFS if ref[s][0] > -900)
        if de < bde and close:
            best, bde = j, de
    # T, lines 120-134
    tbest, tdr, nrule = -1, S.SA_TRUTH_DR, 0
    for j in range(len(sa['pt'])):
        if sa['pt'][j] <= 0:
            continue
        dmin = np.inf
        stations = S.REF_OF_TF[int(sa['tf'][j])]
        if stations == ['dt1'] and ref['dt1'][0] < -900:
            stations = ['dt2']
        for st in stations:
            if ref[st][0] > -900:
                dmin = min(dmin, float(np.hypot(sa['eta'][j] - ref['vtx'][0], S.dphi(sa['phi'][j], ref[st][1]))))
        if dmin < S.SA_TRUTH_DR:
            nrule += 1
            if dmin < tdr:
                tbest, tdr = j, dmin
    # P, lines 136-145, with the eta bound as argument (0.5 in sa_match.py)
    def phi_only(eta_max):
        pbest, bp = -1, 0.05
        for j in range(len(sa['pt'])):
            if sa['pt'][j] <= 0 or abs(sa['eta'][j] - ref['vtx'][0]) >= eta_max:
                continue
            stations = S.REF_OF_TF[int(sa['tf'][j])]
            if stations == ['dt1'] and ref['dt1'][0] < -900:
                stations = ['dt2']
            for st in stations:
                if ref[st][0] > -900 and abs(S.dphi(sa['phi'][j], ref[st][1])) < bp:
                    pbest, bp = j, abs(S.dphi(sa['phi'][j], ref[st][1]))
        return pbest
    return best, tbest, nrule, phi_only(0.5), phi_only(pw_eta)


def run_sample(name, refdir, files):
    a = ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in files])
    ref_rows = list(csv.DictReader(open(os.path.join(REPO, refdir, 'per_muon.csv'))))
    mu, nb, chk = [], [], {'rows': 0, 'mismatch': 0, 'first': []}
    k = 0
    for ie, e in enumerate(a):
        sk = np.asarray(e[f'{S.SA}_kind']) == 0
        sa = {c: np.asarray(e[f'{S.SA}_{c}'])[sk] for c in ('pt', 'eta', 'phi', 'tf')}
        tpt, tet, tph = np.asarray(e.trk_pt), np.asarray(e.trk_eta), np.asarray(e.trk_phi)
        surf = {s: np.asarray(e[f'trk_{s}_phi']) for s in ('mb1', 'me2')}
        for t in range(len(e.tp_pt)):
            pt = float(e.tp_pt[t])
            if pt <= S.TP_PT_MIN:
                continue
            ref = {'vtx': (float(e.tp_eta[t]), float(e.tp_phi[t]))}
            for s in S.REFS[1:]:
                ref[s] = (float(e[f'tp_{s}_eta'][t]), float(e[f'tp_{s}_phi'][t]))
            best, tbest, nrule, pbest, pwbest = assoc(e, t, sa, ref, 1.0)
            jt = int(e.tp_trk[t])
            r = dict(sample=name, event=ie, tp_pt=pt, tp_eta=ref['vtx'][0], tp_r=float(np.hypot(e.tp_vx[t], e.tp_vy[t])),
                     tp_trk=jt, trk_pt=float(tpt[jt]) if jt >= 0 else np.nan)
            # per association: region, deta and dphi of the true track at the SA surface (nan if not available)
            for lab, j in (('T', tbest), ('D', best), ('P', pbest), ('PW', pwbest)):
                r[f'{lab}_tf'], r[f'{lab}_de'], r[f'{lab}_dp'], r[f'{lab}_trkok'] = '', np.nan, np.nan, 0
                if j < 0:
                    continue
                tf = int(sa['tf'][j]); r[f'{lab}_tf'] = S.TF_NAME[tf]
                if jt < 0:
                    continue
                sp = surf[S.SURF_OF_TF[tf]]
                r[f'{lab}_trkok'] = int(tpt[jt] > S.TRK_PT_MIN and sp[jt] > -900)
                if sp[jt] > -900:
                    r[f'{lab}_de'] = float(sa['eta'][j] - tet[jt]); r[f'{lab}_dp'] = float(S.dphi(sa['phi'][j], sp[jt]))
            # tracks around the T and the P and PW SA: all tracks pT > 2 with a surface position (the true one flagged)
            for lab, j in (('T', tbest), ('P', pbest), ('PW', pwbest)):
                if j < 0 or jt < 0:
                    continue
                tf = int(sa['tf'][j]); sp = surf[S.SURF_OF_TF[tf]]
                ok = (tpt > S.TRK_PT_MIN) & (sp > -900)
                idx = np.nonzero(ok)[0]
                dE = sa['eta'][j] - tet[idx]; dP = S.dphi(sa['phi'][j], sp[idx])
                nb.append((lab, len(mu), idx == jt, dE, dP))
            # check against the committed per_muon.csv of the reference run
            rr = ref_rows[k]; k += 1
            chk['rows'] += 1
            mine = dict(event=ie, sa=best, t_sa=tbest, t_nsa=nrule)
            if tbest >= 0 and jt >= 0:
                tf = int(sa['tf'][tbest]); sp = surf[S.SURF_OF_TF[tf]]
                ok = (tpt > S.TRK_PT_MIN) & (sp > -900)
                inw = ok & (np.abs(sa['eta'][tbest] - tet) < S.WIN_DETA[tf]) & (np.abs(S.dphi(sa['phi'][tbest], sp)) < S.WIN_DPHI)
                mine['w_true_in'] = float(inw[jt]); mine['w_ntrk'] = float(inw.sum())
            if pbest >= 0 and jt >= 0 and tpt[jt] > S.TRK_PT_MIN:
                tf = int(sa['tf'][pbest]); spj = surf[S.SURF_OF_TF[tf]][jt]
                if spj > -900:
                    mine['p_true_in'] = float(abs(sa['eta'][pbest] - tet[jt]) < S.WIN_DETA[tf] and abs(S.dphi(sa['phi'][pbest], spj)) < S.WIN_DPHI)
            bad = []
            for c in ('event', 'sa', 't_sa', 't_nsa', 'w_true_in', 'w_ntrk', 'p_true_in'):
                x = float(rr[c]) if rr[c] not in ('', 'nan') else np.nan
                y = float(mine.get(c, np.nan))
                if not ((np.isnan(x) and np.isnan(y)) or x == y):
                    bad.append(f'{c} ref {x} here {y}')
            if abs(float(rr['tp_pt']) - pt) > 1e-4:
                bad.append('tp_pt')
            if bad:
                chk['mismatch'] += 1
                if len(chk['first']) < 5:
                    chk['first'].append(f'event {ie} truth {t}: ' + '; '.join(bad))
            mu.append(r)
    chk['ref_rows'] = len(ref_rows)
    return len(a), mu, nb, chk


def cp(k, n, cl=0.683):
    if n == 0:
        return np.nan, np.nan
    lo = beta.ppf((1 - cl) / 2, k, n - k + 1) if k > 0 else 0.0
    hi = beta.ppf(1 - (1 - cl) / 2, k + 1, n - k) if k < n else 1.0
    return lo, hi


def stamp(fig, text):
    fig.text(0.5, 0.995, text, ha='center', va='top', fontsize=9, wrap=True)


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    NEV, MU, NB, CHK = {}, {}, {}, {}
    for name, refdir, files in SAMPLES:
        NEV[name], MU[name], NB[name], CHK[name] = run_sample(name, refdir, files)
    log = []
    for name, refdir, files in SAMPLES:
        c = CHK[name]
        log.append(f'{name}: {NEV[name]} events, files {", ".join(files)}; reference {refdir}/per_muon.csv: '
                   f'{c["rows"]} truth muons here vs {c["ref_rows"]} there, {c["mismatch"]} with a differing value '
                   f'(columns event, sa, t_sa, t_nsa, w_true_in, w_ntrk, p_true_in, tp_pt)')
        log += ['   ' + x for x in c['first']]
    ev = {n: f'{n} {NEV[n]} ev' for n in NEV}
    names = [s[0] for s in SAMPLES]

    # per-muon table
    with open(os.path.join(outdir, 'per_muon_assoc.csv'), 'w', newline='') as f:
        rows = [r for n in names for r in MU[n]]
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    # tracks near the SA (|dphi| < 0.5 or |deta| < 1.0 is not required: kept if |dphi| < 0.5), per association
    with open(os.path.join(outdir, 'tracks_near_sa.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['sample', 'assoc', 'muon_row', 'region', 'is_true_track', 'deta', 'dphi'])
        for n in names:
            for lab, im, istrue, dE, dP in NB[n]:
                keep = np.abs(dP) < 0.5
                for a1, b1, c1 in zip(istrue[keep], dE[keep], dP[keep]):
                    w.writerow([n, lab, im, MU[n][im][f'{lab}_tf'], int(a1), f'{b1:.5f}', f'{c1:.5f}'])

    def prompt(r):
        return r['tp_r'] < 1.0

    # population T used for neighbours and for the step 5 numbers: prompt, T SA, true track exists
    def popT(n, reg):
        out = []
        for lab, im, istrue, dE, dP in NB[n]:
            r = MU[n][im]
            if lab == 'T' and prompt(r) and r['T_tf'] == reg:
                out.append((r, istrue, dE, dP))
        return out

    # ---------------- Plot 1: dphi and deta, true track against the other tracks, N-1 -------------------------------
    H = []  # histogram table
    for var in ('dphi', 'deta'):
        fig, axs = plt.subplots(5, 3, figsize=(16, 19), sharex='col')
        for ir, n in enumerate(names):
            for ic, reg in enumerate(REG_KEYS):
                ax = axs[ir, ic]
                if var == 'dphi':
                    lim, bw, cut, other = 0.4, 0.01, WIN_P, WIN_E[reg]
                else:
                    lim = 1.0 if reg == 'bmtf' else 0.4
                    bw = 0.025 if reg == 'bmtf' else 0.01
                    cut, other = WIN_E[reg], WIN_P
                bins = np.arange(-lim, lim + bw / 2, bw)
                ctr = 0.5 * (bins[1:] + bins[:-1])
                sig, oth, nsig_all, nsig_other_out = [], [], 0, 0
                nmu = 0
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
                # loose association for the true track: D for dphi, P for deta, same N-1 cut
                lab = 'D' if var == 'dphi' else 'P'
                lv = np.array([r[f'{lab}_dp' if var == 'dphi' else f'{lab}_de'] for r in MU[n]
                               if prompt(r) and r[f'{lab}_tf'] == reg and r[f'{lab}_trkok'] == 1
                               and abs(r[f'{lab}_de' if var == 'dphi' else f'{lab}_dp']) < other])
                cl, ul, ol = h(lv)
                ax.stairs(co, bins, fill=True, color='#b0b0b0', alpha=0.7,
                          label=f'other tracks pT>2 (N-1): {len(oth)}, under {uo}, over {oo}')
                ax.stairs(cl, bins, color=COL[n], ls='--', lw=1.2,
                          label=f'true track, loose assoc. {lab}: {len(lv)}, under {ul}, over {ol}')
                filled = cs >= LOWN
                nz = cs > 0
                ax.errorbar(ctr[nz & filled], cs[nz & filled], yerr=np.sqrt(cs[nz & filled]), fmt=MRK[n], color=COL[n], ms=5,
                            label=f'true track, truth-matched SA: {len(sig)} of {nsig_all} (out of other cut {nsig_other_out}), under {us}, over {os_}')
                ax.errorbar(ctr[nz & ~filled], cs[nz & ~filled], yerr=np.sqrt(cs[nz & ~filled]), fmt=MRK[n], mfc='white',
                            color=COL[n], ms=5)
                empty = co == 0
                ax.plot(ctr[empty], np.full(empty.sum(), 0.6), 'x', color='#666666', ms=3)
                ax.axvline(-cut, color='#c00000', lw=1.2); ax.axvline(cut, color='#c00000', lw=1.2)
                ax.set_yscale('log'); ax.set_ylim(0.4, max(10, co.max() * 30, cs.max() * 30))
                ax.set_xlim(bins[0], bins[-1])
                ax.legend(fontsize=6.5, loc='upper left', title=f'{ev[n]}, {REG[reg]}, {nmu} SA', title_fontsize=7)
                if ir == 4:
                    ax.set_xlabel('dphi = phi(SA) - phi(track at SA surface) [rad]' if var == 'dphi' else 'deta = eta(SA) - eta(track at vertex)')
                if ic == 0:
                    ax.set_ylabel('tracks per bin')
                for i in range(len(ctr)):
                    H.append([var, n, reg, f'{bins[i]:.4f}', f'{bins[i + 1]:.4f}', int(cs[i]), int(cl[i]), int(co[i])])
                H.append([var, n, reg, 'underflow', '', us, ul, uo]); H.append([var, n, reg, 'overflow', '', os_, ol, oo])
        otxt = (f'|deta| < {WIN_E["bmtf"]} barrel, {WIN_E["omtf"]} elsewhere' if var == 'dphi' else f'|dphi| < {WIN_P}')
        stamp(fig, f'{"dphi between the L1 SA muon and general tracks at the SA surface" if var == "dphi" else "deta between the L1 SA muon and general tracks (track eta at the vertex)"}. Red lines, the cut |{var}| < '
                   f'{WIN_P if var == "dphi" else "0.5 barrel, 0.1 overlap and endcap"}. Every track shown passes the other cut ({otxt}), N-1.\n'
                   f'Points, true track of the truth-matched SA (dR < 0.1 at its station, open marker below {LOWN} per bin). Dashed, true track of the '
                   f'loosely associated SA ({"D: nearest in eta within 0.3, |dphi| < 1" if var == "dphi" else "P: nearest in phi within 0.05, |deta| < 0.5"}). '
                   f'Grey, all other tracks around the truth-matched SA, x = empty bin.\n'
                   f'First and last bins hold under- and overflow. Region = SA track finder. {COND} Not independently checked.')
        fig.tight_layout(rect=(0, 0, 1, 0.955))
        for ext in ('png', 'pdf'):
            fig.savefig(os.path.join(outdir, f'p1_{var}_true_vs_other.{ext}'), dpi=90)
        plt.close(fig)
    with open(os.path.join(outdir, 'p1_hist.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['variable', 'sample', 'region', 'bin_lo', 'bin_hi', 'true_track_T', 'true_track_loose', 'other_tracks'])
        w.writerows(H)

    # ---------------- Plot 2: efficiency and mean tracks inside versus the cut value ------------------------------
    S2 = []
    scans = {'dphi': np.round(np.arange(0.01, 0.2001, 0.005), 4),
             'deta_b': np.round(np.concatenate([np.arange(0.05, 1.0001, 0.025), [99.]]), 4),
             'deta_e': np.round(np.arange(0.01, 0.3001, 0.005), 4)}
    fig, axs = plt.subplots(2, 6, figsize=(26, 10))
    cols = [('dphi', 'bmtf'), ('dphi', 'omtf'), ('dphi', 'emtf'), ('deta', 'bmtf'), ('deta', 'omtf'), ('deta', 'emtf')]
    for ic, (var, reg) in enumerate(cols):
        sc = scans['dphi'] if var == 'dphi' else (scans['deta_b'] if reg == 'bmtf' else scans['deta_e'])
        xs = np.where(sc > 50, 1.1, sc)
        chosen = WIN_P if var == 'dphi' else WIN_E[reg]
        for n in names:
            # N-1: denominator = loosely associated SA in this region whose true track has pT > 2, reaches the surface and
            # passes the other cut at its chosen value. Barrel deta scan uses PW (phi-only, |deta| < 1.0) so that the
            # point "no eta cut" is not bounded by the 0.5 of P.
            lab = 'D' if var == 'dphi' else ('PW' if reg == 'bmtf' else 'P')
            rs0 = [r for r in MU[n] if prompt(r) and r[f'{lab}_tf'] == reg and r['tp_trk'] >= 0]
            nbad = sum(1 for r in rs0 if r[f'{lab}_trkok'] != 1)
            if var == 'dphi':
                rs = [r for r in rs0 if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_de']) < WIN_E[reg]]
            else:
                rs = [r for r in rs0 if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_dp']) < WIN_P]
            nout = len(rs0) - nbad - len(rs)
            N = len(rs)
            eff, effk, meanT, NT = [], [], [], 0
            T = popT(n, reg); NT = len(T)
            for c in sc:
                ce, cpp = (WIN_E[reg], c) if var == 'dphi' else (c, WIN_P)
                kk = sum(1 for r in rs if abs(r[f'{lab}_de']) < ce and abs(r[f'{lab}_dp']) < cpp)
                effk.append(kk); eff.append(kk / N if N else np.nan)
                nin = [int(((np.abs(dE) < ce) & (np.abs(dP) < cpp)).sum()) for r, istrue, dE, dP in T]
                meanT.append(np.mean(nin) if NT else np.nan)
                lo, hi = cp(kk, N)
                S2.append([var, reg, n, lab, f'{c:g}', kk, N, f'{lo:.4f}', f'{hi:.4f}', NT, f'{meanT[-1]:.4f}', nbad, nout])
            ma = MRK[n]
            low = N < LOWN
            axs[0, ic].plot(xs, eff, marker=ma, ms=4, color=COL[n], mfc='white' if low else COL[n], lw=1.2,
                            label=f'{n}: {lab} {effk[list(sc).index(chosen)]}/{N}; left out {nbad}+{nout}')
            axs[1, ic].plot(xs, meanT, marker=ma, ms=4, color=COL[n], mfc='white' if NT < LOWN else COL[n], lw=1.2,
                            label=f'{ev[n]}: T N={NT}, at cut {meanT[list(sc).index(chosen)]:.2f}')
        for row in (0, 1):
            ax = axs[row, ic]
            ax.axvline(chosen, color='#c00000', lw=1.2)
            ax.set_xlabel(f'cut on |{var}|' + ('  (point at 1.1 = no eta cut)' if (var == 'deta' and reg == 'bmtf') else ''))
            ax.legend(fontsize=6.5, loc='lower right' if row == 0 else 'upper left', title=('at chosen cut k/N; left out: no valid true track + outside other cut' if row == 0 else 'mean at chosen cut'), title_fontsize=6)
            ax.set_title(f'{REG[reg]}, other cut fixed', fontsize=9)
        axs[0, ic].set_ylim(0, 1.05); axs[1, ic].set_ylim(0, None)
        if var == 'deta' and reg == 'bmtf':
            for row in (0, 1):
                axs[row, ic].axvline(0.2, color='#888888', ls=':', lw=1.2)
                axs[row, ic].axvspan(0.38, 0.58, color='#dddddd', alpha=0.6, lw=0)
    axs[0, 0].set_ylabel('fraction of truth muons whose true track is inside both cuts')
    axs[1, 0].set_ylabel('mean number of tracks (pT > 2) inside both cuts, per SA')
    stamp(fig, 'Why the cut values. Top, N-1 efficiency: fraction of prompt truth muons whose true track is inside the cut, among those with an SA in that region '
               'and a true track (pT > 2, on the surface) that passes the other cut at its chosen value (red line = chosen). Muons left out are counted in the legend.\n'
               'Loose associations so that the SA is not selected by the cut itself: dphi scans use D (nearest SA in eta within 0.3, |dphi| < 1), '
               'deta scans use P (nearest SA in phi within 0.05, |deta| < 0.5), barrel deta PW (same, |deta| < 1.0). Bottom, mean number of tracks inside, around the truth-matched SA (T, dR < 0.1), true track included.\n'
               'Barrel deta: dotted 0.2 (earlier window), grey band 0.38-0.58 = eta extent of one DT wheel seen from MB1 (nominal z edges), point at '
               f'1.1 = no eta cut. Open markers, fewer than {LOWN} muons. {COND} Not independently checked.')
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(outdir, f'p2_scan_eff_ntrk.{ext}'), dpi=80)
    plt.close(fig)
    with open(os.path.join(outdir, 'p2_scan.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['variable', 'region', 'sample', 'assoc', 'cut', 'true_inside_k', 'N', 'cp68_lo', 'cp68_hi', 'N_T', 'mean_tracks_inside_T', 'excluded_no_valid_true_track', 'excluded_outside_other_cut'])
        w.writerows(S2)

    # ---------------- Plot 3: barrel deta, losses at 0.2, 0.5 and no eta cut --------------------------------------
    S3 = []
    fig, axs = plt.subplots(1, 3, figsize=(21, 6.8))
    bins = np.arange(0, 1.0001, 0.025)
    for n in names:
        for lab, ls in (('P', '-'), ('PW', '--')):
            rs = [r for r in MU[n] if prompt(r) and r[f'{lab}_tf'] == 'bmtf' and r['tp_trk'] >= 0]
            v = np.array([abs(r[f'{lab}_de']) for r in rs if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_dp']) < WIN_P])
            N = len(rs)
            c, _ = np.histogram(np.clip(v, 0, 0.9999), bins=bins)
            k02, k05, kall = int((v < 0.2).sum()), int((v < 0.5).sum()), len(v)
            if lab == 'P':
                axs[0].stairs(c, bins, color=COL[n], lw=1.4, ls=ls,
                              label=f'{ev[n]}: N={N}; above 0.2: {kall - k02}, above 0.5: {kall - k05}')
            else:
                axs[0].stairs(c, bins, color=COL[n], lw=1.0, ls=ls,
                              label=f'   assoc. |deta|<1.0: N={N}; above 0.2: {kall - k02}, above 0.5: {kall - k05}, >1.0: {int((v >= 1.0).sum())}')
            for i in range(len(c)):
                S3.append(['hist', n, lab, f'{bins[i]:.3f}', f'{bins[i + 1]:.3f}', int(c[i]), '', '', ''])
            # efficiency and mean tracks around the same SA for 0.2, 0.5, none
            NBn = [(MU[n][im], istrue, dE, dP) for lab2, im, istrue, dE, dP in NB[n]
                   if lab2 == lab and prompt(MU[n][im]) and MU[n][im][f'{lab}_tf'] == 'bmtf']
            pts = []
            for ce in (0.2, 0.5, 99.):
                kk = sum(1 for r in rs if r[f'{lab}_trkok'] == 1 and abs(r[f'{lab}_de']) < ce and abs(r[f'{lab}_dp']) < WIN_P)
                mt = np.mean([int(((np.abs(dE) < ce) & (np.abs(dP) < WIN_P)).sum()) for r, it, dE, dP in NBn]) if NBn else np.nan
                lo, hi = cp(kk, N)
                pts.append((ce, kk, N, mt, lo, hi))
                S3.append(['window', n, lab, f'{ce:g}', '', kk, N, f'{mt:.4f}', f'{lo:.4f}-{hi:.4f}'])
            ax = axs[1] if lab == 'P' else axs[2]
            ax.errorbar([p[3] for p in pts], [p[1] / p[2] if p[2] else np.nan for p in pts],
                        yerr=[[p[1] / p[2] - p[4] if p[2] else 0 for p in pts], [p[5] - p[1] / p[2] if p[2] else 0 for p in pts]],
                        marker=MRK[n], color=COL[n], lw=1.2, ms=6, capsize=2,
                        label=f'{ev[n]}: ' + ', '.join(f'{"none" if p[0] > 50 else p[0]}: {p[1]}/{p[2]}, {p[3]:.2f} trk' for p in pts))
            for p in pts:
                if p[2]:
                    ax.annotate('none' if p[0] > 50 else f'{p[0]}', (p[3], p[1] / p[2]), textcoords='offset points', xytext=(4, -10), fontsize=7)
    axs[0].axvline(0.2, color='#888888', ls=':', lw=1.4); axs[0].axvline(0.5, color='#c00000', lw=1.2)
    axs[0].axvspan(0.38, 0.58, color='#dddddd', alpha=0.6, lw=0)
    axs[0].set_yscale('log'); axs[0].set_ylim(0.5, None); axs[0].set_xlim(0, 1.0)
    axs[0].set_xlabel('|deta| = |eta(SA) - eta(true track at vertex)|, barrel SA (last bin holds overflow)')
    axs[0].set_ylabel('truth muons per bin'); axs[0].legend(fontsize=6.5, loc='upper right')
    axs[0].set_title('true track |deta|, phi-only associated SA, |dphi| < 0.08', fontsize=9)
    for ax, t in ((axs[1], 'phi-only association P (|deta| < 0.5, step 5b)'), (axs[2], 'phi-only association widened to |deta| < 1.0 (sensitivity)')):
        ax.set_xlabel('mean number of tracks (pT > 2) inside the window, per SA')
        ax.set_ylabel('fraction of truth muons with the true track inside'); ax.set_title(t + '. Window |deta| < 0.2, 0.5, none; |dphi| < 0.08', fontsize=9)
        ax.legend(fontsize=6.5, loc='lower right'); ax.set_ylim(0.85, 1.01)
    stamp(fig, 'Barrel deta window. Left, |deta| of the true track for barrel SA muons found by phi only (solid: |deta(SA, truth)| < 0.5 as in step 5b; '
               'dashed: widened to 1.0). Dotted 0.2 = earlier window, red 0.5 = chosen, grey band = one DT wheel seen from MB1.\n'
               'Of the 31 muons above 0.5 in the dashed curves, 30 have no other SA (T, P and D find none), 24 at truth |eta| 0.78-0.97, see check.txt.\n'
               'Middle and right, efficiency against the number of tracks inside for |deta| < 0.2, < 0.5 and no eta cut, error bars Clopper-Pearson 68%. '
               f'{COND} Not independently checked.')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(outdir, f'p3_barrel_deta.{ext}'), dpi=90)
    plt.close(fig)
    with open(os.path.join(outdir, 'p3_barrel_deta.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['kind', 'sample', 'assoc', 'bin_lo_or_cut', 'bin_hi', 'count_or_k', 'N', 'mean_tracks_inside', 'cp68'])
        w.writerows(S3)

    # ---------------- Plot 4: BsToMuMu |dphi| versus truth pT --------------------------------------------------------
    n = 'BsToMuMu'
    rsall = [r for r in MU[n] if prompt(r)]
    fig, axs = plt.subplots(1, 2, figsize=(16, 6.5))
    ax = axs[0]
    S4 = []
    rm = {'bmtf': 'o', 'omtf': 's', 'emtf': '^'}
    rc = {'bmtf': '#257de0', 'omtf': '#f47230', 'emtf': '#00b894'}
    YMAX = 0.5
    for reg in REG_KEYS:
        for lab, filled in (('D', False), ('T', True)):
            rs = [r for r in rsall if r[f'{lab}_tf'] == reg and r['tp_trk'] >= 0 and not np.isnan(r[f'{lab}_dp'])]
            x = np.array([r['tp_pt'] for r in rs]); y = np.abs([r[f'{lab}_dp'] for r in rs])
            over = y > YMAX
            ax.scatter(x[~over], y[~over], marker=rm[reg], s=26 if filled else 50, facecolors=rc[reg] if filled else 'none',
                       edgecolors=rc[reg], lw=1.0,
                       label=f'{REG[reg]}, {"truth-matched SA (T)" if filled else "loose assoc. D"}: {len(rs)}, above {YMAX}: {int(over.sum())}')
            ax.scatter(x[over], np.full(over.sum(), YMAX * 0.98), marker=6, s=50, color=rc[reg])
            for r in rs:
                S4.append([lab, reg, f'{r["tp_pt"]:.3f}', f'{r["tp_eta"]:.3f}', f'{r[f"{lab}_dp"]:.5f}', f'{r[f"{lab}_de"]:.5f}', r[f'{lab}_trkok']])
    ax.axhline(WIN_P, color='#c00000', lw=1.2)
    ax.set_xscale('log'); ax.set_xlim(2, max(60, max(r['tp_pt'] for r in rsall) * 1.1)); ax.set_ylim(0, YMAX)
    ax.set_xlabel('truth muon pT [GeV]'); ax.set_ylabel('|dphi(SA, true track at SA surface)| [rad] (triangles at top: above 0.5)')
    ax.legend(fontsize=7, loc='upper right')
    # right: per pT bin, prompt truth muons in |eta| < 2.4, with a T SA, and with the true track inside the window
    ax = axs[1]
    pb = S.PT_BINS[:-1] + [60]
    lab_b = [f'({lo},{hi if hi < 60 else "inf"}]' for lo, hi in zip(S.PT_BINS[:-2], S.PT_BINS[1:-1])] + [f'(50,inf)']
    xs = np.arange(len(S.PT_BINS) - 1)
    rows4 = []
    for i, (lo, hi) in enumerate(zip(S.PT_BINS[:-1], S.PT_BINS[1:])):
        m = [r for r in rsall if lo < r['tp_pt'] <= hi and abs(r['tp_eta']) < 2.4]
        N = len(m)
        kT = sum(1 for r in m if r['T_tf'] != '')
        kTt = sum(1 for r in m if r['T_tf'] != '' and r['tp_trk'] >= 0)
        kin = sum(1 for r in m if r['T_tf'] != '' and r['T_trkok'] == 1 and abs(r['T_dp']) < WIN_P and abs(r['T_de']) < WIN_E[r['T_tf']])
        kD = sum(1 for r in m if r['D_tf'] != '' and r['tp_trk'] >= 0)
        kDin = sum(1 for r in m if r['D_tf'] != '' and r['D_trkok'] == 1 and abs(r['D_dp']) < WIN_P and abs(r['D_de']) < WIN_E[r['D_tf']])
        rows4.append((N, kT, kTt, kin, kD, kDin))
        S4.append(['bin', f'{lo}-{hi:g}', N, kT, kTt, kin, f'D {kD} {kDin}'])
    w_ = 0.27
    for j, (idx, lab, col) in enumerate(((1, 'truth-matched SA (T) / prompt muons |eta|<2.4', '#257de0'),
                                         (3, 'T SA with true track inside windows / prompt muons', '#f47230'),
                                         (5, 'D SA with true track inside windows / prompt muons', '#6a4ce2'))):
        for i, rw in enumerate(rows4):
            N, k = rw[0], rw[idx]
            if N == 0:
                ax.text(xs[i] + (j - 1) * w_, 0.02, 'no muons', rotation=90, fontsize=7, ha='center')
                continue
            lo, hi = cp(k, N)
            ax.bar(xs[i] + (j - 1) * w_, k / N, width=w_ * 0.9, color=col, alpha=1.0 if N >= LOWN else 0.35,
                   label=lab if i == 0 else None)
            ax.errorbar(xs[i] + (j - 1) * w_, k / N, yerr=[[k / N - lo], [hi - k / N]], color='#333333', capsize=2, lw=1)
            ax.text(xs[i] + (j - 1) * w_, min(hi, 1.0) + 0.02, f'{k}/{N}', ha='center', fontsize=7, rotation=90)
    ax.set_xticks(xs); ax.set_xticklabels(lab_b); ax.set_xlabel('truth muon pT bin [GeV]')
    ax.set_ylim(0, 1.25); ax.set_ylabel('fraction of prompt truth muons (Clopper-Pearson 68%)')
    ax.legend(fontsize=7, loc='upper left')
    stamp(fig, f'BsToMuMu {NEV[n]} events. Left, |dphi| between the L1 SA and the true track at the SA surface versus truth pT, filled = truth-matched '
               f'SA (T, dR < 0.1 at its station), open = loose association D (nearest SA in eta within 0.3, |dphi| < 1). Red line, cut 0.08.\n'
               f'Right, per truth pT bin, prompt truth muons with |eta| < 2.4: share with a truth-matched SA, and share whose true track is inside the '
               f'windows (faded bars: fewer than {LOWN} muons). {COND} Not independently checked.')
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    for ext in ('png', 'pdf'):
        fig.savefig(os.path.join(outdir, f'p4_bstomumu_dphi_vs_pt.{ext}'), dpi=90)
    plt.close(fig)
    with open(os.path.join(outdir, 'p4_bstomumu.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['assoc_or_bin', 'region_or_ptbin', 'tp_pt_or_N', 'tp_eta_or_kT', 'dphi_or_kT_with_track', 'deta_or_k_inside', 'trkok_or_D'])
        w.writerows(S4)

    # ---------------- numbers for the comparison with the v5 summaries --------------------------------------------
    for nm in names:
        for reg in REG_KEYS:
            T = popT(nm, reg)
            if not T:
                log.append(f'{nm} {reg}: no truth-matched SA'); continue
            ti = sum(int(((np.abs(dE) < WIN_E[reg]) & (np.abs(dP) < WIN_P))[it][0]) if it.any() else 0 for r, it, dE, dP in T)
            nin = np.array([int(((np.abs(dE) < WIN_E[reg]) & (np.abs(dP) < WIN_P)).sum()) for r, it, dE, dP in T])
            nT = sum(1 for r in MU[nm] if prompt(r) and r['T_tf'] == reg and r['tp_trk'] >= 0)
            pr = [r for r in MU[nm] if prompt(r) and r['P_tf'] == reg and r['P_trkok'] == 1]
            pin = sum(1 for r in pr if abs(r['P_de']) < WIN_E[reg] and abs(r['P_dp']) < WIN_P)
            log.append(f'{nm} {reg}: step 5 true inside {ti}/{nT}; tracks inside mean {nin.mean():.2f}, max {nin.max()}, '
                       f'more than 1: {int((nin > 1).sum())}; step 5b {pin}/{len(pr)}')
    # barrel SA found in phi (|dphi| < 0.08 to the true track) with |deta| >= 0.5: does the muon have any other SA match
    for nm in names:
        x = [r for r in MU[nm] if prompt(r) and r['PW_tf'] == 'bmtf' and r['PW_trkok'] == 1 and abs(r['PW_dp']) < WIN_P and abs(r['PW_de']) >= 0.5]
        log.append(f'{nm}: barrel SA with |dphi| < 0.08 and 0.5 <= |deta| < 1.0 to the true track (PW): {len(x)}; of these with a T SA {sum(1 for r in x if r["T_tf"] != "")}, '
                   f'with a P SA {sum(1 for r in x if r["P_tf"] != "")}, with a D SA {sum(1 for r in x if r["D_tf"] != "")}; truth |eta| '
                   + ' '.join(f'{abs(r["tp_eta"]):.2f}' for r in x))
    txt = '\n'.join(log)
    print(txt)
    open(os.path.join(outdir, 'check.txt'), 'w').write(txt + '\n')


if __name__ == '__main__':
    main(sys.argv[1])
