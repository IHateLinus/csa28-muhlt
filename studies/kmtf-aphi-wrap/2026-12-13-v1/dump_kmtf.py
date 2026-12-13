# Dump per-track tables from two kmtf_rerun_cfg.py outputs (released, fixed) of the same input, plus gen muons.
# usage: python3 dump_kmtf.py released.root fixed.root out_prefix
import sys, math, csv
import ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True)
ROOT.gSystem.Load("libFWCoreFWLite.so"); ROOT.FWLiteEnabler.enable()
ROOT.gSystem.Load("libDataFormatsFWLite.so")
rel, fix, pre = sys.argv[1], sys.argv[2], sys.argv[3]
PHI_LSB = math.pi / (1 << 17)   # KMTF phi LSB, as KMTFCore::setFourVectors (phiAtMuon/32 * pi/2^12)
TF = ['curvatureAtVertex', 'phiAtVertex', 'dxy', 'ptPrompt', 'ptDisplaced', 'curvatureAtMuon', 'phiAtMuon',
      'phiBAtMuon', 'kSlope', 'zPosition', 'approxPromptChi2', 'approxDispChi2', 'rankPrompt', 'rankDisp', 'id',
      'hitPattern', 'quality', 'sector', 'wheel']
SF = ['hwPt', 'hwPhi', 'hwEta', 'hwD0', 'hwZ0', 'hwQual', 'hwCharge']

def read(fn):
    ev = Events(fn)
    hT = Handle('std::vector<l1t::KMTFTrack>'); hP = Handle('std::vector<l1t::io_v1::SAMuon>'); hD = Handle('std::vector<l1t::io_v1::SAMuon>')
    hG = Handle('std::vector<reco::io_v1::GenParticle>')
    out = []
    for e in ev:
        a = e.eventAuxiliary(); key = (a.run(), a.luminosityBlock(), a.event())
        e.getByLabel(('kmtfRerun', 'kmtfTracks', 'KMTFRERUN'), hT)
        e.getByLabel(('kmtfRerun', 'prompt', 'KMTFRERUN'), hP)
        e.getByLabel(('kmtfRerun', 'displaced', 'KMTFRERUN'), hD)
        e.getByLabel('genParticles', hG)
        trks = [{f: int(getattr(t, f)()) for f in TF} for t in hT.product()]
        nP = hP.product().size()
        for i, t in enumerate(trks):
            t['coll'] = 'prompt' if i < nP else 'displaced'
        sas = {}
        for c, h in (('prompt', hP), ('displaced', hD)):
            sas[c] = [{f: int(getattr(m, f)()) for f in SF} | {'word': str(m.word())} for m in h.product()]
        gens = [(g.pt(), g.eta(), g.phi(), g.charge(), g.vx(), g.vy(), g.vz()) for g in hG.product()
                if abs(g.pdgId()) == 13 and g.status() == 1]
        out.append((key, trks, sas, gens))
    return out

R, F = read(rel), read(fix)
assert [x[0] for x in R] == [x[0] for x in F], 'event order differs'

def dphi(a, b):
    d = a - b
    while d > math.pi: d -= 2 * math.pi
    while d < -math.pi: d += 2 * math.pi
    return d

# per-track table: released and fixed side by side, track i of event in both (same stubs -> same order checked below)
rows, sarows, ndiffstructure = [], [], 0
for (key, tr, sr, gens), (_, tf, sf, _) in zip(R, F):
    if len(tr) != len(tf) or any(a['coll'] != b['coll'] or a['hitPattern'] != b['hitPattern'] or a['phiAtMuon'] != b['phiAtMuon']
                                 for a, b in zip(tr, tf)):
        ndiffstructure += 1
    for i, (a, b) in enumerate(zip(tr, tf)):
        # truth: gen muon nearest in eta (track eta from kSlope as SA hwEta) with |dphi(phiAtMuon, gen phi)| < 0.5;
        # uses only quantities identical in both versions
        sa = sr[a['coll']][[t['coll'] for t in tr[:i]].count(a['coll'])]
        teta = sa['hwEta'] * math.pi / (1 << 12)
        pm = a['phiAtMuon'] * PHI_LSB
        best = None
        for g in gens:
            if abs(dphi(pm, g[2])) < 0.5 and (best is None or abs(g[1] - teta) < abs(best[1] - teta)):
                best = g
        r = {'run': key[0], 'lumi': key[1], 'event': key[2], 'itrk': i, 'coll': a['coll']}
        for f in TF:
            r['rel_' + f] = a[f]; r['fix_' + f] = b[f]
        r['trk_eta'] = teta
        if best:
            r.update(gen_pt=best[0], gen_eta=best[1], gen_phi=best[2], gen_q=best[3], gen_vx=best[4], gen_vy=best[5])
        else:
            r.update(gen_pt='', gen_eta='', gen_phi='', gen_q='', gen_vx='', gen_vy='')
        rows.append(r)
    for c in ('prompt', 'displaced'):
        for j, (a, b) in enumerate(zip(sr[c], sf[c])):
            s = {'run': key[0], 'lumi': key[1], 'event': key[2], 'coll': c, 'isa': j}
            for f in SF + ['word']:
                s['rel_' + f] = a[f]; s['fix_' + f] = b[f]
            sarows.append(s)
        if len(sr[c]) != len(sf[c]):
            ndiffstructure += 1
for name, rr in (('tracks', rows), ('samuons', sarows)):
    with open(f'{pre}_{name}.csv', 'w', newline='') as fo:
        w = csv.DictWriter(fo, fieldnames=list(rr[0].keys())); w.writeheader(); w.writerows(rr)
print(f'events={len(R)} tracks={len(rows)} samuons={len(sarows)} events_with_structural_difference={ndiffstructure}')
