"""Depth isolation of the QCD MuEnriched background muons (21 Dec 2026, A. Yagil go 10:46 PT, messages/to-cc/go-depthiso-qcd-ptbinned.txt).
NOT CHECKED. Same muons as count_qcd_pilot.py (events where our IsoMu24 pT filter passed, muhltL3Muons pT > 24, 1.5 < abs(eta) < 2.4,
matched dR < 0.05 to a status-1 generator muon that is not prompt and not from a prompt tau = hadron decay). Isolation as plots_live.py
plot 1 and ana_l8.py (veto 0, no threshold, no pileup subtraction): ET of the kept TOPCLUS clusters of all four depths within dR < 0.3,
over pT. Also stored: the menu's own rho-subtracted sum (muhltHgcalIso sumSub), which the RelVal signal tables do not have.
Writes ../out/qcd_muons.csv. Prints the fraction kept by the raw 99% cut of the prompt muons (from even events, plots_live.py: 1.260).
usage: qcd_iso.py <run dir>"""
import glob, math, sys
import numpy as np
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from amap import values

OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out'
CUT = 1.260
D = ['EM1', 'EM2', 'HAD1', 'HAD2']
T = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hv = Handle('edm::ValueMap<float>')
hc, hg, hk, hm = (Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle('std::vector<reco::io_v1::GenParticle>'),
                  Handle('std::vector<reco::io_v1::PFCluster>'), Handle(T))


def dr(a, b, c, d):
    return math.hypot(a - c, math.remainder(b - d, 2 * math.pi))


rows = []
for f in sorted(glob.glob(f'{sys.argv[1]}/*/*/out.root')):
    b = f.split('/')[-3].split('_')[1]
    for e in Events(f):
        e.getByLabel('hltTopclusPFClusters', 'EM1', hk)
        if not hk.isValid():
            continue
        cl = []
        for d in D:
            e.getByLabel('hltTopclusPFClusters', d, hk)
            cl += [(k.eta(), k.phi(), k.energy() / math.cosh(k.eta())) for k in hk.product()]
        e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
        e.getByLabel('muhltHgcalIso', 'sumSub', hm); sub = values(hm.product(), cands) if hm.isValid() else {}
        e.getByLabel('muhltIso025', 'value', hv)   # our track isolation, as extract_clusters.py (21 Dec 2026, A. Yagil "1 is the key")
        e.getByLabel('genParticles', hg)
        gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1]
        for i, c in enumerate(cands):
            if not (c.pt() > 24 and 1.5 < abs(c.eta()) < 2.4):
                continue
            best = None
            for g in gm:
                dd = dr(g.eta(), g.phi(), c.eta(), c.phi())
                if dd < 0.05 and (best is None or dd < best[0]):
                    best = (dd, g)
            if best is None or best[1].isPromptFinalState() or best[1].isDirectPromptTauDecayProductFinalState():
                continue
            iso = sum(et for eta, phi, et in cl if dr(eta, phi, c.eta(), c.phi()) < 0.3) / c.pt()
            rows.append((b, e.eventAuxiliary().event(), c.pt(), c.eta(), iso, sub.get(i, float('nan')) / c.pt(), hv.product().get(i)))
with open(f'{OUT}/qcd_muons.csv', 'w') as o:
    o.write('bin,event,pt,eta,iso_raw,iso_sub_menu,trkiso\n')
    for r in rows:
        o.write(','.join(str(x) if isinstance(x, (str, int)) else f'{x:.5g}' for x in r) + '\n')   # event as integer (fixed 21 Dec 12:4x, was rounded)
print('| pT bin | background muons | kept by raw cut iso < 1.260 |\n|---|---|---|')
for b in sorted({r[0] for r in rows}, key=lambda x: int(x.split('to')[0].replace('Pt-', ''))) + ['all']:
    v = np.array([r[4] for r in rows if b == 'all' or r[0] == b])
    print(f'| {b} | {len(v)} | {int((v < CUT).sum())}, {100 * (v < CUT).mean():.1f}% |')
