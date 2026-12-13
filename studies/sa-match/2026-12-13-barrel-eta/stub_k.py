"""Barrel GMT stubs with a theta segment: is their slope k (and z) what the truth muon gives?
SingleMuPt10 only (the stubs exist only for these 500 events: sa-loss 2026-12-13-v1 tables-v1/gmt_stubs.csv, events
1001-8300, CMSSW_20_1_0_pre5, the same events as probe-v7 singlemupt10 f1 and f2to5).

Stub k in the CSV is offline_eta2 = kPhys = k * 2/2^16 with k = ap_int<16>(thetaDigi.k())
(L1TPhase2GMTBarrelStubProcessor.cc:146-148, 177-179), z is offline_eta1 = z * 1500/2^16 cm.
The theta digi k is the local slope of the theta superlayer fit times 2^15 (DTTrigPhase2Prod.cc:1034,
MuonPathSLFitter.cc:381, constants.h:368), declared int, so a slope |k| >= 1 does not fit into ap_int<16> and wraps.
Truth slope: k_true = sinh(eta truth at the vertex) (= cot theta, straight line in r-z, an approximation),
truth z: tp_dt1_z (MB1) and tp_dt2_z (MB2) sim hit means; MB3, MB4 z from r_station * sinh(eta).
The wrapped truth slope: k_wrap = k_true - 2 sign(k_true) for |k_true| >= 1, else k_true.

Stubs used: bx 0, barrel (type 1), etaQuality 3 (theta), |dphi(stub, truth phi at MB1 or MB2)| < 0.1, one truth muon
per stub (nearest in phi). Prompt truth muons pT > 2 GeV with DT sim hits.

usage: stub_k.py <outdir>
"""
import sys, os, csv, math
import numpy as np
import uproot

FILES = ['/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f1/probe_numEvent100.root',
         '/ceph/users/yagil/muhlt/probe-v7/singlemupt10-pre5-pu200-d128-f2to5/probe_numEvent400.root']
STUBS = os.path.expanduser('~/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v1/tables-v1/gmt_stubs.csv')
RST = [445., 526., 635., 730.]  # L1TPhase2GMTBarrelStubProcessor.cc:122


def dphi(a, b):
    return (a - b + np.pi) % (2 * np.pi) - np.pi


def main(outdir):
    st = {}
    for r in csv.DictReader(open(STUBS)):
        if r['type'] == '1' and r['bx'] == '0':
            st.setdefault(int(r['evt']), []).append(r)
    br = ['evt', 'tp_pt', 'tp_eta', 'tp_phi', 'tp_vx', 'tp_vy', 'tp_dt1_phi', 'tp_dt1_z', 'tp_dt2_phi', 'tp_dt2_z', 'tp_ndt']
    parts = [uproot.open(f)['probe/t'].arrays(br, library='np') for f in FILES]
    a = {b: np.concatenate([p[b] for p in parts]) for b in br}
    out = []
    for ie in range(len(a['evt'])):
        ev = int(a['evt'][ie])
        mus = []
        for t in range(len(a['tp_pt'][ie])):
            if a['tp_pt'][ie][t] <= 2 or math.hypot(a['tp_vx'][ie][t], a['tp_vy'][ie][t]) >= 1 or a['tp_ndt'][ie][t] == 0:
                continue
            ph = a['tp_dt1_phi'][ie][t] if a['tp_dt1_z'][ie][t] > -900 else a['tp_dt2_phi'][ie][t]
            if ph < -900:
                continue
            mus.append((t, float(ph)))
        for s in st.get(ev, []):
            if not mus:
                break
            sp = float(s['phi1'])
            t, ph = min(mus, key=lambda m: abs(dphi(sp, m[1])))
            if abs(dphi(sp, ph)) >= 0.1:
                continue
            eta = float(a['tp_eta'][ie][t]); stn = int(s['depth'])
            ktrue = math.sinh(eta)
            kwrap = ktrue - 2 * math.copysign(1, ktrue) if abs(ktrue) >= 1 else ktrue
            zt = {1: a['tp_dt1_z'][ie][t], 2: a['tp_dt2_z'][ie][t]}.get(stn, -999.)
            if zt < -900:
                zt = RST[stn - 1] * ktrue
            out.append(dict(evt=ev, itp=t, tp_pt=float(a['tp_pt'][ie][t]), tp_eta=eta, station=stn, wheel=int(s['eta_region']),
                            eq=int(s['etaQuality']), q=int(s['quality']), z=float(s['eta1']), k=float(s['eta2']),
                            z_true=float(zt), k_true=ktrue, k_wrap=kwrap))
    keys = list(out[0].keys())
    with open(os.path.join(outdir, 'stub_k_singlemupt10.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader()
        for r in out:
            w.writerow({k: (f'{v:.5f}' if isinstance(v, float) else v) for k, v in r.items()})
    print('stubs matched', len(out))


if __name__ == '__main__':
    main(sys.argv[1])
