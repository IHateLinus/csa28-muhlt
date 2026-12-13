# barrel-loss-v2: for each lost muon that has a released SA built from its own stubs (category "SA at right phi, eta off"),
# list the SA's stubs with: theta digi or not (etaQuality 3 / 0), eta from the stub position z (asinh(z/R)), eta from the
# stub slope k (KMTF formula, KMTFCore.cc:1250-1258, applied to the stub k), and compare with the SA eta and the truth eta.
# Units: L1TPhase2GMTBarrelStubProcessor.cc:147-148 (z*1500/2^16 cm, k*2/2^16); R = 445, 526, 635, 730 cm (same file, line 122).
# Class assigned per muon (rules, in this order):
#   noTheta : no stub of the SA has a theta digi -> SA eta is the wheel-centre default (stub processor lines 150-182)
#   innerNoTheta : the innermost stub has no theta digi (its default k enters the last Kalman update)
#   kBad    : a theta stub of the SA has |eta_k - eta_z| > 0.1 (the TP slope disagrees with the TP position)
#   other
import sys, numpy as np, pandas as pd
R = {1: 445., 2: 526., 3: 635., 4: 730.}
for p in sys.argv[1:]:
    P = pd.read_csv(p + '_permuon.csv'); st = pd.read_csv(p + '_stubs.csv'); st = st[st.coll == 'stub_kmtf_KTHETA']
    L = P[(~P.found) & (P.n_sa_prompt_stored > 0)]
    rows = []
    for _, m in L.iterrows():
        e = st[(st.run == m.run) & (st.lumi == m.lumi) & (st.evt == m.evt)]
        out = []; cls = []
        stubs = m.sa_prompt_stored_stubs.split(';')
        for i, x in enumerate(stubs):
            w, s, stn, q, eq, k = x.split('/'); w, s, stn, k = int(w), int(s), int(stn), int(k[1:])
            z = e[(e.wheel == w) & (e.sector == s) & (e.station == stn) & (e.eta2 == k)].eta1.iloc[0]
            eta_z = np.arcsinh(z * 1500 / 65536 / R[stn]); eta_k = np.round(0.03602 * k + 0.6684) * np.pi / 4096
            out.append('MB%d W%+d %s eta_z=%+.2f eta_k=%+.2f' % (stn, w, eq, eta_z, eta_k))
            cls.append((eq, eta_z, eta_k, i == len(stubs) - 1))
        if all(c[0] == 'eq0' for c in cls): c = 'noTheta'
        elif cls[-1][0] == 'eq0': c = 'innerNoTheta'
        elif any(c[0] == 'eq3' and abs(c[1] - c[2]) > 0.1 for c in cls): c = 'kBad'
        else: c = 'other'
        rows.append(dict(evt='%d:%d:%d' % (m.run, m.lumi, m.evt), truth_eta=m.eta, sa_eta=m.sa_prompt_stored_eta, deta=m.sa_prompt_stored_eta - m.eta, cls=c, stubs=' | '.join(out)))
    T = pd.DataFrame(rows)
    pd.set_option('display.width', 300); pd.set_option('display.max_colwidth', 200)
    print(p, 'lost with own SA:', len(T)); print(T.sort_values('cls').to_string(index=False, float_format=lambda x: '%.3f' % x))
    print(T.cls.value_counts().to_string()); T.to_csv(p + '_wrong_eta.csv', index=False)
