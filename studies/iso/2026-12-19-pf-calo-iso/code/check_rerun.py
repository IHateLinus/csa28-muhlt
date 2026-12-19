"""Does the PF rerun of pf_cfg.py reproduce the release HLT? Reads the check EDM file (edmOut) with FWLite and prints per event:
ECAL unseeded and HCAL PF clusters (count, energy sum) stored by the release against the rerun; PF candidates by type in the rerun;
release AK4 PF jets (muon, photon, neutral hadron energy sums) against the same sums from the rerun PF candidates (all candidates,
so the totals compare, though the jets cut at their own threshold); the release HLT muons.
usage (cmsenv): python3 check_rerun.py file.root > ../out/check_rerun.log"""
import sys, ROOT
from DataFormats.FWLite import Events, Handle
ROOT.gROOT.SetBatch(True)
H = {k: Handle(t) for k, t in (('cl', 'std::vector<reco::io_v1::PFCluster>'), ('pf', 'std::vector<reco::io_v1::PFCandidate>'),
                               ('jet', 'std::vector<reco::io_v1::PFJet>'), ('mu', 'std::vector<reco::io_v1::Muon>'))}
def get(ev, h, label, inst='', proc=''):
    ev.getByLabel((label, inst, proc), H[h]) if proc else ev.getByLabel(label, H[h])
    return H[h].product() if H[h].isValid() else None
for i, ev in enumerate(Events(sys.argv[1])):
    a = ev.eventAuxiliary(); print('\nevent', a.event())
    for nm in ('hltParticleFlowClusterECALUnseeded', 'hltParticleFlowClusterHCAL'):
        for proc in ('HLT', 'MUHLTPF'):
            c = get(ev, 'cl', nm, '', proc)
            print('  %-36s %-8s' % (nm, proc), 'missing' if c is None else 'n %5d  E sum %9.1f' % (c.size(), sum(x.energy() for x in c)))
    pf = get(ev, 'pf', 'hltParticleFlowTmp', '', 'MUHLTPF'); tic = get(ev, 'pf', 'hltPfTICL', '', 'HLT')
    for nm, c in (('rerun PF', pf), ('stored TICL PF', tic)):
        if c is None: print('  ', nm, 'missing'); continue
        d = {}
        for x in c: k = abs(x.pdgId()); d[k] = d.get(k, 0) + 1
        print('  %-16s n %5d  by |pdgId| %s  muons pT %s' % (nm, c.size(), dict(sorted(d.items())), [round(x.pt(), 1) for x in c if abs(x.pdgId()) == 13]))
    mu = get(ev, 'mu', 'hltPhase2L3Muons', '', 'HLT')
    print('  release HLT muons pT', [round(m.pt(), 1) for m in mu] if mu is not None else 'missing',
          'isPFMuon', [int(m.isPFMuon()) for m in mu] if mu is not None else '')
    j = get(ev, 'jet', 'hltAK4PFJets', '', 'HLT')
    if j is not None:
        print('  release AK4 PF jets n %d, energy sums muon %.1f photon %.1f neutral hadron %.1f charged hadron %.1f' % (
            j.size(), sum(x.muonEnergy() for x in j), sum(x.photonEnergy() for x in j), sum(x.neutralHadronEnergy() for x in j),
            sum(x.chargedHadronEnergy() for x in j)))
    if pf is not None:
        e = lambda ids: sum(x.energy() for x in pf if abs(x.pdgId()) in ids)
        print('  rerun PF energy sums muon %.1f photon %.1f neutral hadron %.1f charged hadron %.1f' % (e((13,)), e((22,)), e((130,)), e((211,))))
    if i >= 4: break
print('END ok')
