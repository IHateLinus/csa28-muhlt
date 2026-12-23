# fwd_tracks.py (23 Dec 2026). Master's question 2 of 23 Dec: why no HLT muons at |eta| > 2.4. Reads the study B files (side M), no job.
# For every generator muon (status 1, pT > 3, |eta| < 4): is there an HLT general track (hltGeneralTracks) within dR < 0.01 with
# |pT/pT_gen - 1| < 0.2, and is there a muhltGlobalMuons muon within dR < 0.1.
import sys, glob, json, math
import ROOT
ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite"); ROOT.gSystem.Load("libDataFormatsMuonReco")
from DataFormats.FWLite import Events, Handle
d, out = sys.argv[1], sys.argv[2]
files = sorted(glob.glob("%s/M/*.root" % d))
hg = Handle("std::vector<reco::io_v1::GenParticle>"); ht = Handle("std::vector<reco::io_v1::Track>"); hm = Handle("std::vector<reco::io_v1::Muon>")
def dR(e1, p1, e2, p2):
    dp = abs(p1 - p2)
    if dp > math.pi: dp = 2 * math.pi - dp
    return math.hypot(e1 - e2, dp)
rows = []
for f in files:
    for e in Events(f):
        e.getByLabel(("genParticles", "", "HLTX"), hg); e.getByLabel(("hltGeneralTracks", "", "HLTX"), ht); e.getByLabel(("muhltGlobalMuons", "", "HLTX"), hm)
        tks = [(t.pt(), t.eta(), t.phi()) for t in ht.product()]
        mus = [(m.eta(), m.phi()) for m in hm.product()]
        for g in hg.product():
            if g.status() != 1 or abs(g.pdgId()) != 13 or g.pt() < 3 or abs(g.eta()) > 4: continue
            trk = any(dR(g.eta(), g.phi(), x[1], x[2]) < 0.01 and abs(x[0] / g.pt() - 1) < 0.2 for x in tks)
            besttk = min([dR(g.eta(), g.phi(), x[1], x[2]) for x in tks], default=99.)
            mu = any(dR(g.eta(), g.phi(), x[0], x[1]) < 0.1 for x in mus)
            rows.append(dict(event=e.eventAuxiliary().event(), pt=g.pt(), eta=g.eta(), trk=trk, besttk=besttk, mu=mu))
json.dump(dict(dir=d, rows=rows), open(out, "w"))
print("done", d, len(rows), "gen muons")
