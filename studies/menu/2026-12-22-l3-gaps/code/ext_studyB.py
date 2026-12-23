"""Study B extraction (22 Dec 2026): per-object tables from one study B job output, for the analysis and for a blind recompute.
usage: ext_studyB.py <job dir> <outdir>    (FWLite, CMSSW env). Reads <job dir>/out*.root of process HLTX. Writes <outdir>/<sample>_<side>_*.csv.
Generator objects are made in the job (genParticles from HepMC, ak4GenJetsNoNu, genMetTrue = minus the sum of visible generator particles).
Definitions (mine, to strike, STUDY_B_DESIGN.md):
  muons.csv : every generator muon (status 1) with pT > 3 and |eta| < 2.4. prompt = isPromptFinalState. pf_mu = a PF candidate of type muon
              (particleId 3) within dR < 0.01, pf_ch = a PF charged hadron (particleId 1) within dR < 0.01 (hltParticleFlowTmp).
              nearest_id = particleId of the nearest charged PF candidate within dR < 0.01, 0 if none (the blind check's definition, 22 Dec 23:03).
  jets.csv  : every generator jet (ak4GenJetsNoNu) with pT > 20 and |eta| < 4.7; reco pT of the closest hltAK4PFPuppiJetsCorrected within dR < 0.2
              (-1 if none); has_mu = a generator muon with pT > 3 within dR < 0.4 of the generator jet.
  met.csv   : generator MET (pt, phi), hltPFPuppiMETTypeOne (pt, phi), hltPFPuppiMHT pt and hltPFPuppiHT sumEt where they ran (-1 if not).
  taus.csv  : generator hadronic taus (status 2 tau, no electron or muon daughter), visible pT and eta; pT of the closest
              hltHpsSelectedPFTauLooseTauWPDeepTau within dR < 0.2 (-1 if none) and of the closest hltHpsPFTauProducer tau (-1 if none).
  taufake.csv: generator muons (as muons.csv); 1 if a hltHpsSelectedPFTauLooseTauWPDeepTau tau lies within dR < 0.1.
  paths.csv : event, path, accept, for every HLT_ path."""
import sys, os, glob, math
from DataFormats.FWLite import Events, Handle
d, od = sys.argv[1], sys.argv[2]; os.makedirs(od, exist_ok=True)
side = os.path.basename(d.rstrip('/')); sample = os.path.basename(os.path.dirname(d.rstrip('/')))
f = sorted(glob.glob(d + '/out*.root'))[0]
H = lambda t: Handle(t)
hg, hpf, hj, hgj, hm, hgm, hmht, hht, hts, hta, htr = (H('std::vector<reco::io_v1::GenParticle>'), H('std::vector<reco::io_v1::PFCandidate>'),
    H('std::vector<reco::io_v1::PFJet>'), H('std::vector<reco::io_v1::GenJet>'), H('std::vector<reco::io_v1::PFMET>'), H('std::vector<reco::io_v1::GenMET>'),
    H('std::vector<reco::io_v1::MET>'), H('std::vector<reco::io_v1::MET>'), H('std::vector<reco::io_v1::PFTau>'), H('std::vector<reco::io_v1::PFTau>'), H('edm::TriggerResults'))
def dr(a, b, c, e):
    p = abs(b - e); p = 2 * math.pi - p if p > math.pi else p
    return math.hypot(a - c, p)
def closest(eta, phi, objs, rmax):
    best, bd = None, rmax
    for o in objs:
        x = dr(eta, phi, o[0], o[1])
        if x < bd: best, bd = o, x
    return best
out = {k: open(f'{od}/{sample}_{side}_{k}.csv', 'w') for k in ('muons', 'jets', 'met', 'taus', 'taufake', 'paths')}
out['muons'].write('run,lumi,event,pt,eta,phi,prompt,pf_mu,pf_ch,nearest_id\n'); out['jets'].write('run,lumi,event,gen_pt,gen_eta,reco_pt,has_mu\n')
out['met'].write('run,lumi,event,gen_met,gen_phi,met,met_phi,mht,ht\n'); out['taus'].write('run,lumi,event,vis_pt,vis_eta,sel_pt,hps_pt\n')
out['taufake'].write('run,lumi,event,mu_pt,mu_eta,prompt,sel_tau\n'); out['paths'].write('run,lumi,event,path,accept\n')
n = 0
for ev in Events(f):
    a = ev.eventAuxiliary(); key = f'{a.run()},{a.luminosityBlock()},{a.event()}'; n += 1
    ev.getByLabel('genParticles', '', 'HLTX', hg); G = hg.product()
    ev.getByLabel('hltParticleFlowTmp', '', 'HLTX', hpf); PF = [(c.eta(), c.phi(), c.particleId()) for c in hpf.product() if c.particleId() in (1, 3)]; PQ = [(c.eta(), c.phi(), c.particleId()) for c in hpf.product() if c.charge() != 0]
    PMU = [x for x in PF if x[2] == 3]; PCH = [x for x in PF if x[2] == 1]
    mus = [g for g in G if abs(g.pdgId()) == 13 and g.status() == 1 and g.pt() > 3 and abs(g.eta()) < 2.4]
    ev.getByLabel('hltHpsSelectedPFTauLooseTauWPDeepTau', '', 'HLTX', hts); TS = [(t.eta(), t.phi(), t.pt()) for t in hts.product()]
    ev.getByLabel('hltHpsPFTauProducer', '', 'HLTX', hta); TA = [(t.eta(), t.phi(), t.pt()) for t in hta.product()]
    for g in mus:
        pr = int(g.statusFlags().isPrompt())
        nq = closest(g.eta(), g.phi(), PQ, 0.01)
        out['muons'].write(f'{key},{g.pt():.4f},{g.eta():.5f},{g.phi():.5f},{pr},{int(closest(g.eta(), g.phi(), PMU, 0.01) is not None)},{int(closest(g.eta(), g.phi(), PCH, 0.01) is not None)},{nq[2] if nq else 0}\n')
        out['taufake'].write(f'{key},{g.pt():.4f},{g.eta():.5f},{pr},{int(closest(g.eta(), g.phi(), TS, 0.1) is not None)}\n')
    ev.getByLabel('ak4GenJetsNoNu', '', 'HLTX', hgj); ev.getByLabel('hltAK4PFPuppiJetsCorrected', '', 'HLTX', hj)
    RJ = [(j.eta(), j.phi(), j.pt()) for j in hj.product()]
    for j in hgj.product():
        if j.pt() > 20 and abs(j.eta()) < 4.7:
            r = closest(j.eta(), j.phi(), RJ, 0.2); hm_ = any(dr(j.eta(), j.phi(), g.eta(), g.phi()) < 0.4 for g in mus)
            out['jets'].write(f'{key},{j.pt():.4f},{j.eta():.5f},{r[2] if r else -1:.4f},{int(hm_)}\n')
    ev.getByLabel('genMetTrue', '', 'HLTX', hgm); ev.getByLabel('hltPFPuppiMETTypeOne', '', 'HLTX', hm)
    ev.getByLabel('hltPFPuppiMHT', '', 'HLTX', hmht); ev.getByLabel('hltPFPuppiHT', '', 'HLTX', hht)
    gm, m = hgm.product()[0], hm.product()[0]
    mht = hmht.product()[0].pt() if hmht.isValid() else -1.; ht = hht.product()[0].sumEt() if hht.isValid() else -1.   # -1: not run in this event
    out['met'].write(f'{key},{gm.pt():.4f},{gm.phi():.5f},{m.pt():.4f},{m.phi():.5f},{mht:.4f},{ht:.4f}\n')
    for g in G:
        if abs(g.pdgId()) == 15 and g.isLastCopy():
            ds = [g.daughter(i) for i in range(g.numberOfDaughters())]
            if any(abs(x.pdgId()) in (11, 13) for x in ds):
                continue
            vx = sum(x.px() for x in ds if abs(x.pdgId()) not in (12, 14, 16)); vy = sum(x.py() for x in ds if abs(x.pdgId()) not in (12, 14, 16))
            vpt = math.hypot(vx, vy)
            if vpt < 15:
                continue
            s = closest(g.eta(), g.phi(), TS, 0.2); h = closest(g.eta(), g.phi(), TA, 0.2)
            out['taus'].write(f'{key},{vpt:.4f},{g.eta():.5f},{s[2] if s else -1:.4f},{h[2] if h else -1:.4f}\n')
    ev.getByLabel('TriggerResults', '', 'HLTX', htr); r = htr.product(); nm = ev.object().triggerNames(r)
    for i in range(r.size()):
        p = nm.triggerName(i)
        if p.startswith('HLT_'):
            out['paths'].write(f'{key},{p},{int(r.accept(i))}\n')
for o in out.values(): o.close()
print(sample, side, 'events', n, 'END ok')
