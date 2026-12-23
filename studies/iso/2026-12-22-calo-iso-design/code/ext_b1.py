# ext_b1.py (23 Dec 2026): per-muon and per-generator-muon tables for PLAN_B1_v3.md from one B1 job output (side M). FWLite, CMSSW env.
# usage: ext_b1.py <job dir> <out json>
# Per event: parity (event number), generator vertex z, the L1 seed bits of the two legs (pSingleTkMuon22, pPuppiTauTkMuon42_18,
#   decisionBeforeBxMaskAndPrescale), rho (hltFixedGridRhoFastjetAll).
# Per HLT muon (muhltL3Muons, the paths' collection; muhltGlobalMuons is its copy in the same order, checked):
#   in24 / in20 = the muon is in the leg's L3 pT filter (muhltL3fL1TkSingleMu22L3Filtered24Q, muhltL3fL1TkSingleMu18Filtered20): "reached
#   the isolation step" (the filter product exists only when the path got there; the path's L1 filter precedes it);
#   track isolation, two definitions: r03 = isolationR03().sumPt of muhltGlobalMuons (release offline definition, V6), tki = MuhltTrackIso
#   (hltGeneralTracks pT > 0.8, dR < 0.3 at the track direction, |dz - dz_mu| < 0.05 cm, own track excluded), both sums in GeV;
#   hgsub = HGCAL depth isolation sumSub (muhltHgcalIso, GeV, endcap muons), l1pt = highest corrected L1 tracker muon pT
#   (muhltTkMuonsGmtFix) within dR < 0.3, for the muon-only IsoMu20 option;
#   menu decision iso025 (muhltIso025, barrel track < 0.25, endcap track < 0.15 and HGCAL depth < 0.738) and its value;
#   calorimeter B1 inputs: ECAL and HCAL PF cluster pT summed in annuli of dR around the muon direction at the vertex (as the release
#   producers), edges ANN, for cluster pT thresholds THR;
#   generator class (PLAN_B1_v3 definitions): prompt (status 1 muon within dR < 0.1 whose chain through muons and taus reaches a W or Z),
#   b / c / light (non-prompt generator muon, the heaviest hadron flavour among its ancestors), pileup (no generator muon within 0.1 and
#   |vz - generator vertex z| > 0.1 cm), hadron (no generator muon, a generator charged hadron within dR < 0.05), other.
# Per generator prompt muon (|eta| < 2.4): pt, eta, the HLT muon matched (dR < 0.1, nearest), for the path efficiency.
import sys, glob, json, math
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, "/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code"); import amap   # stale-value-safe AssociationMap reader
d, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob("%s/out*.root" % d))
ANN = [0., 0.01, 0.02, 0.05, 0.1, 0.2, 0.3]
THR = [0., 1.]
H = lambda t: Handle(t)
hm = H("std::vector<reco::io_v1::Muon>"); hg_ = H("std::vector<reco::io_v1::Muon>"); ht = H("std::vector<reco::io_v1::Track>")
hgen = H("std::vector<reco::io_v1::GenParticle>"); hx = H("ROOT::Math::PositionVector3D<ROOT::Math::Cartesian3D<float>,ROOT::Math::DefaultCoordinateSystemTag>")
hf = H("trigger::io_v1::TriggerFilterObjectWithRefs"); hgt = H("std::map<std::string,l1t::io_v1::P2GTAlgoBlock>")
hrho = H("double"); hE = H("std::vector<reco::io_v1::PFCluster>"); hH = H("std::vector<reco::io_v1::PFCluster>")
hiso = H("edm::ValueMap<bool>"); hisov = H("edm::ValueMap<float>")
hhg = H("edm::AssociationMap<edm::OneToValue<std::vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >"); hl1 = H("std::vector<l1t::io_v1::TrackerMuon>")
REF = "edm::Ref<std::vector<reco::RecoChargedCandidate>,reco::RecoChargedCandidate,edm::refhelper::FindUsingAdvance<std::vector<reco::RecoChargedCandidate>,reco::RecoChargedCandidate> >"
def dR(e1, p1, e2, p2):
    dp = abs(p1 - p2)
    if dp > math.pi: dp = 2 * math.pi - dp
    return math.hypot(e1 - e2, dp)
def keys(e, label):
    if not e.getByLabel((label, "", "HLTX"), hf): return None
    v = ROOT.std.vector(REF)(); hf.product().getObjects(83, v)
    return set(r.key() for r in v)
def bit(m, name):
    it = m.find(name)
    return None if it == m.end() else bool(it.second.decisionBeforeBxMaskAndPrescale())
def flavour(p):
    a = abs(p)
    return 5 if (a // 100) % 10 == 5 or (a // 1000) % 10 == 5 else (4 if (a // 100) % 10 == 4 or (a // 1000) % 10 == 4 else 0)
def classify_gen(g):
    # walk the first-mother chain through muons and taus; a W or Z reached that way = prompt
    m = g.mother(0) if g.numberOfMothers() else None
    while m and abs(m.pdgId()) in (13, 15): m = m.mother(0) if m.numberOfMothers() else None
    if m and abs(m.pdgId()) in (23, 24): return "prompt"
    fl = 0; stack = [g.mother(i) for i in range(g.numberOfMothers())]; seen = 0
    while stack and seen < 500:
        x = stack.pop(); seen += 1
        if not x: continue
        if abs(x.pdgId()) > 100: fl = max(fl, flavour(x.pdgId()))
        stack.extend(x.mother(i) for i in range(x.numberOfMothers()))
    return {5: "b", 4: "c", 0: "light"}[fl]
ev_rows, mu_rows, gen_rows = [], [], []
for f in files:
    for e in Events(f):
        ev = e.eventAuxiliary().event(); par = ev % 2
        e.getByLabel(("muhltL3Muons", "", "HLTX"), hm); e.getByLabel(("muhltGlobalMuons", "", "HLTX"), hg_)
        e.getByLabel(("hltGeneralTracks", "", "HLTX"), ht); e.getByLabel(("genParticles", "", "HLTX"), hgen); e.getByLabel(("genParticles", "xyz0", "HLTX"), hx)
        e.getByLabel(("l1tGTAlgoBlockProducer", "", "HLTX"), hgt); e.getByLabel(("hltFixedGridRhoFastjetAll", "", "HLTX"), hrho)
        e.getByLabel(("hltParticleFlowClusterECAL", "", "HLTX"), hE); e.getByLabel(("hltParticleFlowClusterHCAL", "", "HLTX"), hH)
        m = hgt.product(); l1_24, l1_20 = bit(m, "pSingleTkMuon22"), bit(m, "pPuppiTauTkMuon42_18")
        k24, k20 = keys(e, "muhltL3fL1TkSingleMu22L3Filtered24Q"), keys(e, "muhltL3fL1TkSingleMu18Filtered20")
        zgen = hx.product().z(); rho = hrho.product()[0] if hasattr(hrho.product(), "__getitem__") else float(hrho.product())
        mus = list(hm.product()); gms = list(hg_.product())
        assert len(mus) == len(gms) and all(abs(a.pt() - b.pt()) < 1e-6 for a, b in zip(mus, gms))
        iso_ok = e.getByLabel(("muhltIso025", "", "HLTX"), hiso); isov_ok = e.getByLabel(("muhltIso025", "value", "HLTX"), hisov)
        hg_ok = e.getByLabel(("muhltHgcalIso", "sumSub", "HLTX"), hhg); HG = amap.values(hhg.product(), mus) if hg_ok and mus else {}
        e.getByLabel(("muhltTkMuonsGmtFix", "", "HLTX"), hl1); L1 = [(x.phPt(), x.phEta(), x.phPhi()) for x in hl1.product()]
        tks = [(t.pt(), t.eta(), t.phi(), t.dz()) for t in ht.product()]
        ecl = [(c.pt(), c.eta(), c.phi()) for c in hE.product()]; hcl = [(c.pt(), c.eta(), c.phi()) for c in hH.product()]
        gens = [g for g in hgen.product() if g.status() == 1]
        gmu = [(g, classify_gen(g)) for g in gens if abs(g.pdgId()) == 13 and g.pt() > 1]
        ghad = [(g.eta(), g.phi(), g.pdgId(), g.pt()) for g in gens if abs(g.pdgId()) in (211, 321, 2212)]
        ev_rows.append(dict(event=ev, par=par, l1_24=l1_24, l1_20=l1_20, reach24=k24 is not None, reach20=k20 is not None, rho=rho, nmu=len(mus)))
        for i, (mu, gm) in enumerate(zip(mus, gms)):
            tk = mu.innerTrack().get(); key = mu.innerTrack().key()
            tki = sum(p for j, (p, et, ph, dz) in enumerate(tks) if j != key and p > 0.8 and dR(tk.eta(), tk.phi(), et, ph) < 0.3 and abs(dz - tk.dz()) < 0.05)
            def ann(cl):
                out = []
                for thr in THR:
                    s = [0.] * (len(ANN) - 1)
                    for (p, et, ph) in cl:
                        if p <= thr: continue
                        r = dR(mu.eta(), mu.phi(), et, ph)
                        for a in range(len(ANN) - 1):
                            if ANN[a] <= r < ANN[a + 1]: s[a] += p; break
                    out.append(s)
                return out
            b = min([(dR(mu.eta(), mu.phi(), g.eta(), g.phi()), g, c) for g, c in gmu], default=(99., None, None), key=lambda y: y[0])
            if b[0] < 0.1: cls = b[2]; gpt = b[1].pt()
            elif abs(tk.vz() - zgen) > 0.1: cls = "pileup"; gpt = None
            elif any(dR(mu.eta(), mu.phi(), x[0], x[1]) < 0.05 for x in ghad): cls = "hadron"; gpt = None
            else: cls = "other"; gpt = None
            mu_rows.append(dict(event=ev, par=par, i=i, pt=mu.pt(), eta=mu.eta(), phi=mu.phi(), vz=tk.vz(), dzgen=tk.vz() - zgen,
                                in24=bool(k24 is not None and i in k24), in20=bool(k20 is not None and i in k20), l1_24=l1_24, l1_20=l1_20,
                                r03=gm.isolationR03().sumPt, isovalid=gm.isIsolationValid(), tki=tki,
                                iso025=(bool(hiso.product().get(i)) if iso_ok and hiso.product().size() == len(mus) else None),
                                iso025v=(float(hisov.product().get(i)) if isov_ok and hisov.product().size() == len(mus) else None),
                                ecal=ann(ecl), hcal=ann(hcl), rho=rho, cls=cls, gpt=gpt, hgsub=HG.get(i),
                                l1pt=max([x[0] for x in L1 if dR(mu.eta(), mu.phi(), x[1], x[2]) < 0.3], default=0.)))
        for g, c in gmu:
            if c != "prompt" or abs(g.eta()) >= 2.4: continue
            b = min([(dR(g.eta(), g.phi(), mu.eta(), mu.phi()), i) for i, mu in enumerate(mus)], default=(99., -1))
            gen_rows.append(dict(event=ev, par=par, pt=g.pt(), eta=g.eta(), mu=(b[1] if b[0] < 0.1 else -1), l1_24=l1_24, l1_20=l1_20))
json.dump(dict(dir=d, ANN=ANN, THR=THR, events=ev_rows, muons=mu_rows, gen=gen_rows), open(out, "w"))
print("done", d, len(ev_rows), "events", len(mu_rows), "muons", len(gen_rows), "prompt generator muons")
