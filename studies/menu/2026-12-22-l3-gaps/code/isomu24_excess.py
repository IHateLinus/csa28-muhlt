"""Study B, IsoMu24 events passed with our muons (M) and failed with the release muons (R), 22 Dec 2026 (master's request 23:21 PT).
For each such event:
- where the release path stopped: the module at the TriggerResults index of HLT_IsoMu24_FromL1TkMuon (R), named from the R path module order
  (written by dump_isomu24_order.py, given as argument);
- our candidate muons that can fire the path: muhltL3Muons candidates with pT > 24 GeV and |eta| < 2.4, with our isolation decision
  (muhltIso025: barrel track iso < 0.25, endcap track iso < 0.15 and HGCAL sumSub/pT < 0.738) [I: the path's filter objects are not stored, so the firing muon is not known exactly];
- their generator match (genParticles HLTX, muon within dR 0.01): prompt flag (statusFlags isPrompt), mother pdgId;
- the release L3 candidates (hltPhase2L3MuonCandidates) within dR 0.01 of that muon: pT and the release HGCAL layer-cluster isolation
  (sum/pT, the only release isolation map stored in study B; the ECAL, HCAL and track isolation maps are not stored).
usage: isomu24_excess.py <order.txt> <study B output dir> <sample> [...]   (FWLite, CMSSW env). NOT CHECKED."""
import sys, math, glob
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from DataFormats.FWLite import Events, Handle
import amap
ORDER = open(sys.argv[1]).read().split()
PATH = 'HLT_IsoMu24_FromL1TkMuon'
htr = Handle('edm::TriggerResults'); hc = Handle('std::vector<reco::io_v1::RecoChargedCandidate>')
hg = Handle('std::vector<reco::io_v1::GenParticle>'); hv = Handle('edm::ValueMap<float>'); hb = Handle('edm::ValueMap<bool>')
hm = Handle('edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >')
HG = 'hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00'
def dr(a, b):
    d = abs(a.phi() - b.phi()); d = 2 * math.pi - d if d > math.pi else d
    return math.hypot(a.eta() - b.eta(), d)
def drv(e1, p1, e2, p2):
    d = abs(p1 - p2); d = 2 * math.pi - d if d > math.pi else d
    return math.hypot(e1 - e2, d)
def trig(e):
    e.getByLabel('TriggerResults', '', 'HLTX', htr); names = e.object().triggerNames(htr.product())
    i = names.triggerIndex(PATH); return htr.product().accept(i), htr.product().index(i)
def mother(g):
    m = g
    while m.numberOfMothers() and abs(m.mother(0).pdgId()) == 13: m = m.mother(0)
    return m.mother(0).pdgId() if m.numberOfMothers() else 0
base = sys.argv[2]
for s in sys.argv[3:]:
    R, M = {}, {}
    for side, D in (('R', R), ('M', M)):
        for e in Events(glob.glob(f'{base}/{s}/{side}/out*.root')[0]):
            a = e.eventAuxiliary(); D[(a.luminosityBlock(), a.event())] = (trig(e))
    excess = sorted(k for k in M if M[k][0] and k in R and not R[k][0])
    print(f'## {s}: events {len(M)}, IsoMu24 R {sum(v[0] for v in R.values())} M {sum(v[0] for v in M.values())}, M only {len(excess)}, '
          f'R only {sum(1 for k in R if R[k][0] and k in M and not M[k][0])}')
    rel = {}
    for e in Events(glob.glob(f'{base}/{s}/R/out*.root')[0]):
        a = e.eventAuxiliary(); k = (a.luminosityBlock(), a.event())
        if k not in excess: continue
        e.getByLabel('hltPhase2L3MuonCandidates', '', 'HLTX', hc); C = list(hc.product()) if hc.isValid() else []
        e.getByLabel(HG, '', 'HLTX', hm); V = amap.values(hm.product(), C) if hm.isValid() and C else {}   # {index: value}
        rel[k] = [(c.pt(), c.eta(), c.phi(), V.get(j)) for j, c in enumerate(C)]   # numbers only: FWLite reuses the objects' memory
    for e in Events(glob.glob(f'{base}/{s}/M/out*.root')[0]):
        a = e.eventAuxiliary(); k = (a.luminosityBlock(), a.event())
        if k not in excess: continue
        idx = R[k][1]; stop = ORDER[idx] if idx < len(ORDER) else f'index {idx}'
        e.getByLabel('muhltL3Muons', '', 'HLTX', hc); C = list(hc.product())
        e.getByLabel('muhltIso025', 'value', 'HLTX', hv); e.getByLabel('muhltIso025', '', 'HLTX', hb)
        e.getByLabel('genParticles', '', 'HLTX', hg); G = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1]
        print(f'event {k[1]} lumi {k[0]}: release path stopped at {stop} (index {idx})')
        for i, c in enumerate(C):
            if c.pt() < 24 or abs(c.eta()) > 2.4: continue
            iso = hv.product().get(i); ok = bool(hb.product().get(i))
            gm = [g for g in G if dr(g, c) < 0.01]
            gs = (f'gen pT {gm[0].pt():.1f} {"prompt" if gm[0].statusFlags().isPrompt() else "not prompt"} mother {mother(gm[0])}' if gm else 'no gen muon within 0.01')
            rl = [r for r in rel.get(k, []) if drv(r[1], r[2], c.eta(), c.phi()) < 0.01]
            rs = (f'release L3 pT {rl[0][0]:.1f} HGCAL iso {rl[0][3]:.2f} GeV' if rl and rl[0][3] is not None else
                  (f'release L3 pT {rl[0][0]:.1f}' if rl else 'no release L3 candidate within 0.01'))
            print(f'  ours pT {c.pt():.1f} eta {c.eta():+.2f} track iso {iso:.3f} isolated {ok} | {gs} | {rs}')
