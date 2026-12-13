# gmt-dedup step 1: why do duplicates survive the inter-track-finder cleaning, and how far apart are stubs of the same
# muon versus stubs of different muons.
# Inputs: stub dumps from dump_stubs.py (bypass file: sa = sar120bz final, fwd = fwdr120bz pre-clean OMTF/EMTF;
#         rerun file: kmtf = l1tKMTFMuonsGmt prompt pre-clean) and the probe-v7 ntuples (truth, as in sa-loss eff_fake.py).
# Truth: prompt signal muon TP (r_vtx<1 cm, pT>2, |eta|<2.4); SA muon matched if within dR<0.1 of its sim-hit position at
#        ME2 or MB2 (ME1/MB1 if neither). Same rule as sa-loss eff_fake.py.
# Output: (1) per duplicate in the final r120bz collection: TF pair, exactly-equal shared stubs, same-chamber stub pairs;
#         (2) table of all same-chamber stub pairs between pre-clean candidates of different TFs (KMTF-OMTF, OMTF-EMTF),
#             labelled same truth muon / different truth muons / other, with dphi (offline_coord1) and deta or dz.
# usage: python3 stub_pairs.py <sample> <byp csv> <kmtf csv> <out prefix> <ntuple files...>
import sys, itertools, uproot, numpy as np, pandas as pd
sample, fb, fk, outp, nt = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]
B = pd.read_csv(fb); K = pd.read_csv(fk)
B = B[B.coll != '_event_']; K = K[K.coll != '_event_']
S = pd.concat([B, K])
S = S[S['is'] >= 0]
key = ['run', 'lumi', 'evt']
G = dict(tuple(S.groupby(key)))
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
def tfname(t): return {0: 'KMTF', 1: 'OMTF', 2: 'OMTF', 3: 'EMTF', 4: 'EMTF'}[int(t)]
dups, pairs = [], []
for f in nt:
    t = uproot.open(f)['probe/t']
    br = ['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_vx', 'tp_vy'] + [f'tp_{s}_{c}' for s in ('csc1', 'csc2', 'dt1', 'dt2') for c in ('eta', 'phi')]
    A = t.arrays(br, library='np')
    for i in range(len(A['run'])):
        k = (int(A['run'][i]), int(A['lumi'][i]), int(A['evt'][i]))
        s = G.get(k)
        if s is None: continue
        pos = {st: (A[f'tp_{st}_eta'][i], A[f'tp_{st}_phi'][i]) for st in ('csc1', 'csc2', 'dt1', 'dt2')}
        # muons of the event: (coll, imu) -> (eta, phi, tf, stubs dataframe)
        mus = {mk: g for mk, g in s.groupby(['coll', 'imu'])}
        truthof = {}  # (coll, imu) -> list of truth indices matched
        for j in range(len(A['tp_pt'][i])):
            pt = A['tp_pt'][i][j]; eta = A['tp_eta'][i][j]
            if not (np.hypot(A['tp_vx'][i][j], A['tp_vy'][i][j]) < 1 and pt > 2 and abs(eta) < 2.4): continue
            refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc2', 'dt2') if pos[st][0][j] > -900]
            if not refs: refs = [(pos[st][0][j], pos[st][1][j]) for st in ('csc1', 'dt1') if pos[st][0][j] > -900]
            for mk, g in mus.items():
                m = g.iloc[0]
                if any(np.hypot(m.eta - e, dphi(m.phi, p)) < 0.1 for e, p in refs):
                    truthof.setdefault(mk, []).append(j)
        # (1) duplicates in the final r120bz collection
        fin = [mk for mk in mus if mk[0] == 'sa']
        byt = {}
        for mk in fin:
            for j in truthof.get(mk, []): byt.setdefault(j, []).append(mk)
        for j, lst in byt.items():
            if len(lst) < 2: continue
            for a, b in itertools.combinations(lst, 2):
                ga, gb = mus[a], mus[b]
                ta, tb = sorted([tfname(ga.iloc[0].tf), tfname(gb.iloc[0].tf)])
                cols = ['etaReg', 'phiReg', 'depth', 'tfLayer', 'coord1', 'coord2', 'id', 'quality', 'bx', 'eta1', 'eta2', 'etaQ', 'type']
                ea = set(map(tuple, ga[cols].values)); eb = set(map(tuple, gb[cols].values))
                ch = ['etaReg', 'phiReg', 'depth', 'type']
                same_ch = ga.merge(gb, on=ch, suffixes=('_a', '_b'))
                same_off = int(((same_ch.oc1_a - same_ch.oc1_b).abs() < 1e-6).sum())
                dups.append(dict(sample=sample, run=k[0], lumi=k[1], evt=k[2], truth=j, pair=f'{ta}-{tb}', eta_a=ga.iloc[0].eta,
                                 eta_b=gb.iloc[0].eta, nst_a=len(ga), nst_b=len(gb), exact_equal=len(ea & eb),
                                 same_chamber=len(same_ch), same_chamber_same_offline_phi=same_off,
                                 prod_a=';'.join(sorted(set(ga.pid))), prod_b=';'.join(sorted(set(gb.pid)))))
        # (2) same-chamber stub pairs between pre-clean candidates of different TFs
        pre = [mk for mk in mus if mk[0] in ('kmtf', 'fwd')]
        for a, b in itertools.combinations(pre, 2):
            ga, gb = mus[a], mus[b]
            na, nb = tfname(ga.iloc[0].tf), tfname(gb.iloc[0].tf)
            if {na, nb} not in ({'KMTF', 'OMTF'}, {'OMTF', 'EMTF'}): continue
            if na > nb: a, b, ga, gb, na, nb = b, a, gb, ga, nb, na
            ta, tb = set(truthof.get(a, [])), set(truthof.get(b, []))
            lab = 'same' if ta & tb else ('different' if ta and tb else 'other')
            m = ga.merge(gb, on=['etaReg', 'phiReg', 'depth', 'type'], suffixes=('_a', '_b'))
            for _, r in m.iterrows():
                pairs.append(dict(sample=sample, run=k[0], lumi=k[1], evt=k[2], pair=f'{na}-{nb}', truth=lab, type=r.type,
                                  depth=r.depth, tfLayer_a=r.tfLayer_a, tfLayer_b=r.tfLayer_b,
                                  dphi=float(dphi(r.oc1_a, r.oc1_b)), doe1=r.oe1_a - r.oe1_b, id_a=r.id_a, id_b=r.id_b,
                                  exact=int(all(r[c + '_a'] == r[c + '_b'] for c in ['coord1', 'coord2', 'id', 'quality', 'eta1', 'eta2', 'etaQ', 'tfLayer'])),
                                  coord1_a=r.coord1_a, coord1_b=r.coord1_b, q_a=r.quality_a, q_b=r.quality_b,
                                  pid_a=r.pid_a, pid_b=r.pid_b, key_a=r.key_a, key_b=r.key_b))
D = pd.DataFrame(dups); P = pd.DataFrame(pairs)
D.to_csv(outp + '_dups.csv', index=False); P.to_csv(outp + '_pairs.csv', index=False)
print(f'##### {sample}: duplicate SA pairs in final r120bz (same truth muon matched by >=2 SA): {len(D)}')
if len(D):
    print(D.groupby('pair').agg(n=('truth', 'size'), with_exact_equal_stub=('exact_equal', lambda x: int((x > 0).sum())),
                                with_same_chamber_stub=('same_chamber', lambda x: int((x > 0).sum())),
                                with_same_offline_phi=('same_chamber_same_offline_phi', lambda x: int((x > 0).sum()))).to_string())
print(f'--- same-chamber stub pairs between pre-clean candidates of different TFs: {len(P)}')
if len(P):
    P['adphi'] = P.dphi.abs()
    for (pr, lab), g in P.groupby(['pair', 'truth']):
        q = np.quantile(g.adphi, [0, 0.5, 0.9, 1.0])
        print(f'{pr:10s} {lab:9s} n={len(g):5d} exact={int(g.exact.sum()):4d} |dphi| min/med/90%/max = ' + ' '.join(f'{x:.5f}' for x in q) +
              f'   n(|dphi|<1e-6)={int((g.adphi < 1e-6).sum())} n(<0.01)={int((g.adphi < 0.01).sum())} n(<0.02)={int((g.adphi < 0.02).sum())} n(<0.05)={int((g.adphi < 0.05).sum())}')
