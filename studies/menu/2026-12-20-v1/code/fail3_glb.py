"""Barrel muons PF accepts only for the release although ours has 3 or more arbitrated chambers (full ZMM, fixed L1, V4 chamber search):
the global-track quantities of PF's GlobalMuonPromptTight (normalized chi2 < 10, valid muon hits > 0) for our muon and the release's.
usage: python3 fail3_glb.py <muons csv> <out.root files...>"""
import sys, csv
import ROOT; ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite")
from DataFormats.FWLite import Events, Handle
d = {}
for r in csv.DictReader(open(sys.argv[1])): d.setdefault((r['run'], r['lumi'], r['event'], r['genPt'], r['genEta']), {})[r['coll']] = r
sel = {}
for k, v in d.items():
    rel, our = v.get('hltPhase2L3Muons', {}), v.get('muhltGlobalMuons', {})
    if abs(float(k[4])) < 1.2 and rel.get('isMuon') == '1' and our.get('matched') == '1' and our['isMuon'] != '1':
        sel.setdefault(tuple(int(x) for x in k[:3]), []).append((k, float(our['pt']), float(rel['pt'])))
h = Handle('std::vector<reco::io_v1::Muon>')
def glb(mus, pt):
    m = min(mus, key=lambda m: abs(m.pt() - pt)); g = m.globalTrack()
    return (f'chi2/ndof {g.normalizedChi2():7.2f} validMuHits {g.hitPattern().numberOfValidMuonHits():3d} '
            f'validTkHits {g.hitPattern().numberOfValidTrackerHits():3d}') if g.isNonnull() and g.isAvailable() else 'no global track'
for f in sys.argv[2:]:
    for ev in Events(f):
        a = ev.eventAuxiliary(); key = (a.run(), a.luminosityBlock(), a.event())
        if key not in sel: continue
        ev.getByLabel('muhltGlobalMuons', h); ours = list(h.product()); ev.getByLabel('hltPhase2L3Muons', h); rel = list(h.product())
        for k, po, pr in sel[key]:
            print(f'{k[2]} genPt {float(k[3]):6.1f} genEta {float(k[4]):+.3f} chambers {d[k]["muhltGlobalMuons"]["nMatchesArb"]} | ours {glb(ours, po)} | release {glb(rel, pr)}')
