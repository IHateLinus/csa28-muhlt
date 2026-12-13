# Detail tables behind the sa-loss categories (reads classified csv and the object tables).
import pandas as pd, numpy as np, sys
pd.set_option('display.width', 250)
d = pd.read_csv(sys.argv[1], dtype={'trk_mask': str, 'gmt_stub_layers': str, 'fwd_layers': str})
T = sys.argv[2]
e = d[d.reg == 'endcap'].copy(); e['lost'] = e.cat != 'found'
e['ab'] = pd.cut(e.eta.abs(), [1.24, 1.6, 2.0, 2.2, 2.4])
print('--- endcap: lost / all per |eta| bin and file')
print(e.groupby(['ab', 'file'], observed=True).lost.agg(['size', 'sum']).unstack().to_string())
print('--- endcap: best near EMTF++ prompt track rels, per |eta| bin (all truth muons with a near track)')
e['relsbin'] = pd.cut(e.trk_rels, [-1, 99, 119, 125, 126, 127])
print(pd.crosstab(e.ab, e.relsbin).to_string())
L = e[e.lost]
print('--- endcap lost: n GMT tps stub layers near truth (bx0, |dphi|,|deta|<0.3):', L.n_gmt_stub_layers.value_counts().sort_index().to_dict())
print('    found:', e[~e.lost].n_gmt_stub_layers.value_counts().sort_index().to_dict())
cf = L[(L.trk_valid == 1) & (L.trk_bx == 0) & (L.trk_quality > 3) & (L.trk_dr < 0.1)]
for thr in [126, 120, 110, 100]:
    print(f'    lost with best track valid,bx0,qual>3,dR<0.1 and rels>={thr}: {int((cf.trk_rels >= thr).sum())}; of these with >=2 GMT stub layers near: {int(((cf.trk_rels >= thr) & (cf.n_gmt_stub_layers >= 2)).sum())}')
print('--- endcap lost: LCT station pattern (in-time CSC LCTs near truth)', L.lct_st.fillna(0).astype(int).astype(str).value_counts().to_dict())
print('--- endcap found: LCT station pattern', e[~e.lost].lct_st.fillna(0).astype(int).astype(str).value_counts().to_dict())
print('--- endcap lost: best-track |deta|,|dphi| (vs ME2 sim-hit mean) quantiles'); print(L[['trk_deta', 'trk_dphi', 'trk_dr']].abs().quantile([0.5, 0.9, 1.0]).to_string())
# overlap: barrel hybrid stubs near the lost OMTF candidates
o = d[d.reg == 'overlap'].copy(); o['lost'] = o.cat != 'found'
g = pd.read_csv(T + '/gmt_stubs.csv'); g = g[(g.bx == 0)]
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
rows = []
for _, m in o.iterrows():
    if m['cat'] == 'no muon-station position': continue
    x = g[(g.run == m.run) & (g.lumi == m.lumi) & (g.evt == m.evt)]
    ph = m.fwd_dphi + (m.c2phi if m.ref == 'ME2' else (m.c1phi if m.ref == 'ME1' else m.d2phi)) if m.fwd_dr < 9 else np.nan  # OMTF/EMTF cand phi
    eta = m.eta
    b = x[x.type == 1]; c = x[x.type == 0]
    nb = int((abs(dphi(b.phi1, ph)) < 0.3).sum()) if not np.isnan(ph) else -1
    nb_eta = int(((abs(dphi(b.phi1, ph)) < 0.3) & (abs(b.eta1 - eta) < 0.3)).sum()) if not np.isnan(ph) else -1
    rows.append(dict(lost=m.lost, cat=m['cat'][:2], absEta=abs(eta), n_barrel_stub_dphi03=nb, n_barrel_stub_pass_eta=nb_eta,
                     fwd_nstub=m.fwd_nstub, fwd_tf=m.fwd_tf))
r = pd.DataFrame(rows)
print('--- overlap: barrel (DT) hybrid stubs within |dphi|<0.3 of the candidate, and how many also pass |offline_eta1 - eta|<0.3')
print(r.groupby(['lost', 'cat']).agg(n=('lost', 'size'), mean_barrel_dphi=('n_barrel_stub_dphi03', 'mean'),
                                     any_barrel_pass_eta=('n_barrel_stub_pass_eta', lambda v: int((v > 0).sum())),
                                     with_barrel_dphi=('n_barrel_stub_dphi03', lambda v: int((v > 0).sum()))).to_string())
o['ab'] = pd.cut(o.eta.abs(), [0.83, 0.9, 1.0, 1.1, 1.24])
print(o.groupby(['ab', 'file'], observed=True).lost.agg(['size', 'sum']).unstack().to_string())
print('--- overlap found: SA tf', o[~o.lost].sa_hlt_tf.value_counts().to_dict())
