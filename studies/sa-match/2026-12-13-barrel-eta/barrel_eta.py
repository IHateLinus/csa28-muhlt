"""Why do some barrel (KMTF) SA muons have an eta off by 0.5 to 1.0 while their phi is right?
(request of A. Yagil, 13 Dec 2026 13:07 PT, "agree", sa-match 2026-12-13-v5/plots README plot 3)

Population: prompt truth muons (production r < 1 cm), pT > 2 GeV, of the five v5 samples, whose PX association
(nearest SA in phi within 0.05 of the truth at MB1, no eta bound, made here) is a barrel SA with the true track at MB1.
in_PW and in_P flag whether the PW (|deta| < 1.0) and P (|deta| < 0.5) associations pick the same SA. Before: PW association
(nearest SA in phi within 0.05 of the truth at MB1, |eta(SA) - eta(truth)| < 1.0, sa_window_plots.py assoc) is a barrel
(bmtf) SA, with the true track at MB1 (PW_trkok). The "31" are those with |dphi(SA, track at MB1)| < 0.08 and
0.5 <= |eta(SA) - eta(track)| < 1.0, the selection of sa_window_plots.py line 516.

What the ntuple has per barrel SA: eta, hwEta, pt, qual, and from the KMTF rerun the number of stubs (rsa_nstub).
It has no KMTF kSlope, zPosition, wheel, hitPattern or theta pattern, and no stubs.
KMTF sets eta from kSlope alone (KMTFCore.cc:1249-1252, 1279): hwEta = round(0.03602 kSlope + 0.6684), eta = hwEta pi/2^12.
So kSlope is read back from hwEta to +-14 units (1 hwEta unit = 27.8 kSlope units).
kSlope is 16 bit signed with digitisation 2^15 per unit of z/r (L1TPhase2GMTBarrelStubProcessor.cc:148), so
|kSlope| <= 32767 means |z/r| < 1 and |eta(SA)| <= round(0.03602*32767+0.6684) pi/4096 = 0.9058.
A stub without a theta segment carries the wheel centre z and k = z_centre / R_station (lines 150-182),
the hwEta such a stub alone would give is listed per wheel and station (NOTHETA table).

SingleMuPt10 only: the GMT stubs of these 500 events (sa-loss 2026-12-13-v1 tables-v1/gmt_stubs.csv, same events
1001-8300, same release) give per stub its wheel, station, etaQuality (3 theta, 0 none), z and k (offline units).

usage: barrel_eta.py <outdir>   (cmsenv python, CPU)
"""
import sys, os, csv, math
import numpy as np
import uproot
sys.path.insert(0, os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-match/2026-12-13-v5/plots'))
import sa_window_plots as W  # imports sa_match as S; SAMPLES, assoc
S = W.S

STUBS = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v1/tables-v1/gmt_stubs.csv')
LSB = math.pi / 4096
M_ETA, B_ETA = 0.03602, 0.66840   # KMTFCore.cc:1249-1250 (ap_ufixed<18,0>: 0.03602 -> 9442/2^18 = 0.036018, 0.6684 -> 0.668396)
M_Q, B_Q = round(M_ETA * 2**18) / 2**18, round(B_ETA * 2**18) / 2**18
ZC = {0: 22, 1: 11730, 2: 23327, -1: -11697, -2: -23290}  # L1TPhase2GMTBarrelStubProcessor.cc:118-120
RST = [445., 526., 635., 730.]                              # line 122


def hweta_of_k(k):
    return int(round(M_Q * k + B_Q))


def k_notheta(wheel, station):
    zc = ZC[wheel] * 1500. / 65536
    k = int(zc / RST[station - 1] * 32768.)
    return max(-32768, min(32767, k))


NOTHETA = {(w, s): hweta_of_k(k_notheta(w, s)) for w in (-2, -1, 0, 1, 2) for s in (1, 2, 3, 4)}
# nominal wheel edges in z (cm), from the wheel centres above (+-268.5, +-533.6 cm, length about 265 cm). Not read
# from the geometry: used only to label which wheel the truth crosses at MB1 and MB2.
def wheel_of_z(z):
    if z < -900:
        return -9
    a = abs(z)
    w = 0 if a < 134 else (1 if a < 401 else (2 if a < 667 else 3))
    return int(math.copysign(w, z)) if w else 0


def load_stubs():
    st = {}
    for r in csv.DictReader(open(STUBS)):
        if r['type'] != '1' or r['bx'] != '0':
            continue
        st.setdefault(int(r['evt']), []).append(dict(wheel=int(r['eta_region']), st=int(r['depth']), q=int(r['quality']),
                                                    eq=int(r['etaQuality']), phi=float(r['phi1']), z=float(r['eta1']),
                                                    k=float(r['eta2'])))
    return st


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


BR = ['evt', 'run', 'lumi', 'l1sa_kind', 'l1sa_pt', 'l1sa_eta', 'l1sa_phi', 'l1sa_tf', 'l1sa_hweta', 'l1sa_hwpt', 'l1sa_hwphi',
      'l1sa_qual', 'rsa_hwpt', 'rsa_hweta', 'rsa_hwphi', 'rsa_nstub', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_q', 'tp_vx', 'tp_vy',
      'tp_ndt', 'tp_nst_dt', 'tp_trk', 'trk_pt', 'trk_eta', 'trk_mb1_phi', 'trk_mb1_eta', 'trk_mb1_z', 'trk_me2_phi'] + \
     [f'tp_{s}_{c}' for s in ('dt1', 'dt2', 'csc1', 'csc2') for c in ('eta', 'phi', 'r', 'z')]


def main(outdir):
    stubs = load_stubs()
    rows = []
    for name, refdir, files in W.SAMPLES:
        a = {}
        parts = [uproot.open(f)['probe/t'].arrays(BR, library='np') for f in files]
        for b in BR:
            a[b] = np.concatenate([p[b] for p in parts])
        for ie in range(len(a['evt'])):
            g = lambda b: np.asarray(a[b][ie])
            sk = g('l1sa_kind') == 0
            sa = {c: g(f'l1sa_{c}')[sk] for c in ('pt', 'eta', 'phi', 'tf', 'hweta', 'hwpt', 'hwphi', 'qual')}
            tpt, tet, sp = g('trk_pt'), g('trk_eta'), g('trk_mb1_phi')
            for t in range(len(g('tp_pt'))):
                pt = float(g('tp_pt')[t])
                if pt <= S.TP_PT_MIN:
                    continue
                if math.hypot(g('tp_vx')[t], g('tp_vy')[t]) >= 1.0:
                    continue
                ref = {'vtx': (float(g('tp_eta')[t]), float(g('tp_phi')[t]))}
                for s in S.REFS[1:]:
                    ref[s] = (float(g(f'tp_{s}_eta')[t]), float(g(f'tp_{s}_phi')[t]))
                best, tbest, nrule, pbest, pwbest = W.assoc(None, t, sa, ref, 1.0)
                # PX: the same phi-only association with no eta bound (diagnostic made here, not a decided definition)
                pxbest = W.assoc(None, t, sa, ref, 99.)[4]
                j = pxbest
                if j < 0 or int(sa['tf'][j]) != 0:
                    continue
                jt = int(g('tp_trk')[t])
                if jt < 0 or not (tpt[jt] > S.TRK_PT_MIN and sp[jt] > -900):
                    continue
                de_trk = float(sa['eta'][j] - tet[jt])
                dp_trk = float(S.dphi(sa['phi'][j], sp[jt]))
                hw = int(sa['hweta'][j])
                # KMTF rerun SA with the same hw words -> number of stubs
                m = (g('rsa_hwpt') == sa['hwpt'][j]) & (g('rsa_hweta') == hw) & (g('rsa_hwphi') == sa['hwphi'][j])
                nstub = int(g('rsa_nstub')[np.argmax(m)]) if m.any() else -1
                z1, r1, z2, r2 = (float(g('tp_dt1_z')[t]), float(g('tp_dt1_r')[t]), float(g('tp_dt2_z')[t]),
                                  float(g('tp_dt2_r')[t]))
                # what KMTF would give from the true z/r at MB1 (or MB2), with the same 16-bit clamp and linear map
                zr = z1 / r1 if z1 > -900 else (z2 / r2 if z2 > -900 else np.nan)
                hw_true = hweta_of_k(max(-32768, min(32767, int(zr * 32768)))) if not np.isnan(zr) else -99999
                # other barrel SA (any eta) within 0.05 in phi of the truth at MB1
                ref1 = ref['dt1'][1] if ref['dt1'][0] > -900 else ref['dt2'][1]
                nother = int(sum(1 for i in range(len(sa['pt'])) if i != j and sa['pt'][i] > 0 and int(sa['tf'][i]) == 0
                                 and abs(S.dphi(sa['phi'][i], ref1)) < 0.05))
                r = dict(sample=name, event=ie, run=int(a['run'][ie]), lumi=int(a['lumi'][ie]), evt=int(a['evt'][ie]),
                         tp_pt=pt, tp_eta=ref['vtx'][0], tp_phi=ref['vtx'][1], tp_q=int(g('tp_q')[t]),
                         dt1_z=z1, dt1_r=r1, dt2_z=z2, dt2_r=r2, wheel_mb1=wheel_of_z(z1), wheel_mb2=wheel_of_z(z2),
                         tp_ndt=int(g('tp_ndt')[t]), tp_nst_dt=int(g('tp_nst_dt')[t]),
                         sa_pt=float(sa['pt'][j]), sa_eta=float(sa['eta'][j]), sa_hweta=hw, sa_qual=int(sa['qual'][j]),
                         ksl_from_hweta=round((hw - B_Q) / M_Q), sa_nstub=nstub, hweta_from_true_zr=hw_true,
                         de_trk=de_trk, dp_trk=dp_trk, de_truth=float(sa['eta'][j] - ref['vtx'][0]),
                         in_P=int(pbest == j), in_PW=int(pwbest == j), has_T=int(tbest >= 0), n_other_barrel_sa=nother,
                         in31=int(pwbest == j and abs(dp_trk) < S.WIN_DPHI and 0.5 <= abs(de_trk) < 1.0))
                # no-theta signature: SA hwEta equal to the value a single no-theta stub of the crossed wheel gives
                r['hweta_notheta_st1'] = NOTHETA.get((r['wheel_mb1'], 1), -99999) if abs(r['wheel_mb1']) <= 2 else -99999
                # SingleMuPt10: stubs within 0.15 rad of the truth phi at MB1, sorted by station
                r['stubs'] = ''
                r['n_st_theta'] = r['n_st_notheta'] = r['n_theta_k_flipped'] = r['n_theta_k_off03'] = -1
                if name == 'SingleMuPt10':
                    near = [s for s in stubs.get(r['evt'], []) if abs(dphi(s['phi'], ref1)) < 0.15]
                    near.sort(key=lambda s: (s['st'], s['wheel']))
                    r['stubs'] = ' '.join(f"MB{s['st']}w{s['wheel']:+d}{'T' if s['eq'] > 0 else 'n'}(z{s['z']:.0f},k{s['k']:.2f})"
                                          for s in near)
                    r['n_st_theta'] = len({s['st'] for s in near if s['eq'] > 0})
                    r['n_st_notheta'] = len({s['st'] for s in near if s['eq'] == 0})
                    # theta stubs whose slope k has the opposite sign to the truth slope sinh(eta) (truth |sinh(eta)| > 0.1)
                    kt = math.sinh(ref['vtx'][0])
                    r['n_theta_k_flipped'] = sum(1 for s in near if s['eq'] > 0 and abs(kt) > 0.1 and s['k'] * kt < 0)
                    r['n_theta_k_off03'] = sum(1 for s in near if s['eq'] > 0 and abs(s['k'] - kt) > 0.3)
                rows.append(r)
    keys = list(rows[0].keys())
    with open(os.path.join(outdir, 'barrel_sa_pw.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f'{v:.5f}' if isinstance(v, float) else v) for k, v in r.items()})
    with open(os.path.join(outdir, 'notheta_hweta.csv'), 'w') as f:
        f.write('wheel,station,k_notheta,hweta,eta\n')
        for (wh, s), h in sorted(NOTHETA.items()):
            f.write(f'{wh},{s},{k_notheta(wh, s)},{h},{h * LSB:.4f}\n')
    print('rows', len(rows), 'in31', sum(r['in31'] for r in rows), 'in_PW', sum(r['in_PW'] for r in rows))


if __name__ == '__main__':
    main(sys.argv[1])
