"""MD-9 reader (22 Dec 2026): for each rerun event (run_isorerun.sh), the release L3 candidates above 24 GeV with the release IsoMu24
isolation values against their cuts:
- ECAL: hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000 / pT < 0.41;
- HCAL: hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000 / pT < 0.40;
- HGCAL: hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00, printed in GeV (cut 4.70, its use in the filter
  not decoded here);
- track: the combinedRelativeIsoDeposits value map of the regional track isolation, cut 0.07, keyed by the candidate's track.
Also the release path decision and stop index, to check the rerun reproduces study B. Our values are read from study B (isomu24_excess_5744401.txt).
usage: read_isorerun.py <rerun dir> <order file>   (FWLite, CMSSW env). NOT CHECKED."""
import sys, glob, os
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from DataFormats.FWLite import Events, Handle
import amap
ORDER = open(sys.argv[2]).read().split()
T = 'edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hc = Handle('std::vector<reco::io_v1::RecoChargedCandidate>'); htr = Handle('edm::TriggerResults'); hd = Handle('edm::ValueMap<double>')
M = {'ECAL': ('hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000', 0.41), 'HCAL': ('hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000', 0.40),
     'HGCAL': ('hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00', None)}
H = {k: Handle(T) for k in M}
TRK = 'hltPhase2L3MuonsTrkIsoRegionalNewdR0p3dRVeto0p005dz0p25dr0p20ChisqInfPtMin0p0Cut0p07'
for d in sorted(glob.glob(os.path.join(sys.argv[1], '*/'))):
    f = glob.glob(d + 'out*.root')
    if not f:
        print(f'## {os.path.basename(d.rstrip("/"))}: no output'); continue
    n = 0
    for e in Events(f[0]):
        n += 1; a = e.eventAuxiliary()
        e.getByLabel('TriggerResults', '', 'HLTX', htr); names = e.object().triggerNames(htr.product()); i = names.triggerIndex('HLT_IsoMu24_FromL1TkMuon')
        acc = htr.product().accept(i); idx = htr.product().index(i)
        print(f'event {a.event()} lumi {a.luminosityBlock()}: release IsoMu24 {"pass" if acc else "fail"}, stopped at {ORDER[idx] if idx < len(ORDER) else idx}')
        e.getByLabel('hltPhase2L3MuonCandidates', '', 'HLTX', hc)
        if not hc.isValid(): print('  no release L3 candidates'); continue
        C = list(hc.product()); V = {}
        for k, (lab, cut) in M.items():
            e.getByLabel(lab, '', 'HLTX', H[k]); V[k] = amap.values(H[k].product(), C) if H[k].isValid() and C else {}
        e.getByLabel(TRK, 'combinedRelativeIsoDeposits', 'HLTX', hd)
        for j, c in enumerate(C):
            if c.pt() < 24: continue
            s = f'  release L3 pT {c.pt():.1f} eta {c.eta():+.2f}'
            for k, (lab, cut) in M.items():
                v = V[k].get(j)
                s += f' | {k} ' + ('not run' if v is None else (f'{v / c.pt():.3f} (cut {cut})' if cut else f'{v:.2f} GeV'))
            # the map is keyed by the input candidates (hltPhase2L3MuonCandidates): one product, same order, checked by its size
            t = hd.product().get(j) if hd.isValid() and hd.product().idSize() == 1 and hd.product().size() == len(C) else None
            s += ' | track ' + ('not run' if t is None else f'{t:.3f} (cut 0.07)')
            print(s)
    print(f'## {os.path.basename(d.rstrip("/"))}: events {n}')
