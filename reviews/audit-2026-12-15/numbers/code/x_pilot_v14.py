"""Stage 2 extra: v14 pilot ntuples (probe-v14-pilot/prod-mb.root, prod-bs.root), all events. Pull objects (cut table T f=0.99,
>= 2 stations, track pT > 3) in MinBias and what they are (trk_any_pdg), and in-time pileup muons pT > 3, |eta| < 2.4 (pumu_*)."""
import sys, os, numpy as np, uproot
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import d_light as L
for nm in ('prod-mb', 'prod-bs'):
    a = uproot.open(f'/ceph/users/yagil/muhlt/probe-v14-pilot/{nm}.root')['probe/t'].arrays(['evt', 'trk_pt', 'trk_eta', 'io_ch_trk', 'io_ch_det', 'io_ch_st',
        'io_seg_ch', 'io_seg_dx', 'io_seg_pullx', 'io_seg_pully', 'io_seg_haszed', 'trk_any_pdg', 'trk_any_r', 'trk_any_mudec_r', 'pumu_pt', 'pumu_eta', 'pumu_bx', 'pumu_r'])
    T = Counter(); npu = npu1 = 0; nobj = {True: 0, False: 0}
    for e in a:
        pt = np.asarray(e.trk_pt, float); eta = np.asarray(e.trk_eta, float); cb = np.digitize(pt, [4, 5, 10, 200]); cr = np.digitize(np.abs(eta), [0.83, 1.24])
        ch = np.asarray(e.io_seg_ch, int); t = np.asarray(e.io_ch_trk, int)[ch]; det = np.asarray(e.io_ch_det, int)[ch]; st = np.asarray(e.io_ch_st, int)[ch]
        m = (det == 1) | (det == 2); s = np.where(m, (det - 1) * 4 + st - 1, 0)
        px = np.asarray(e.io_seg_pullx, float); py = np.asarray(e.io_seg_pully, float); px = np.where(px <= -998, 999, np.abs(px)); py = np.where(py <= -998, 999, np.abs(py))
        my = (det == 2) | (np.asarray(e.io_seg_haszed, int) == 1); c = L.C[cb[t], cr[t], s]
        k = m & (pt[t] > 3) & (px < c[:, 0]) & (~my | (py < c[:, 1]))
        for dx50 in (False, True):
            kk = k & (np.abs(np.asarray(e.io_seg_dx, float)) < 50) if dx50 else k
            n = Counter(a_ for a_, b_ in set(zip(t[kk], s[kk])))
            for i in [i for i, v in n.items() if v >= 2]:
                nobj[dx50] += 1
                if dx50:
                    pdg = abs(int(e.trk_any_pdg[i]))
                    T['real muon' if pdg == 13 else 'decay to muon' if e.trk_any_mudec_r[i] >= 0 else 'no particle' if pdg == 0 else 'hadron or other'] += 1
        pm = (np.asarray(e.pumu_pt, float) > 3) & (np.abs(np.asarray(e.pumu_eta, float)) < 2.4) & (np.asarray(e.pumu_bx, int) == 0)
        npu += int(pm.sum()); npu1 += int((pm & (np.asarray(e.pumu_r, float) < 1)).sum())
    print(nm, 'events', len(a), 'pull objects with |dx|<50:', nobj[True], 'without:', nobj[False], dict(T), '| in-time pileup muons pT>3 |eta|<2.4:', npu, 'within 1 cm:', npu1)
