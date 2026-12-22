"""For the 77 barrel generator muons that PF accepts only for the release (full ZMM, fixed L1, v3), which release step made the release L3 muon's
inner track: outside-in from L2 (hltPhase2L3OIMuonTrackSelectionHighPurity) or inside-out from L1 tracker muons (hltPhase2L3MuonFilter:L3IOTracksFiltered).
A merged track is assigned to the input collection holding a track with the same pT, eta and phi (relative 1e-6). Our muon is from the csv.
usage: python3 release_source.py <out.root> <muons csv> <out txt>"""
import sys, csv, math
import ROOT; ROOT.gSystem.Load("libFWCoreFWLite"); ROOT.FWLiteEnabler.enable(); ROOT.gSystem.Load("libDataFormatsFWLite")
from DataFormats.FWLite import Events, Handle
R = list(csv.DictReader(open(sys.argv[2])))
d = {}
for r in R: d.setdefault((r['run'], r['lumi'], r['event'], r['genPt'], r['genEta']), {})[r['coll']] = r
sel = [k for k, v in d.items() if abs(float(k[4])) < 1.2 and v.get('hltPhase2L3Muons', {}).get('matched') == '1' and v['hltPhase2L3Muons']['isMuon'] == '1'
       and v.get('muhltGlobalMuons', {}).get('matched') == '1' and v['muhltGlobalMuons']['isMuon'] != '1']
byev = {}
for k in sel: byev.setdefault(tuple(int(x) for x in k[:3]), []).append(k)
hm, hoi, hio = Handle('std::vector<reco::io_v1::Muon>'), Handle('std::vector<reco::io_v1::Track>'), Handle('std::vector<reco::io_v1::Track>')
same = lambda a, b: abs(a.pt() - b.pt()) < 1e-6 * b.pt() and abs(a.eta() - b.eta()) < 1e-6 and abs(a.phi() - b.phi()) < 1e-6
out, seen = [], set()
for ev in Events(sys.argv[1]):
    a = ev.eventAuxiliary(); key = (a.run(), a.luminosityBlock(), a.event())
    if key not in byev: continue
    seen.add(key)
    ev.getByLabel('hltPhase2L3Muons', hm); ev.getByLabel('hltPhase2L3OIMuonTrackSelectionHighPurity', hoi); ev.getByLabel('hltPhase2L3MuonFilter', 'L3IOTracksFiltered', hio)
    oi = list(hoi.product()) if hoi.isValid() else []; io = list(hio.product()) if hio.isValid() else []
    for k in byev[key]:
        rel = d[k]['hltPhase2L3Muons']; our = d[k]['muhltGlobalMuons']
        mu = min(hm.product(), key=lambda m: abs(m.pt() - float(rel['pt'])))   # the probe's matched release muon (same pT as printed)
        t = mu.innerTrack().get()
        src = '+'.join(n for n, c in [('OI', oi), ('IO', io)] if any(same(t, x) for x in c)) or 'none'
        out.append(f'{k[0]}:{k[1]}:{k[2]} genPt {float(k[3]):.1f} genEta {float(k[4]):+.3f} release pt {mu.pt():.1f} source {src} algo {t.algo()} '
                   f'| muhlt chambers {our["nMatchesArb"]} GlobalTight {our["GlobalTight"]} isGlobal {our["isGlobal"]} release chambers {rel["nMatchesArb"]}')
missing = set(byev) - seen
with open(sys.argv[3], 'w') as f:
    f.write('\n'.join(out) + '\n')
    for n in ['OI', 'IO', 'OI+IO', 'none']:
        f.write(f'source {n}: {sum(l.split(" source ")[1].split()[0] == n for l in out)}\n')
    f.write(f'muons {len(out)} of {len(sel)}, events missing {len(missing)}\n')
print(open(sys.argv[3]).read()[-200:])
