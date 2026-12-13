#!/usr/bin/env python3
"""muhlt: follow-up of the independent check of sa-match 2026-12-13-v2 (13 Dec 2026).

Issue A (checker point 3): truth muons (pT > 2) with no SA muon passing the truth rule. Split into:
  no hits in any of DT st1, DT st2, CSC st1, CSC st2; hits but no prompt SA in the event; hits and SA muons, but none
  within dR < 0.1 (then the nearest distance with the same rule definition is given).
Issue B (checker point 9): truth muons (pT > 2) without a hit-associated general track (tp_trk = -1), per file:
  pT, eta, production vertex radius and z, mother pdgId, and the nearest general track in (eta, phi) at the vertex.
Issue C (checker point 4): truth muons in 0.83 <= |eta| < 1.24 matched to a barrel or endcap SA: their distances.
Issue D (deta tail): deta(SA, truth at the vertex) for SA muons associated by phi only:
  |dphi(SA, truth at the SA reference station)| < 0.05 and |deta| < 0.5, nearest in phi. Quantiles of |deta|.
usage: sa_issues.py <label>=<f1.root,f2.root> [<label>=...] > out.txt
"""
import sys
import numpy as np
import uproot

REF = {0: ['dt1'], 1: ['dt1', 'dt2', 'csc1', 'csc2'], 2: ['dt1', 'dt2', 'csc1', 'csc2'], 3: ['csc2'], 4: ['csc2']}
TFN = {0: 'barrel', 1: 'overlap', 2: 'overlap', 3: 'endcap', 4: 'endcap'}


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def region(ae):
    return 'A' if ae < 0.83 else 'B' if ae < 1.24 else 'C' if ae < 2.4 else 'D'


def run(label, files):
    print(f'===== {label}')
    nohits, nosa, far, farlist, crossl, detas = {}, {}, {}, [], [], {}
    for fn in files:
        t = uproot.open(fn)['probe/t'].arrays(library='np')
        nev = len(t['tp_pt'])
        notrk = []
        for i in range(nev):
            tpt = t['tp_pt'][i]
            k0 = (t['l1sa_kind'][i] == 0) & (t['l1sa_pt'][i] > 0)
            se, sp, stf, spt = t['l1sa_eta'][i][k0], t['l1sa_phi'][i][k0], t['l1sa_tf'][i][k0], t['l1sa_pt'][i][k0]
            for m in range(len(tpt)):
                if tpt[m] <= 2.0:
                    continue
                eta, phi = t['tp_eta'][i][m], t['tp_phi'][i][m]
                reg = region(abs(eta))
                st = {s: (t[f'tp_{s}_eta'][i][m], t[f'tp_{s}_phi'][i][m]) for s in ('dt1', 'dt2', 'csc1', 'csc2')}
                hit = {s for s, v in st.items() if v[0] > -900}
                # rule distance to every SA
                best, bj = np.inf, -1
                for j in range(len(se)):
                    for s in REF[int(stf[j])]:
                        if s in hit:
                            d = float(np.hypot(se[j] - eta, dphi(sp[j], st[s][1])))
                            if d < best:
                                best, bj = d, j
                if best >= 0.1:
                    if not hit:
                        nohits[reg] = nohits.get(reg, 0) + 1
                    elif len(se) == 0:
                        nosa[reg] = nosa.get(reg, 0) + 1
                    else:
                        far[reg] = far.get(reg, 0) + 1
                        farlist.append((reg, round(float(tpt[m]), 1), round(float(eta), 2), sorted(hit),
                                        round(best, 3) if np.isfinite(best) else 'inf',
                                        TFN.get(int(stf[bj]), '-') if bj >= 0 else '-',
                                        round(float(spt[bj]), 1) if bj >= 0 else '-', len(se)))
                elif reg == 'B' and TFN[int(stf[bj])] != 'overlap':
                    crossl.append((round(float(tpt[m]), 1), round(float(eta), 2), TFN[int(stf[bj])], round(best, 3)))
                # issue D: phi-only association
                bp, bjj = 0.05, -1
                for j in range(len(se)):
                    if abs(se[j] - eta) >= 0.5:
                        continue
                    for s in REF[int(stf[j])]:
                        if s in hit and abs(dphi(sp[j], st[s][1])) < bp:
                            bp, bjj = abs(dphi(sp[j], st[s][1])), j
                if bjj >= 0:
                    detas.setdefault(TFN[int(stf[bjj])], []).append(abs(float(se[bjj] - eta)))
                # issue B
                if t['tp_trk'][i][m] < 0:
                    te, tph, tpt2 = t['trk_eta'][i], t['trk_phi'][i], t['trk_pt'][i]
                    dd = np.hypot(te - eta, dphi(tph, phi))
                    jn = int(np.argmin(dd)) if len(dd) else -1
                    notrk.append((i, round(float(tpt[m]), 1), round(float(eta), 2),
                                  round(float(np.hypot(t['tp_vx'][i][m], t['tp_vy'][i][m])), 2),
                                  round(float(t['tp_vz'][i][m]), 1), int(t['tp_motherId'][i][m]),
                                  round(float(dd[jn]), 4) if jn >= 0 else '-', round(float(tpt2[jn]), 1) if jn >= 0 else '-'))
        print(f'  file {fn.split("/")[-2]}: events {nev}, truth muons pT>2 without a hit-associated track: {len(notrk)}')
        for x in notrk:
            print('    event %s pt %s eta %s vertex r %s z %s mother %s | nearest track dR %s pt %s' % x)
    print('  Issue A, truth muons with no SA at dR < 0.1, by region: no hits in the 4 stations', nohits,
          '| hits, no prompt SA in event', nosa, '| hits and SA muons, none within 0.1', far)
    print('  region, truth pT, truth eta, stations with hits, nearest rule distance, its SA kind and pT, prompt SA in event:')
    for x in sorted(farlist):
        print('    ', x)
    print('  Issue C, overlap-region truth muons matched to a barrel or endcap SA (pT, eta, SA kind, distance):', crossl)
    print('  Issue D, |deta(SA, truth at vertex)| for phi-only association (|dphi at station| < 0.05, |deta| < 0.5):')
    for k, v in detas.items():
        v = np.array(v)
        q = np.quantile(v, [0.68, 0.95, 0.99, 1.0])
        print(f'    {k}: N {len(v)}, 68% {q[0]:.3f}, 95% {q[1]:.3f}, 99% {q[2]:.3f}, max {q[3]:.3f}, '
              f'above 0.1: {int((v > 0.1).sum())}')


if __name__ == '__main__':
    for a in sys.argv[1:]:
        lab, fl = a.split('=', 1)
        run(lab, fl.split(','))
