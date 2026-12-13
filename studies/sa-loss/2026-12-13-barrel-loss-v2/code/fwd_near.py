# barrel-loss-v2: for lost muons at truth |eta| >= 0.7, is there a forward (OMTF/EMTF translator, rerun) prompt SA near?
# Near = |dphi| < 0.15 to any of the muon's in-time DT TP phis, or to the truth vertex phi if it has none (station phi differs
# from vertex phi by up to ~0.3 at 10 GeV; reported per muon with the values so the reader can judge).
import sys, numpy as np, pandas as pd
def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
for p in sys.argv[1:]:
    P = pd.read_csv(p + '_permuon.csv'); s = pd.read_csv(p + '_sa.csv'); ph = pd.read_csv(p + '_tps_ph.csv')
    L = P[(~P.found) & (P.eta.abs() >= 0.7)]
    for _, m in L.iterrows():
        ev = lambda d: d[(d.run == m.run) & (d.lumi == m.lumi) & (d.evt == m.evt)]
        f = ev(s); f = f[f.coll.isin(['fwd_prompt_KTHETA', 'sa_prompt_HLT'])]
        print('%d:%d:%d eta=%+.3f phi=%+.3f |' % (m.run, m.lumi, m.evt, m.eta, m.phi),
              '; '.join('%s tf=%d eta=%+.2f phi=%+.2f' % (r.coll.split('_')[0], r.tf, r.eta, r.phi) for _, r in f.iterrows() if r.eta * m.eta > 0))
# programmatic count: forward translator prompt SA (rerun) with same-sign eta and |dphi| < 0.05 to any in-time DT TP of the
# muon's own chambers (sim-hit chambers, as in analyse.py); and whether such an SA survives into the final SA (stored).
def sec_tp(x): return {13: 4, 14: 10}.get(x, x) - 1
for p in sys.argv[1:]:
    P = pd.read_csv(p + '_permuon.csv'); s = pd.read_csv(p + '_sa.csv'); ph = pd.read_csv(p + '_tps_ph.csv'); sh = pd.read_csv(p + '_simhits.csv')
    for lab, sel in [('lost', ~P.found), ('found', P.found)]:
        L = P[sel & (P.eta.abs() >= 0.7)]; nf = 0; nfinal = 0
        for _, m in L.iterrows():
            ev = lambda d: d[(d.run == m.run) & (d.lumi == m.lumi) & (d.evt == m.evt)]
            h = ev(sh); h = h[h.imu == m.imu]; ch = set((r.wheel, sec_tp(r.sector), r.station) for _, r in h.iterrows())
            t = ev(ph); t = t[(t.bx == 20) & t.apply(lambda r: (r.wheel, r.sector, r.station) in ch, axis=1)]
            e = ev(s)
            def near(coll):
                f = e[(e.coll == coll) & (e.tf != 0) & (e.eta * m.eta > 0)]
                return any((np.abs(dphi(r.phi, t.gphi.values)) < 0.05).any() for _, r in f.iterrows()) if len(t) else False
            nf += near('fwd_prompt_KTHETA'); nfinal += near('sa_prompt_HLT')
        print(p, lab, '|eta|>=0.7:', len(L), ' with a forward translator SA near:', nf, ' with a forward SA near in the final SA:', nfinal)
