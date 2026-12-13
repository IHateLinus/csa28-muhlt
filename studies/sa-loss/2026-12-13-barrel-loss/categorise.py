# Categorise the lost barrel muons of barrel_loss.py (reads barrel_<sample>.csv).
import sys, pandas as pd, numpy as np
for s in sys.argv[1:]:
    T = pd.read_csv(f'barrel_{s}.csv'); L = T[~T.found]
    a = L.nsa_event == 0
    b = (~a) & (L.near_dphi.abs() < 0.05) & (L.near_deta.abs() >= 0.1)
    c = (~a) & ~b
    print(f'{s}: prompt barrel {len(T)}, found {int(T.found.sum())}, lost {len(L)}')
    print(f'  no released SA muon in the event: {int(a.sum())}')
    print(f'  nearest SA at the right phi (|dphi| < 0.05 at the found station) but |deta| >= 0.1: {int(b.sum())}; |deta| 0.1-0.2: {int((b & (L.near_deta.abs() < 0.2)).sum())}, 0.2-0.5: {int((b & (L.near_deta.abs() >= 0.2) & (L.near_deta.abs() < 0.5)).sum())}, >= 0.5: {int((b & (L.near_deta.abs() >= 0.5)).sum())}; max |dphi| {L[b].near_dphi.abs().max():.3f}')
    print(f'  SA muons in the event but none within |dphi| 0.05: {int(c.sum())}; their nearest SA |dphi| min {L[c].near_dphi.abs().min():.2f}')
    print(f'  of the wrong-eta ones, SA eta has the same sign as truth: {int((b & (np.sign(L.eta) == np.sign(L.eta + L.near_deta_vtx))).sum())}')
    print(f'  lost with an SA within dR 0.1 of the MB1 position: {int((L.dr_mb1_any < 0.1).sum())}')
    for lo, hi in [(0, 0.2), (0.2, 0.4), (0.4, 0.7), (0.7, 0.83)]:
        m = (T.eta.abs() >= lo) & (T.eta.abs() < hi)
        print(f'  |eta| {lo}-{hi}: lost {int((m & ~T.found).sum())} of {int(m.sum())}')
    # wrong-eta lost muons: truth |eta| >= 0.78 (where the theta slope wrap starts, sa-match 2026-12-13-barrel-eta), and SA |eta| below truth |eta|
    print(f'  wrong-eta at truth |eta| >= 0.78: {int((b & (L.eta.abs() >= 0.78)).sum())}; SA eta closer to 0 than truth (|eta_SA| < |eta_truth| or opposite sign): {int((b & (np.abs(L.eta + L.near_deta_vtx) < L.eta.abs())).sum())} of {int(b.sum())}')
    print(f'  no SA near: lost muons in events with no SA {int(a.sum())} (events {L[a].key.nunique()}), others {int(c.sum())}; |eta| of these 17+: ' + ' '.join(f'{abs(x):.2f}' for x in sorted(L[a | c].eta.abs())))
