#!/usr/bin/env python3
"""muhlt: L1 standalone (SA) muons for the outside-in path (13 Dec 2026, ntuple probe-v7).

Step 1. KMTF rerun check: every stored prompt barrel SA muon (l1tSAMuonsGmt:prompt, tf = bmtf) must have a rerun
        SA muon (muhltKMTF:prompt) with identical hwPt, hwEta, hwPhi in the same event.
Step 2. Where is the SA phi defined: per truth muon, the prompt SA muon nearest in eta (|deta| < SA_DETA, eta of the
        SA is vertex-like) among those within |dphi| < SA_DPHI_LOOSE of the truth muon at the vertex or at any of
        its own stations. This loose association is a diagnostic only, used to find the reference surface; it is not
        the truth rule of the study. Then dphi(SA, truth) at the vertex, DT st1, DT st2, CSC st1, CSC st2,
        by SA track finder and truth pT.
Step 3. Matching: dR(SA, truth-matched general track) at the muon surface (track swum out: MB1 cylinder, ME1/2 or
        ME2 plane) and at the origin (barrel: KMTF rerun phi at the vertex against the track phi at the vertex).

usage: sa_match.py <probe1.root,...> <outdir> <label>
Writes per_muon.csv (data behind every number) and summary.txt; plots in a later step.
"""
import sys, os, csv
import numpy as np
import awkward as ak
import uproot

TP_PT_MIN = 2.0
SA_DETA = 0.3          # diagnostic association, step 2 (choice, to be shown to A. Yagil)
SA_DPHI_LOOSE = 1.0    # diagnostic association, step 2 (choice, to be shown to A. Yagil)
PT_BINS = [2, 5, 10, 20, 50, 1e9]
TF_NAME = {0: 'bmtf', 1: 'omtf', 2: 'omtf', 3: 'emtf', 4: 'emtf'}
REFS = ['vtx', 'dt1', 'dt2', 'csc1', 'csc2']


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def main(fn, outdir, label):
    os.makedirs(outdir, exist_ok=True)
    a = ak.concatenate([uproot.open(f)['probe/t'].arrays(library='ak') for f in fn.split(',')])
    out = []
    # step 1
    n_st, n_ok = 0, 0
    for e in a:
        k = (np.asarray(e.l1sa_kind) == 0) & (np.asarray(e.l1sa_tf) == 0)
        stored = set(zip(np.asarray(e.l1sa_hwpt)[k], np.asarray(e.l1sa_hweta)[k], np.asarray(e.l1sa_hwphi)[k]))
        rerun = set(zip(np.asarray(e.rsa_hwpt), np.asarray(e.rsa_hweta), np.asarray(e.rsa_hwphi)))
        n_st += len(stored)
        n_ok += len(stored & rerun)
    out.append(f'{label}: {len(a)} events')
    out.append(f'Step 1, KMTF rerun: {n_ok} of {n_st} stored prompt barrel SA muons have an identical rerun SA muon '
               f'(hwPt, hwEta, hwPhi)')
    # steps 2 and 3, per truth muon
    rows = []
    for ie, e in enumerate(a):
        sa_k = np.asarray(e.l1sa_kind) == 0
        sa = {c: np.asarray(e[f'l1sa_{c}'])[sa_k] for c in ('pt', 'eta', 'phi', 'tf', 'hwpt', 'hweta', 'hwphi', 'q', 'qual')}
        rs = {c: np.asarray(e[f'rsa_{c}']) for c in ('hwpt', 'hweta', 'hwphi', 'phiv', 'phim', 'nstub')}
        for t in range(len(e.tp_pt)):
            pt = float(e.tp_pt[t])
            if pt <= TP_PT_MIN:
                continue
            ref = {'vtx': (float(e.tp_eta[t]), float(e.tp_phi[t]))}
            for s in REFS[1:]:
                ref[s] = (float(e[f'tp_{s}_eta'][t]), float(e[f'tp_{s}_phi'][t]))
            r = dict(event=ie, tp_pt=pt, tp_eta=ref['vtx'][0], tp_phi=ref['vtx'][1], tp_q=int(e.tp_q[t]),
                     tp_ndt=int(e.tp_ndt[t]), tp_ncsc=int(e.tp_ncsc[t]))
            for s in REFS[1:]:
                r[f'tp_{s}_eta'], r[f'tp_{s}_phi'] = ref[s]
                r[f'tp_{s}_r'] = float(e[f'tp_{s}_r'][t]); r[f'tp_{s}_z'] = float(e[f'tp_{s}_z'][t])
            # diagnostic SA association
            best, bde = -1, SA_DETA
            for j in range(len(sa['pt'])):
                if sa['pt'][j] <= 0:
                    continue
                de = abs(sa['eta'][j] - ref['vtx'][0])
                close = any(abs(dphi(sa['phi'][j], ref[s][1])) < SA_DPHI_LOOSE for s in REFS if ref[s][0] > -900)
                if de < bde and close:
                    best, bde = j, de
            r['sa'] = best
            for c in ('pt', 'eta', 'phi', 'tf', 'q', 'qual'):
                r[f'sa_{c}'] = float(sa[c][best]) if best >= 0 else np.nan
            for s in REFS:
                ok = best >= 0 and ref[s][0] > -900
                r[f'dphi_sa_{s}'] = float(dphi(sa['phi'][best], ref[s][1])) if ok else np.nan
            # KMTF rerun partner of a barrel SA: identical hw words
            r['sa_phiv'] = np.nan
            if best >= 0 and sa['tf'][best] == 0:
                m = (rs['hwpt'] == sa['hwpt'][best]) & (rs['hweta'] == sa['hweta'][best]) & (rs['hwphi'] == sa['hwphi'][best])
                if m.sum() >= 1:
                    r['sa_phiv'] = float(rs['phiv'][np.argmax(m)])
            # truth-matched general track
            j = int(e.tp_trk[t])
            r['trk'] = j
            for c in ('pt', 'eta', 'phi'):
                r[f'trk_{c}'] = float(e[f'trk_{c}'][j]) if j >= 0 else np.nan
            for s in ('mb1', 'me1', 'me2'):
                for c in ('eta', 'phi', 'r', 'z'):
                    v = float(e[f'trk_{s}_{c}'][j]) if j >= 0 else -999.
                    r[f'trk_{s}_{c}'] = v if v > -900 else np.nan
            rows.append(r)
    with open(os.path.join(outdir, 'per_muon.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    R = {k: np.array([r[k] for r in rows], dtype=float) for k in rows[0]}
    n = len(R['tp_pt'])
    out.append(f'Truth muons pT > {TP_PT_MIN}: {n}; with a diagnostic SA association: {int(np.sum(R["sa"] >= 0))}')
    out.append('Step 2, median |dphi(SA, truth)| [rad] by SA track finder and truth pT, (N), per reference:')
    for tf in ('bmtf', 'omtf', 'emtf'):
        sel_tf = np.array([TF_NAME.get(int(x), '') == tf if not np.isnan(x) else False for x in R['sa_tf']])
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            m = sel_tf & (R['tp_pt'] > lo) & (R['tp_pt'] <= hi)
            parts = []
            for s in REFS:
                v = np.abs(R[f'dphi_sa_{s}'][m]); v = v[~np.isnan(v)]
                parts.append(f'{s} {np.median(v):.3f} ({len(v)})' if len(v) else f'{s} - (0)')
            out.append(f'  {tf} pT ({lo},{hi:g}]: ' + ', '.join(parts))
    txt = '\n'.join(out)
    print(txt)
    open(os.path.join(outdir, 'summary.txt'), 'w').write(txt + '\n')


if __name__ == '__main__':
    main(*sys.argv[1:4])
