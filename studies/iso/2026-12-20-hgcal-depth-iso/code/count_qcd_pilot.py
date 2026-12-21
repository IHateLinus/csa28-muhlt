"""Yield of background muons in the pT-binned QCD MuEnrichedPt5 pilot (21 Dec 2026, A. Yagil "2. mu-enriched samples"). NOT CHECKED.
Same definitions as extract_clusters.py and ana_l8.py: events where our IsoMu24 copy passed its muon pT filter (TOPCLUS clusters
stored), muons of muhltL3Muons with pT > 24 GeV and 1.5 < |eta| < 2.4, matched to a status-1 generator muon within dR < 0.05.
gen: 1 prompt, 2 from a prompt tau, 0 other matched (hadron decay, the background), -1 no generator muon (fake).
usage: count_qcd_pilot.py <pilot dir> (one <bin>/<file id>/out.root per job)"""
import glob, math, sys
from DataFormats.FWLite import Events, Handle

hc, hg, hk = (Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('std::vector<reco::io_v1::GenParticle>'),
              Handle('std::vector<reco::io_v1::PFCluster>'))


def dr(a, b, c, d):
    return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))


print('| pT bin | events read | events with our IsoMu24 pT filter passed | muons pT > 24, 1.5 < abs(eta) < 2.4 | hadron decay (gen 0) | prompt (1) | tau (2) | no gen muon (-1) |')
print('|---|---|---|---|---|---|---|---|')
for f in sorted(glob.glob(f'{sys.argv[1]}/*/*/out.root')):
    b = f.split('/')[-3]
    nev = npass = 0; cnt = {-1: 0, 0: 0, 1: 0, 2: 0}
    for e in Events(f):
        nev += 1
        e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
        if not hk.isValid():
            continue
        npass += 1
        e.getByLabel('muhltL3Muons', hc); e.getByLabel('genParticles', hg)
        gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1]
        for c in hc.product():
            if not (c.pt() > 24 and 1.5 < abs(c.eta()) < 2.4):
                continue
            best = None
            for g in gm:
                dd = dr(g.eta(), g.phi(), c.eta(), c.phi())
                if dd < 0.05 and (best is None or dd < best[0]):
                    best = (dd, g)
            gen = -1 if best is None else (1 if best[1].isPromptFinalState() else 2 if best[1].isDirectPromptTauDecayProductFinalState() else 0)
            cnt[gen] += 1
    print(f'| {b} | {nev} | {npass} | {sum(cnt.values())} | {cnt[0]} | {cnt[1]} | {cnt[2]} | {cnt[-1]} |')
