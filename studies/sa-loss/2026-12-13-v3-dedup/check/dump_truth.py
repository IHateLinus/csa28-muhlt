# Independent check (13 Dec 2026): dump truth TPs from probe ntuples to a pickle.
# usage: python3 dump_truth.py <out.pkl> <probe1.root> [probe2.root ...]
import sys, pickle
import ROOT

out = sys.argv[1]
POS = ["csc2", "dt2", "csc1", "dt1"]  # order = reference priority
res = {}
for fn in sys.argv[2:]:
    f = ROOT.TFile.Open(fn)
    t = f.Get("probe/t")
    for ev in t:
        k = (int(ev.run), int(ev.lumi), int(ev.evt))
        tps = []
        for i in range(ev.tp_pt.size()):
            d = dict(pt=ev.tp_pt[i], eta=ev.tp_eta[i], phi=ev.tp_phi[i], vx=ev.tp_vx[i], vy=ev.tp_vy[i])
            for p in POS:
                d[p] = (getattr(ev, "tp_%s_eta" % p)[i], getattr(ev, "tp_%s_phi" % p)[i])
            tps.append(d)
        if k in res:
            print("WARNING duplicate event id", k, fn)
        res[k] = dict(tps=tps, file=fn)
    f.Close()
pickle.dump(res, open(out, "wb"))
print(out, "events", len(res))
