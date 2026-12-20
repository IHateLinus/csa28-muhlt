"""HGCAL depth isolation of muons, per muon table (20 Dec 2026). A. Yagil 14:10 PT, "look at the muon distribuion(s) single and e.g. W+jets,
ttbar.. and define a 99% cut using the 4 depths". NOT CHECKED.
Input: the menu v1 check 2 outputs (/ceph/users/yagil/muhlt/menu-v1/check2, 13:41 PT jobs, fixed L1, TOPCLUS package v1-b17cfb1a28b with
hadronic 2 from CE-H layer 13, cone 0.3, no veto, no threshold, ET). muhltHgcalIso runs in our IsoMu24 copy after the muon pT filter,
so values exist only in events with a muon passing it.
One row per muon of muhltL3Muons in those events: sample, event, parity, pT, eta, the four depth sums (GeV, ET), their total, our track
isolation value (muhltIso025 "value"), generator match (status-1 muon within dR 0.05): 1 prompt (isPromptFinalState), 2 from a tau
decay (isDirectPromptTauDecayProductFinalState), 0 other matched (heavy-flavour or light hadron decay), -1 no generator muon.
usage: extract.py > ../out/extract.log, writes ../out/muons.csv"""
import glob, math, csv, sys
from DataFormats.FWLite import Events, Handle
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from amap import values
O = '/ceph/users/yagil/muhlt/menu-v1/check2'
OUT = '/home/users/yagil/csa28/exchange/muhlt/studies/iso/2026-12-20-hgcal-depth-iso/out/muons.csv'
S = [('ZMM', 'RelValZMM_14'), ('WToMuNu', 'RelValWToMuNu_14TeV'), ('TTbar', 'RelValTTbar_14TeV')]
M = 'edm::AssociationMap<edm::OneToValue<vector<reco::io_v1::RecoChargedCandidate>,float,unsigned int> >'
hc, hm, hv, hg = (Handle('std::vector<reco::io_v1::RecoChargedCandidate>'), Handle(M), Handle('edm::ValueMap<float>'),
                  Handle('std::vector<reco::io_v1::GenParticle>'))
D = ['em1', 'em2', 'had1', 'had2']
w = csv.writer(open(OUT, 'w'))
w.writerow(['sample', 'run', 'lumi', 'evt', 'odd', 'pt', 'eta', 'em1', 'em2', 'had1', 'had2', 'sum', 'trkiso', 'gen'])
n = {}
for sn, sd in S:
    n[sn] = [0, 0]
    for f in sorted(glob.glob(f'{O}/{sd}/*/out.root')):
        for e in Events(f):
            e.getByLabel('muhltHgcalIso', 'em1', hm)
            if not hm.isValid():
                continue
            e.getByLabel('muhltL3Muons', hc); cands = list(hc.product())
            vals = {'em1': values(hm.product(), cands)}
            for d in D[1:]:
                e.getByLabel('muhltHgcalIso', d, hm)
                vals[d] = values(hm.product(), cands)
            e.getByLabel('muhltIso025', 'value', hv); e.getByLabel('genParticles', hg)
            gm = [g for g in hg.product() if abs(g.pdgId()) == 13 and g.status() == 1]
            x = e.eventAuxiliary(); n[sn][0] += 1
            for i, c in enumerate(cands):
                best = None
                for g in gm:
                    d = math.hypot(g.eta() - c.eta(), math.remainder(g.phi() - c.phi(), 2 * math.pi))
                    if d < 0.05 and (best is None or d < best[0]):
                        best = (d, g)
                gen = -1 if best is None else (1 if best[1].isPromptFinalState() else 2 if best[1].isDirectPromptTauDecayProductFinalState() else 0)
                v = [vals[d][i] for d in D]
                w.writerow([sn, x.run(), x.luminosityBlock(), x.event(), x.event() % 2, round(c.pt(), 3), round(c.eta(), 4)]
                           + [round(a, 4) for a in v] + [round(sum(v), 4), round(hv.product().get(i), 5), gen])
                n[sn][1] += 1
print('events with the isolation step and muons written:', n)
