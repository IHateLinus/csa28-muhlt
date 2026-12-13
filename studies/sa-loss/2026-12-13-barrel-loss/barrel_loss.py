# Why the released L1 SA muons miss 35 of 279 prompt barrel truth muons in SingleMuPt10 (gmt-bypass table, 244/279).
# Made 13 Dec 2026 for the deck v4/v5 pass. Reads the bypass table (released collection 'rel') and the probe-v7 truth ntuples.
# The "found" rule is copied from studies/sa-loss/2026-12-13-v2-bypass/code/eff_fake.py: an SA muon within dR < 0.1 of the
# truth muon mean sim-hit position (eta, phi) at ME2 or MB2 (those that exist), else at ME1 or MB1.
# For every lost muon it prints what the released SA muons near it look like.
# usage: python3 barrel_loss.py <sample> <bypass csv> <ntuple files...>
import sys, uproot, numpy as np, pandas as pd
sample, fcsv, nt = sys.argv[1], sys.argv[2], sys.argv[3:]
sa = pd.read_csv(fcsv, dtype={'stub_layers': str}); sa = sa[sa.coll == 'rel']
G = dict(tuple(sa.groupby(['run', 'lumi', 'evt'])))
def dphi(a, b): return (np.asarray(a) - b + np.pi) % (2 * np.pi) - np.pi
ST = ('csc1', 'csc2', 'dt1', 'dt2')
rows = []
for f in nt:
    A = uproot.open(f)['probe/t'].arrays(['run', 'lumi', 'evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy'] + [f'tp_{s}_{c}' for s in ST for c in ('eta', 'phi')], library='np')
    for i in range(len(A['run'])):
        k = (int(A['run'][i]), int(A['lumi'][i]), int(A['evt'][i]))
        s = G.get(k, sa.iloc[:0])
        for j in range(len(A['tp_pt'][i])):
            pt, eta = A['tp_pt'][i][j], A['tp_eta'][i][j]
            if not (np.hypot(A['tp_vx'][i][j], A['tp_vy'][i][j]) < 1 and pt > 2 and abs(eta) < 0.83): continue
            pos = {st: (A[f'tp_{st}_eta'][i][j], A[f'tp_{st}_phi'][i][j]) for st in ST}
            refs = [pos[st] for st in ('csc2', 'dt2') if pos[st][0] > -900] or [pos[st] for st in ('csc1', 'dt1') if pos[st][0] > -900]
            if not refs: continue
            def mindr(ref_list):
                if len(s) == 0 or not ref_list: return np.inf, None
                best = (np.inf, None)
                for _, m in s.iterrows():
                    d = min(np.hypot(m.eta - e, dphi(m.phi, p)) for e, p in ref_list)
                    if d < best[0]: best = (d, m)
                return best
            dfound, m = mindr(refs)
            r = dict(key=k, pt=pt, eta=eta, has_dt1=pos['dt1'][0] > -900, has_dt2=pos['dt2'][0] > -900,
                     found=dfound < 0.1, nsa_event=len(s), dr_found=dfound)
            # nearest SA by the found rule: its components
            if m is not None:
                ref = min(refs, key=lambda q: np.hypot(m.eta - q[0], dphi(m.phi, q[1])))
                r.update(near_tf=int(m.tf), near_pt=m.pt, near_deta=m.eta - ref[0], near_dphi=float(dphi(m.phi, ref[1])))
                if pos['dt1'][0] > -900:
                    r['near_dphi_mb1'] = float(dphi(m.phi, pos['dt1'][1])); r['near_deta_mb1'] = m.eta - pos['dt1'][0]
                    r['near_dr_mb1'] = float(np.hypot(r['near_deta_mb1'], r['near_dphi_mb1']))
                r['near_deta_vtx'] = m.eta - eta
            r['dr_mb1_any'] = mindr([pos['dt1']] if pos['dt1'][0] > -900 else [])[0]
            rows.append(r)
T = pd.DataFrame(rows)
L = T[~T.found]
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
print(f'#### {sample}: prompt barrel truth muons (pT>2, |eta|<0.83, with a station position) {len(T)}, found {int(T.found.sum())}, lost {len(L)}')
print('lost with no released SA muon in the event:', int((L.nsa_event == 0).sum()))
print('lost, nearest SA (found rule) dR bins: <0.2', int((L.dr_found < 0.2).sum()), ' 0.2-0.5', int(((L.dr_found >= 0.2) & (L.dr_found < 0.5)).sum()), ' >=0.5 or none', int((L.dr_found >= 0.5).sum()))
print('lost with an SA within dR 0.1 of the MB1 position:', int((L.dr_mb1_any < 0.1).sum()), ' within 0.2:', int((L.dr_mb1_any < 0.2).sum()))
print('lost: has MB1 position', int(L.has_dt1.sum()), ', has MB2 position', int(L.has_dt2.sum()))
print('found: has MB1', int(T[T.found].has_dt1.sum()), ' has MB2', int(T[T.found].has_dt2.sum()))
print('lost, nearest SA with dR<0.5: |deta| > 0.1 (station eta)', int(((L.dr_found < 0.5) & (L.near_deta.abs() > 0.1)).sum()), ', |dphi| > 0.1', int(((L.dr_found < 0.5) & (L.near_dphi.abs() > 0.1)).sum()))
print('lost |eta| distribution:', np.histogram(L.eta.abs(), bins=[0, 0.2, 0.4, 0.6, 0.7, 0.83])[0], 'all:', np.histogram(T.eta.abs(), bins=[0, 0.2, 0.4, 0.6, 0.7, 0.83])[0], 'bins 0,0.2,0.4,0.6,0.7,0.83')
cols = ['key', 'pt', 'eta', 'has_dt1', 'has_dt2', 'nsa_event', 'dr_found', 'near_tf', 'near_pt', 'near_deta', 'near_dphi', 'near_deta_vtx', 'near_dphi_mb1', 'dr_mb1_any']
print(L[[c for c in cols if c in L]].sort_values('dr_found').to_string(index=False, float_format=lambda x: f'{x:.3f}'))
T.to_csv(f'barrel_{sample}.csv', index=False)
