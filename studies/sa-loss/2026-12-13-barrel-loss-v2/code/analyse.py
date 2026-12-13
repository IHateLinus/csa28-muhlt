# barrel-loss-v2 (13 Dec 2026): walk the L1 barrel chain for every prompt barrel truth muon in the dumped events.
# Reads out/<sample>_*.csv of dump_chain.py. Per muon, per DT station crossed by its sim hits:
#   sim hits (phi SL1/SL3, theta SL2) -> phase-2 phi TP at BX 0 in that chamber (bxNum 20) -> theta TP -> phi-theta pair
#   (th_quality >= 0 means a real theta digi was paired) -> GMT stub (rerun, KTHETA) with its etaQuality
# then the KMTF SA (prompt, displaced; rerun) and the final SA (rerun and stored) that carry a stub of the muon's chambers.
# "Muon's chambers": (wheel, sector, station) with a DT sim hit of the muon. A TP or stub belongs to the muon when it is in
# such a chamber and within 0.05 rad in phi of the muon's TP phi (or of the first TP in that chamber when there is one only).
# Sector numbering: sim hits DTWireId sectors 1-14 (13 -> 4, 14 -> 10); TPs and stubs 0-11 (= DT sector - 1).
# Output: <sample>_permuon.csv and a printed walk per lost muon.
# usage: python3 analyse.py <sample prefix, e.g. out/singlemu>
import sys, math, pandas as pd, numpy as np
p = sys.argv[1]
R = {n: pd.read_csv('%s_%s.csv' % (p, n)) for n in ['muons', 'simhits', 'tps_ph', 'tps_th', 'pairs', 'stubs', 'sa']}
K = ['run', 'lumi', 'evt']
def dphi(a, b): return (a - b + np.pi) % (2 * np.pi) - np.pi
def sec_tp(s): return {13: 4, 14: 10}.get(s, s) - 1
rows = []
for _, m in R['muons'].iterrows():
    k = tuple(m[K]); sel = lambda df: df[(df.run == k[0]) & (df.lumi == k[1]) & (df.evt == k[2])]
    sh = sel(R['simhits']); sh = sh[sh.imu == m.imu]
    ph, th, pr, st, sa = (sel(R[n]) for n in ['tps_ph', 'tps_th', 'pairs', 'stubs', 'sa'])
    st = st[st.coll == 'stub_kmtf_KTHETA']
    out = dict(run=k[0], lumi=k[1], evt=k[2], imu=m.imu, pt=m.pt, eta=m.eta, phi=m.phi, found=m.found, dr_found=m.dr_found)
    lines = []
    chambers = sorted(set((int(r.wheel), sec_tp(int(r.sector)), int(r.station)) for _, r in sh.iterrows()))
    out['sim_chambers'] = ' '.join('W%+dS%dMB%d' % c for c in chambers)
    out['sim_stations'] = ''.join(str(s) for s in sorted(set(c[2] for c in chambers)))
    mustubs = []; nph0 = 0; nth = 0; npair_th = 0; nstub = 0; nstub_eq = 0
    for (w, s, stn) in chambers:
        h = sh[(sh.wheel == w) & (sh.station == stn) & (sh.sector.map(sec_tp) == s)]
        sls = ''.join(str(x) for x in sorted(set(h.sl)))
        tp = ph[(ph.wheel == w) & (ph.sector == s) & (ph.station == stn)]
        tp0 = tp[tp.bx == 20]
        tt = th[(th.wheel == w) & (th.sector == s) & (th.station == stn)]
        pp = pr[(pr.wheel == w) & (pr.sector == s) & (pr.station == stn) & (pr.bx == 20)]
        ss = st[(st.wheel == w) & (st.sector == s) & (st.station == stn) & (st.bx == 0)]
        nph0 += len(tp0) > 0; nth += len(tt[tt.bx == 20]) > 0; npair_th += (pp.th_quality >= 0).any(); nstub += len(ss) > 0
        nstub_eq += (ss.etaQuality > 0).any()
        mustubs += [(w, s, stn, int(c1)) for c1 in ss.coord1]
        lines.append('   W%+d S%d MB%d simSL=%s | phiTP all bx %s, bx0 q=%s gphi=%s | thetaTP bx=%s q=%s z=%s | pairs bx0 thq=%s | stubs bx0 etaQ=%s gphi=%s' % (
            w, s, stn, sls, list(tp.bx), list(tp0.quality), list(tp0.gphi), list(tt.bx), list(tt.quality), list(tt.z), list(pp.th_quality),
            list(ss.etaQuality), list(ss.gphi)))
    out.update(n_sim_ch=len(chambers), n_ch_phiTP_bx0=nph0, n_ch_thetaTP_bx0=nth, n_ch_pair_theta=npair_th, n_ch_stub=nstub, n_ch_stub_eta=nstub_eq)
    # SA that carry a stub in the muon's chambers (stub string wheel/sector/station/...)
    chs = set((w, s, stn) for (w, s, stn, _) in mustubs)
    def carries(stubs):
        if not isinstance(stubs, str): return 0
        n = 0
        for x in stubs.split(';'):
            f = x.split('/'); n += (int(f[0]), int(f[1]), int(f[2])) in chs
        return n
    for c in ['kmtf_prompt_KTHETA', 'kmtf_displaced_KTHETA', 'sa_prompt_KTHETA', 'sa_prompt_HLT', 'sa_displaced_KTHETA']:
        x = sa[sa.coll == c].copy(); x['nown'] = x.stubs.map(carries)
        x = x[x.nown > 0]
        tag = c.replace('_KTHETA', '').replace('_HLT', '_stored')
        out['n_' + tag] = len(x)
        if len(x):
            b = x.sort_values('nown', ascending=False).iloc[0]
            out[tag + '_eta'] = b.eta; out[tag + '_pt'] = b.pt; out[tag + '_phi'] = b.phi; out[tag + '_stubs'] = b.stubs
        lines.append('   %-22s n=%d %s' % (tag, len(x), '; '.join('pt=%.1f eta=%.3f phi=%.3f stubs=[%s]' % (r.pt, r.eta, r.phi, r.stubs) for _, r in x.iterrows())))
    # all SA in the event near the muon in phi (any stubs), for reference
    near = sa[(sa.coll == 'sa_prompt_HLT')]
    out['n_sa_stored_event'] = len(near)
    out['walk'] = '\n'.join(lines)
    rows.append(out)
P = pd.DataFrame(rows)
P.drop(columns='walk').to_csv('%s_permuon.csv' % p, index=False)
for _, r in P[~P.found].iterrows():
    print('== lost %d:%d:%d mu%d pt=%.1f eta=%.3f phi=%.3f  dr_found=%s  sim chambers: %s' % (r.run, r.lumi, r.evt, r.imu, r.pt, r.eta, r.phi, r.dr_found, r.sim_chambers))
    print(r.walk)
