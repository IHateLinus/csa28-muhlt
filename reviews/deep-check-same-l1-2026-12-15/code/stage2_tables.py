"""Deep check stage 2: one flat table per sample of method-A objects, method-B candidates (trk pt > 2 with >= 2 stations after the pull cut),
true muons and truth lists, both event parities, for the variant tests in stage2_tests.py."""
import numpy as np, os, sys, uproot, awkward as ak, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
O = os.path.dirname(os.path.abspath(__file__)) + '/../out/'
C = load_cuts(); D = load_all(); QS = [0.95, 0.98, 0.99, 0.995, 0.999]
W = {q: derive_dir(D, C, q, 0)[0] for q in QS}; Wodd = derive_dir(D, C, 0.98, 1)[0]
LIST = dict((os.path.basename(l.split()[1]).replace('.root', ''), l.split()[1]) for l in open('/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-direction-cut/out/full-list.txt'))
T = {}
for fi, d in enumerate(D):
    lab = d['label']; nev = len(d['evt']); G = fi * 1000
    t = T.setdefault(lab, dict(ev=[], A=[], B=[], M=[], TR=[], L1=[]))
    l2 = uproot.open(LIST[os.path.basename(d['file']).split('__')[1].replace('.npz', '')])['probe/t']['l2_pt'].array()
    t['ev'].append(np.c_[G + np.arange(nev), d['evt'] % 2, ak.to_numpy(ak.num(l2)), np.bincount(d['l1tk_ev'], minlength=nev), np.bincount(d['l3_ev'], minlength=nev)])
    l1 = np.ones(len(d['l1tk_pt']), bool)
    # truth list: signal and pileup muons, pt > 0.5: ev, pt, eta, phi, bx, r, signal
    tr = np.c_[np.r_[d['tp_ev'], d['pumu_ev']] + G, np.r_[d['tp_pt'], d['pumu_pt']], np.r_[d['tp_eta'], d['pumu_eta']], np.r_[d['tp_phi'], d['pumu_phi']],
               np.r_[np.zeros(len(d['tp_pt'])), d['pumu_bx']], np.r_[np.hypot(d['tp_vx'], d['tp_vy']), d['pumu_r']], np.r_[np.ones(len(d['tp_pt'])), np.zeros(len(d['pumu_pt']))]]
    t['TR'].append(tr[tr[:, 1] > 0.5])
    t['L1'].append(np.c_[d['l1tk_ev'] + G, d['l1tk_pt'], d['l1tk_eta'], d['l1tk_phi'], d['l1tk_qual'], d['l1tk_nst']])
    def l1match(ev, eta, phi):
        r, j = min_dr(ev, eta, phi, d['l1tk_ev'], d['l1tk_eta'], d['l1tk_phi'], nev)
        win = np.zeros(len(ev), bool)
        for i in range(len(ev)):
            k = d['l1tk_ev'] == ev[i]
            win[i] = bool(((np.abs(eta[i] - d['l1tk_eta'][k]) < 0.035) & (np.abs(dphi(phi[i], d['l1tk_phi'][k])) < 0.02)).any())
        return r, np.where(j >= 0, d['l1tk_pt'][np.maximum(j, 0)], -1), win
    # A objects, pt > 2 (all stored)
    a = np.arange(len(d['l3_pt'])); r, lpt, win = l1match(d['l3_ev'], d['l3_eta'], d['l3_phi'])
    rt, jt = min_dr(d['l3_ev'], d['l3_eta'], d['l3_phi'], d['trk_ev'], d['trk_eta'], d['trk_phi'], nev)
    ns_p = nstations(d, C); ns_q = {q: nstations(d, C, W[q]) for q in QS}; ns_odd = nstations(d, C, Wodd)
    jt0 = np.maximum(jt, 0)
    t['A'].append(np.c_[d['l3_ev'] + G, d['l3_pt'], d['l3_eta'], d['l3_phi'], d['l3_q'], d['l3_type'], r, lpt, win, rt, d['trk_pt'][jt0] if len(d['trk_pt']) else np.zeros(len(a)),
                        ns_p[jt0], ns_q[0.98][jt0], d['trk_any_pdg'][jt0], d['trk_any_r'][jt0], d['trk_any_mudec_r'][jt0], d['trk_dxy'][jt0], d['trk_nhits'][jt0]])
    # B candidates
    b = np.where(ns_p >= 2)[0]; r, lpt, win = l1match(d['trk_ev'][b], d['trk_eta'][b], d['trk_phi'][b])
    t['B'].append(np.c_[d['trk_ev'][b] + G, d['trk_pt'][b], d['trk_eta'][b], d['trk_phi'][b], d['trk_q'][b], ns_p[b], r, lpt, win, d['trk_dxy'][b], d['trk_nhits'][b], d['trk_tp'][b],
                        d['trk_any_pdg'][b], d['trk_any_r'][b], d['trk_any_mudec_r'][b], d['trk_any_bx'][b], d['trk_any_evt'][b], *[ns_q[q][b] for q in QS], ns_odd[b]])
    m = d['tp_pt'] > 2
    t['M'].append(np.c_[d['tp_ev'][m] + G, d['tp_pt'][m], d['tp_eta'][m], d['tp_phi'][m], d['tp_q'][m], np.hypot(d['tp_vx'], d['tp_vy'])[m], d['tp_trk'][m], d['tp_nl1trk'][m]])
COLS = dict(ev='gev odd nl2 nl1 nl3', A='gev pt eta phi q type drl1 l1pt l1win drtrk trkpt trk_ns_pull trk_ns_dir trk_pdg trk_r trk_mudec trk_dxy trk_nhits',
            B='gev pt eta phi q ns_pull drl1 l1pt l1win dxy nhits tp pdg r mudec bx ievt ns_q0.95 ns_q0.98 ns_q0.99 ns_q0.995 ns_q0.999 ns_q0.98_oddderived',
            M='gev pt eta phi q r trk nl1trk', TR='gev pt eta phi bx r signal', L1='gev pt eta phi qual nst')
out = {lab: {k: dict(zip(COLS[k].split(), np.concatenate(v).T)) for k, v in t.items()} for lab, t in T.items()}
pickle.dump(out, open(O + 'stage2_tables.pkl', 'wb')); print({l: {k: len(v['gev']) for k, v in t.items()} for l, t in out.items()})
