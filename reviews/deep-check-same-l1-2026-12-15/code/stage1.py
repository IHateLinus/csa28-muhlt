"""Deep check stage 1 (blind). Method A = l3_* pt > 3. Method B = trk pt > 3, >= 2 DT/CSC stations with pull (f=0.99 table, |dx|<50) and direction
(x and y, q = 0.98 from even events) cuts, within dR 0.025 of an l1tk with pt > 2. Odd events. Writes out/stage1_numbers.csv and out/objects_*.npz."""
import numpy as np, csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
O = os.path.dirname(os.path.abspath(__file__)) + '/../out/'
C = load_cuts(); D = load_all()
W, src, nE = derive_dir(D, C, 0.98, 0)
np.save(O + 'dir_thresholds_q0.98_even.npy', W)
print('files', len(D), 'derivation entries', nE, 'threshold source counts (0 cell,1 pt bin,2 all,3 few)', np.bincount(src.ravel(), minlength=4))
rows = []; tab = {}
for lab in ('BsToMuMu', 'ZMM', 'MinBias'):
    acc = {k: [] for k in 'tp_reg tp_pt tp_fa tp_fb tp_file a_reg a_pt a_eta a_fake a_evk b_reg b_pt b_eta b_fake b_evk a_drl1 b_tp b_pdg b_r b_md a_drb b_dra'.split()}; nodd = 0
    for fi, d in enumerate(D):
        if d['label'] != lab: continue
        nev = len(d['evt']); odd = d['evt'] % 2 == 1; nodd += int(odd.sum())
        l1 = d['l1tk_pt'] > 2
        # method A
        a = (d['l3_pt'] > 3) & odd[d['l3_ev']]; aev, aeta, aphi = d['l3_ev'][a], d['l3_eta'][a], d['l3_phi'][a]
        # method B
        ns = nstations(d, C, W); b0 = (d['trk_pt'] > 3) & (ns >= 2) & odd[d['trk_ev']]
        drl1, _ = min_dr(d['trk_ev'][b0], d['trk_eta'][b0], d['trk_phi'][b0], d['l1tk_ev'][l1], d['l1tk_eta'][l1], d['l1tk_phi'][l1], nev)
        bi = np.where(b0)[0][drl1 < 0.025]; bev, beta, bphi = d['trk_ev'][bi], d['trk_eta'][bi], d['trk_phi'][bi]
        # efficiency: true muons
        m = true_sel(d) & odd[d['tp_ev']]; mev, meta, mphi = d['tp_ev'][m], d['tp_eta'][m], d['tp_phi'][m]
        ra, _ = min_dr(mev, meta, mphi, aev, aeta, aphi, nev); rb, _ = min_dr(mev, meta, mphi, bev, beta, bphi, nev)
        acc['tp_reg'].append(region(meta)); acc['tp_pt'].append(d['tp_pt'][m]); acc['tp_fa'].append(ra < 0.05); acc['tp_fb'].append(rb < 0.05); acc['tp_file'].append(np.full(m.sum(), fi))
        # fakes: not within 0.05 of any muon above 2 GeV, signal or in-time pileup
        s2 = d['tp_pt'] > 2; p2 = (d['pumu_pt'] > 2) & (d['pumu_bx'] == 0)
        tev = np.r_[d['tp_ev'][s2], d['pumu_ev'][p2]]; teta = np.r_[d['tp_eta'][s2], d['pumu_eta'][p2]]; tphi = np.r_[d['tp_phi'][s2], d['pumu_phi'][p2]]
        fa, _ = min_dr(aev, aeta, aphi, tev, teta, tphi, nev); fb, _ = min_dr(bev, beta, bphi, tev, teta, tphi, nev)
        acc['a_reg'].append(region(aeta)); acc['a_pt'].append(d['l3_pt'][a]); acc['a_eta'].append(aeta); acc['a_fake'].append(fa >= 0.05); acc['a_evk'].append(fi * 1000 + aev)
        acc['b_reg'].append(region(beta)); acc['b_pt'].append(d['trk_pt'][bi]); acc['b_eta'].append(beta); acc['b_fake'].append(fb >= 0.05); acc['b_evk'].append(fi * 1000 + bev)
        acc['a_drl1'].append(min_dr(aev, aeta, aphi, d['l1tk_ev'][l1], d['l1tk_eta'][l1], d['l1tk_phi'][l1], nev)[0])
        acc['a_drb'].append(min_dr(aev, aeta, aphi, bev, beta, bphi, nev)[0]); acc['b_dra'].append(min_dr(bev, beta, bphi, aev, aeta, aphi, nev)[0])
        for k, v in (('b_tp', 'trk_tp'), ('b_pdg', 'trk_any_pdg'), ('b_r', 'trk_any_r'), ('b_md', 'trk_any_mudec_r')): acc[k].append(d[v][bi])
    acc = {k: np.concatenate(v) for k, v in acc.items()}; np.savez(O + f'objects_{lab}.npz', nodd=nodd, **acc); tab[lab] = (acc, nodd)
    for r in (0, 1, 2, 3):
        rn = (REG + ['all'])[r]
        if lab != 'MinBias':
            k = (acc['tp_reg'] == r) if r < 3 else np.ones(len(acc['tp_reg']), bool); n = int(k.sum())
            for mth, f in (('A', acc['tp_fa']), ('B', acc['tp_fb'])):
                x = int(f[k].sum()); e = x / n; rows.append([lab, rn, mth, 'muons found', x, n, f'{e:.4f}', f'{np.sqrt(e*(1-e)/n):.4f}'])
            x = int((acc['tp_fa'] & ~acc['tp_fb'])[k].sum()); y = int((~acc['tp_fa'] & acc['tp_fb'])[k].sum()); rows.append([lab, rn, 'A only / B only', 'muons', x, y, '', ''])
        else:
            for mth in ('A', 'B'):
                p = mth.lower(); k = acc[p + '_fake'] & ((acc[p + '_reg'] == r) if r < 3 else True)
                x = int(k.sum()); per = np.bincount(np.unique(acc[p + '_evk'][k], return_inverse=True)[1]) if x else np.array([])
                err = np.sqrt((per.astype(float) ** 2).sum()) / nodd  # error counting several fakes in one event as correlated
                rows.append([lab, rn, mth, 'fakes per event', x, nodd, f'{x/nodd:.5f}', f'{err:.5f}'])
                x2 = int(((acc[p + '_reg'] == r) if r < 3 else np.ones(len(acc[p + '_reg']), bool)).sum()); rows.append([lab, rn, mth, 'all objects per event', x2, nodd, f'{x2/nodd:.5f}', f'{np.sqrt(x2)/nodd:.5f}'])
w = csv.writer(open(O + 'stage1_numbers.csv', 'w')); w.writerow('sample,region,method,quantity,count,denominator,value,stat_err'.split(',')); w.writerows(rows)
for r in rows: print(*r)
