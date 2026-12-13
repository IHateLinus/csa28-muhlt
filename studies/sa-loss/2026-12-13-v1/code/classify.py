# Per truth muon (endcap 1.24<=|eta|<2.4, overlap 0.83<=|eta|<1.24; prompt, pT>2, from the probe-v7 ntuples via truth_match.py),
# follow the L1 SA chain with the rerun tables (dump_objects.py) and give the first step that fails.
# usage: python3 classify.py <truth csv> <tables dir> <out csv>
import pandas as pd, numpy as np, sys
truth = pd.read_csv(sys.argv[1]); T = sys.argv[2]
hits = pd.read_csv(T + '/emtf_hits.csv'); trk = pd.read_csv(T + '/emtf_tracks.csv', dtype={'mask': str})
stubs = pd.read_csv(T + '/gmt_stubs.csv'); sa = pd.read_csv(T + '/sa_muons.csv')
keys = ['run', 'lumi', 'evt']
G = {n: dict(tuple(d.groupby(keys))) for n, d in [('hit', hits), ('trk', trk), ('stub', stubs), ('sa', sa)]}
E = pd.DataFrame(columns=hits.columns)
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
# windows (choices): station hits |deta|<0.1,|dphi|<0.1 around the truth sim-hit position at that station (ME1, ME2);
# ME3/ME4 and RPC/GEM st3/4 around the ME2 position (ME1 if none) with 0.15; GE0 around ME1 with 0.1.
W = 0.1; W34 = 0.15; WTRK = 0.3; DRSA = 0.1
SITES = ['ME11', 'ME12', 'ME2', 'ME3', 'ME4', 'RE1', 'RE2', 'RE3', 'RE4', 'GE11', 'GE21', 'GE0']
rows = []
for _, m in truth.iterrows():
    k = (m.run, m.lumi, m.evt)
    h = G['hit'].get(k, E); h = h[(h.valid == 1) & (h.neighbor == 0) & (np.sign(h.eta) == np.sign(m.eta))]
    p1 = (m.c1eta, m.c1phi) if m.c1eta > -900 else None
    p2 = (m.c2eta, m.c2phi) if m.c2eta > -900 else None
    ref = p2 or p1
    if ref is None and m.d2eta > -900: ref = (m.d2eta, m.d2phi)
    if ref is None and m.d1eta > -900: ref = (m.d1eta, m.d1phi)
    r = m.to_dict()
    r['ref'] = 'ME2' if p2 else ('ME1' if p1 else ('MB2' if m.d2eta > -900 else ('MB1' if m.d1eta > -900 else 'none')))
    if ref is None:
        r['cat'] = 'no muon-station position'; rows.append(r); continue
    # station hits per subsystem (1 CSC, 2 RPC, 3 GEM, 4 GE0)
    def near(sub, st, pos, w, bx0=True):
        if pos is None: return 0
        x = h[(h.subsystem == sub) & (h.station == st)]
        if bx0: x = x[x.bx == 0]
        return int(((abs(x.eta - pos[0]) < w) & (abs(dphi(x.phi, pos[1])) < w)).sum())
    p34 = p2 or p1
    for st, pos, w in [(1, p1, W), (2, p2, W), (3, p34, W34), (4, p34, W34)]:
        r[f'lct{st}'] = near(1, st, pos, w); r[f'lct{st}_anybx'] = near(1, st, pos, w, False)
        r[f'rpc{st}'] = near(2, st, pos, w)
    r['gem1'] = near(3, 1, p1, W); r['gem2'] = near(3, 2, p2 or p1, W34); r['ge0'] = near(4, 1, p1 or p2, W34)
    r['n_lct_st'] = sum(r[f'lct{s}'] > 0 for s in (1, 2, 3, 4))
    r['lct_st'] = ''.join(str(s) for s in (1, 2, 3, 4) if r[f'lct{s}'] > 0)
    # EMTF++ prompt-mode (constrained) tracks near the reference position
    t = G['trk'].get(k, trk.iloc[:0]); t = t[(t.unconstrained == 0) & (np.sign(t.eta) == np.sign(m.eta))].copy()
    t['deta'] = t.eta - ref[0]; t['dphi'] = dphi(t.phi, ref[1]); t['dr'] = np.hypot(t.deta, t.dphi)
    t['pass'] = (t.valid == 1) & (t.bx == 0) & (t.quality > 3) & (t.rels == 127)
    tn = t[(abs(t.deta) < WTRK) & (abs(t.dphi) < WTRK)]
    r['ntrk_near'] = len(tn); r['ntrk_near_valid_bx0'] = int(((tn.valid == 1) & (tn.bx == 0)).sum())
    r['ntrk_near_pass'] = int(tn['pass'].sum())
    if len(tn):
        # best = furthest along the translator cuts, then smallest dR
        tn = tn.assign(stage=(tn.valid == 1) * 1 + ((tn.valid == 1) & (tn.bx == 0)) * 1 + ((tn.valid == 1) & (tn.bx == 0) & (tn.quality > 3)) * 1 + tn['pass'] * 1)
        b = tn.sort_values(['stage', 'dr'], ascending=[False, True]).iloc[0]
        for c in ['valid', 'bx', 'quality', 'rels', 'pt', 'eta', 'phi', 'deta', 'dphi', 'dr', 'modeV1', 'modeV2', 'mask', 'modelQual']:
            r['trk_' + c] = b[c]
        r['trk_pass'] = bool(b['pass'])
    # SA muons: rerun translator output (fwd prompt) and final SA (stored = rerun, checked)
    s = G['sa'].get(k, sa.iloc[:0])
    for coll in ['fwd', 'sa_hlt', 'omtf']:
        x = s[s.coll == coll].copy()
        if len(x) == 0: r[coll + '_dr'] = 9.; continue
        x['dr'] = np.hypot(x.eta - ref[0], dphi(x.phi, ref[1]))
        b = x.sort_values('dr').iloc[0]
        r[coll + '_dr'] = b.dr; r[coll + '_deta'] = b.eta - ref[0]; r[coll + '_dphi'] = float(dphi(b.phi, ref[1]))
        r[coll + '_pt'] = b.pt; r[coll + '_tf'] = b.tf; r[coll + '_nstub'] = b.nstub; r[coll + '_layers'] = b.stub_layers
    # GMT tps stubs (bx 0) near the reference position, per tfLayer (0 ME1/1, 4 ME1/2-3, 2 st2, 1 st3, 3 st4)
    g = G['stub'].get(k, stubs.iloc[:0]); g = g[g.bx == 0]
    gphi = np.where(g.quality & 1, g.phi1, g.phi2); geta = np.where((g.etaQuality == 0) | (g.etaQuality & 1), g.eta1, g.eta2)
    ok = (abs(dphi(gphi, ref[1])) < 0.3) & (abs(geta - ref[0]) < 0.3)
    r['gmt_stub_layers'] = ''.join(sorted(set(str(v) for v in g.tfLayer[ok])))
    r['n_gmt_stub_layers'] = len(set(g.tfLayer[ok]))
    # classification: first failing step
    if r['sa_hlt_dr'] < DRSA: cat = 'found'
    elif r['fwd_dr'] < DRSA: cat = 'G: translated SA near truth, removed by GMT ghost cleaner (<=1 stub)'
    elif r['ntrk_near_pass'] > 0:
        cat = 'F: EMTF++ track passes translator, but SA far from truth (dR>=0.1)'
    elif r['ntrk_near'] > 0 and r['trk_valid'] == 1 and r['trk_bx'] == 0 and r['trk_quality'] > 3:
        cat = 'E: EMTF++ track quality>3, dropped by translator rels!=127'
    elif r['ntrk_near'] > 0 and r['trk_valid'] == 1 and r['trk_bx'] == 0:
        cat = 'D: EMTF++ track, emtfQuality<=3 (translator cut)'
    elif r['ntrk_near'] > 0:
        cat = 'C: EMTF++ track invalid or BX!=0'
    elif r['n_lct_st'] >= 2:
        cat = 'B: LCTs in >=2 stations, no EMTF++ prompt track near'
    else:
        cat = 'A: in-time CSC LCTs in <2 stations near truth'
    if r['sa_hlt_dr'] >= DRSA and r.get('omtf_dr', 9) < DRSA: cat += ' [OMTF cand near]'
    r['cat'] = cat
    rows.append(r)
out = pd.DataFrame(rows); out.to_csv(sys.argv[3], index=False)
for reg in ['endcap', 'overlap']:
    d = out[out.reg == reg]
    print(f'== {reg}: truth muons {len(d)}')
    print(d.cat.value_counts().to_string())
