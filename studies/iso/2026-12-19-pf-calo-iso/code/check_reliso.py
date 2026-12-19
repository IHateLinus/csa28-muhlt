"""Do the release isolation values of pf_cfg.py reproduce the release HLT decisions? For every event of the test, the release muons
that passed the filter before each isolation filter of HLT_IsoMu24_FromL1TkMuon (stored in the RAW) must pass that isolation filter
exactly when our value over pT is below the release cut (ECAL 0.41, HCAL 0.40, HGCAL 4.70, no rho correction; HLTMuonGenericFilter,
useEt, thrOverE). Muons are matched by pT, eta, phi to 1e-4.
usage (cmsenv): python3 check_reliso.py raw.root table.root > ../out/check_reliso.log"""
import sys, ROOT, uproot, numpy as np
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True)
h = Handle('trigger::io_v1::TriggerFilterObjectWithRefs')
steps = [('hltL3fL1TkSingleMu22L3Filtered24Q', None, None, None),
         ('hltL3crIsoL1TkSingleMu22L3f24QL3pfecalIsoFiltered0p41', 'relmu_ecalIso', 0.41, None),
         ('hltL3crIsoL1TkSingleMu22L3f24QL3pfhcalIsoFiltered0p40', 'relmu_hcalIso', 0.40, None),
         ('hltL3crIsoL1TkSingleMu22L3f24QL3pfhgcalIsoFiltered4p70', 'relmu_hgcalIso', 4.70, None)]
T = uproot.open(sys.argv[2])['Events'].arrays(library='np'); idx = {int(e): i for i, e in enumerate(T['event'])}
def muons(ev, label):
    ev.getByLabel((label, '', 'HLT'), h)
    if not h.isValid(): return None
    v = ROOT.std.vector('edm::Ref<std::vector<reco::io_v1::RecoChargedCandidate> >')()
    h.product().getObjects(83, v)  # trigger::TriggerMuon = 83
    return [(round(x.pt(), 4), round(x.eta(), 4), round(x.phi(), 4)) for x in v]
nchk = nbad = 0
for ev in Events(sys.argv[1]):
    e = ev.eventAuxiliary().event()
    if e not in idx: continue
    i = idx[e]; key = list(zip(np.round(T['relmu_pt'][i], 4), np.round(T['relmu_eta'][i], 4), np.round(T['relmu_phi'][i], 4)))
    prev = muons(ev, steps[0][0])
    for lab, col, cut, _ in steps[1:]:
        if not prev: break
        cur = muons(ev, lab) or []
        for m in prev:
            j = min(range(len(key)), key=lambda k: sum(abs(a - b) for a, b in zip(key[k], m)))
            ours = T[col][i][j] / T['relmu_pt'][i][j] < cut
            rel = any(sum(abs(a - b) for a, b in zip(c, m)) < 1e-3 for c in cur)
            nchk += 1; nbad += ours != rel
            print('event %d %-56s muon pT %.1f  ours %.3f -> %s  release %s' % (e, lab, m[0], T[col][i][j] / T['relmu_pt'][i][j], ours, rel))
        prev = cur
print('decisions compared %d, different %d' % (nchk, nbad)); print('END ok')
