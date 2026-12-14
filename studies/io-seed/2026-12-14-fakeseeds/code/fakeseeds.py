#!/usr/bin/env python3
"""muhlt io-seed fake seeds (14 Dec 2026). L1 tracker muons that match no signal muon, against those of prompt muons.

Goal: what the L1 tracker muons with no signal truth muon ("fake seeds") are, and which stored L1 quantities separate
them from L1 tracker muons of real prompt muons. Descriptive only. No cut is chosen here.

Classes of L1 tracker muon (l1tk_*), by the ntuple's L1 track truth link l1tk_tp (index into tp_, signal muons only):
  real   l1tk_tp >= 0 and that truth muon is a denominator muon: tp_pt > 2, |tp_eta| < 2.4, sqrt(vx^2+vy^2) < 1 cm.
         Every l1tk pointing to such a muon is real (duplicates included, counted in column n_same_tp).
  fake   l1tk_tp == -1 (no signal truth muon). Split by the pdgId of the L1 track's truth particle l1tk_tp_pdg
         (0 = no truth particle).
  sigother  l1tk_tp >= 0 but the truth muon is outside the denominator. Counted in tables, not in the plots.
Region by the seed's own |l1tk_eta|: barrel < 0.83, overlap 0.83-1.24, endcap 1.24-2.4 (> 2.4 kept as 'beyond').
L1 pT bins 2-5, 5-10, 10-20, > 20 GeV (a bin < 2 is kept so nothing is dropped).
Cone (A. Yagil 14 Dec, L1 tracker muon cone dR < 0.02 at the origin): general tracks trk_pt > 2 with
  dR(l1tk eta/phi, trk eta/phi) < 0.02.
L1 track among the general tracks [choice, no stored link]: a cone track with the same charge and
  0.75 < trk_pt / l1tk_pt < 1.33. The nearest such track in dR is 'the L1 track'. Checked on real seeds against the
  truth-matched own track tp_trk (columns own_in_cone, found_is_own).
Stations per track: number of distinct DT/CSC (det 1, 2) stations with at least one io_ segment, |io_seg_dx| < 50 cm
  (the ntuple's matching window), keyed by io_ch_trk, as in studies/io-match/2026-12-14-y-conditions load().
Near a real muon: dR at the origin from a fake seed to the nearest real seed, to the nearest denominator truth muon
  (tp_eta, tp_phi) and to the nearest stored signal truth muon of any kind.
Diagnostic using truth: dz_sig = l1tk_z0 - tp_vz of the first stored signal truth muon (signal vertex z).
usage: fakeseeds.py <outdir> <label>=<probe.root> [...]
"""
import sys, os
import numpy as np, awkward as ak, uproot, pandas as pd
from scipy.stats import beta

TP_PT, TP_ETA, TP_R = 2.0, 2.4, 1.0
CONE, TRK_PT = 0.02, 2.0
PTR_LO, PTR_HI = 0.75, 1.33
DX_WIN = 50.0
REG_EDGES = (0.83, 1.24, 2.4)
PT_EDGES = [0, 2, 5, 10, 20, 1e9]
PT_LABEL = ['<2', '2-5', '5-10', '10-20', '>20']
BR = ['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_vz', 'tp_trk',
      'trk_pt', 'trk_eta', 'trk_phi', 'trk_q', 'trk_tp',
      'l1tk_pt', 'l1tk_eta', 'l1tk_phi', 'l1tk_q', 'l1tk_z0', 'l1tk_d0', 'l1tk_qual', 'l1tk_nst', 'l1tk_tp', 'l1tk_tp_pdg',
      'io_ch_trk', 'io_ch_det', 'io_ch_st', 'io_seg_ch', 'io_seg_dx']


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def region(ae):
    return 'barrel' if ae < REG_EDGES[0] else ('overlap' if ae < REG_EDGES[1] else ('endcap' if ae < REG_EDGES[2] else 'beyond'))


def ptbin(pt):
    for i in range(len(PT_LABEL)):
        if PT_EDGES[i] <= pt < PT_EDGES[i + 1]:
            return PT_LABEL[i]
    return 'nan'


def pdgcls(p):
    a = abs(int(p))
    return {0: 'noTP', 13: 'muon', 211: 'pion', 321: 'kaon', 2212: 'proton', 11: 'electron'}.get(a, 'other')


def cp(k, n, cl=0.6827):
    if n == 0:
        return (np.nan, np.nan)
    a = (1 - cl) / 2
    return (0.0 if k == 0 else beta.ppf(a, k, n - k + 1), 1.0 if k == n else beta.ppf(1 - a, k + 1, n - k))


def load(lab, fn):
    a = uproot.open(fn)['probe/t'].arrays(BR, library='np')
    nev = len(a['evt'])
    rows = []
    nwarn = 0
    for ie in range(nev):
        e = {k: a[k][ie] for k in BR}
        tpt, teta, tphi, tq = (np.asarray(e[k], float) for k in ('trk_pt', 'trk_eta', 'trk_phi', 'trk_q'))
        ntrk = len(tpt)
        # stations per track
        nst_trk = np.zeros(ntrk, int)
        if len(e['io_seg_ch']):
            ch = np.asarray(e['io_seg_ch'], int)
            ok = np.abs(np.asarray(e['io_seg_dx'], float)) < DX_WIN
            ctrk = np.asarray(e['io_ch_trk'], int)[ch][ok]
            cdet = np.asarray(e['io_ch_det'], int)[ch][ok]
            cst = np.asarray(e['io_ch_st'], int)[ch][ok]
            m = (cdet == 1) | (cdet == 2)
            for t_ in set(zip(ctrk[m], cdet[m], cst[m])):
                if 0 <= t_[0] < ntrk:
                    nst_trk[t_[0]] += 1
                else:
                    nwarn += 1
        # truth
        tp_pt, tp_eta, tp_phi = (np.asarray(e[k], float) for k in ('tp_pt', 'tp_eta', 'tp_phi'))
        tp_r = np.hypot(np.asarray(e['tp_vx'], float), np.asarray(e['tp_vy'], float))
        prompt = (tp_pt > TP_PT) & (np.abs(tp_eta) < TP_ETA) & (tp_r < TP_R)
        zsig = float(e['tp_vz'][0]) if len(e['tp_vz']) else np.nan
        tp_trk = np.asarray(e['tp_trk'], int)
        # seeds
        lpt, leta, lphi = (np.asarray(e[k], float) for k in ('l1tk_pt', 'l1tk_eta', 'l1tk_phi'))
        ltp = np.asarray(e['l1tk_tp'], int)
        isreal = np.array([t >= 0 and prompt[t] for t in ltp], bool)
        sel = tpt > TRK_PT
        for j in range(len(lpt)):
            t = int(ltp[j])
            cls = 'real' if isreal[j] else ('fake' if t < 0 else 'sigother')
            dr = np.hypot(teta - leta[j], dphi(tphi, lphi[j]))
            incone = sel & (dr < CONE)
            ic = np.where(incone)[0]
            r = dict(sample=lab, ev=ie, evt=int(e['evt']), seed=j, cls=cls, pdg=int(e['l1tk_tp_pdg'][j]),
                     sub=('real' if cls == 'real' else (pdgcls(e['l1tk_tp_pdg'][j]) if cls == 'fake' else 'sigother')),
                     tp=t, pt=lpt[j], eta=leta[j], aeta=abs(leta[j]), phi=lphi[j], q=int(e['l1tk_q'][j]),
                     z0=float(e['l1tk_z0'][j]), d0=float(e['l1tk_d0'][j]), qual=int(e['l1tk_qual'][j]),
                     nst=int(e['l1tk_nst'][j]), dz_sig=float(e['l1tk_z0'][j]) - zsig,
                     region=region(abs(leta[j])), ptbin=ptbin(lpt[j]),
                     n_same_tp=int((ltp == t).sum()) if t >= 0 else 0,
                     ncone=len(ic), cone_maxst=int(nst_trk[ic].max()) if len(ic) else -1,
                     cone_ge2st=int((nst_trk[ic] >= 2).sum()))
            # nearest cone track and the L1 track among the general tracks
            if len(ic):
                k = ic[np.argmin(dr[ic])]
                r.update(near_dr=dr[k], near_ptr=tpt[k] / lpt[j], near_sameq=int(tq[k] == r['q']), near_st=int(nst_trk[k]))
            else:
                r.update(near_dr=-1.0, near_ptr=-1.0, near_sameq=-1, near_st=-1)
            ptr = tpt / lpt[j]
            cand = ic[(tq[ic] == r['q']) & (ptr[ic] > PTR_LO) & (ptr[ic] < PTR_HI)]
            if len(cand):
                k = cand[np.argmin(dr[cand])]
                r.update(found=1, found_trk=int(k), found_st=int(nst_trk[k]), found_ptr=ptr[k])
            else:
                r.update(found=0, found_trk=-1, found_st=-1, found_ptr=-1.0)
            # truth checks for real seeds
            own = int(tp_trk[t]) if t >= 0 else -1
            r['own_trk'] = own
            r['own_in_cone'] = int(own >= 0 and bool(incone[own])) if t >= 0 else -1
            r['found_is_own'] = int(r['found_trk'] == own and own >= 0) if t >= 0 else -1
            # neighbours
            oth = np.arange(len(lpt)) != j
            rr = isreal & oth
            r['dr_real_seed'] = float(np.hypot(leta[rr] - leta[j], dphi(lphi[rr], lphi[j])).min()) if rr.any() else 9.0
            r['dr_prompt_mu'] = float(np.hypot(tp_eta[prompt] - leta[j], dphi(tp_phi[prompt], lphi[j])).min()) if prompt.any() else 9.0
            r['dr_any_sigmu'] = float(np.hypot(tp_eta - leta[j], dphi(tp_phi, lphi[j])).min()) if len(tp_eta) else 9.0
            rows.append(r)
    if nwarn:
        print(f'WARNING {lab}: {nwarn} io_ch_trk out of range, skipped', flush=True)
    d = pd.DataFrame(rows)
    print(f'{lab}: {nev} events, {len(d)} L1 tracker muons, real {int((d.cls=="real").sum())}, fake '
          f'{int((d.cls=="fake").sum())}, sigother {int((d.cls=="sigother").sum())}', flush=True)
    return d, nev


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    D, N = [], {}
    for x in sys.argv[2:]:
        lab, fn = x.split('=', 1)
        d, n = load(lab, fn)
        D.append(d); N[lab] = n
    D = pd.concat(D, ignore_index=True)
    D.to_csv(f'{out}/per_seed.csv.gz', index=False, float_format='%.5g')
    pd.DataFrame([{'sample': k, 'events': v} for k, v in N.items()]).to_csv(f'{out}/events.csv', index=False)
    print('wrote', f'{out}/per_seed.csv.gz', len(D), 'rows', flush=True)
