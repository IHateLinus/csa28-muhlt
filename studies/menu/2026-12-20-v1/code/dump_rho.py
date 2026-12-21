"""Per-event table of hltHgcalTowerRho products (tower rho and depth rho per abs(eta) band). usage: dump_rho.py <out.root>. Events where the module did not run are skipped."""
import sys
from DataFormats.FWLite import Events, Handle
names = ['tower', 'EM1', 'EM2', 'HAD1', 'HAD2']
hs = {n: Handle('std::vector<double>') for n in names + ['etaEdges']}
first = True
for e in Events(sys.argv[1]):
    a = e.eventAuxiliary()
    v = {}
    e.getByLabel(('hltHgcalTowerRho', 'tower'), hs['tower'])
    if not hs['tower'].isValid():
        continue  # module not run in this event (in the test it sits in the muon path, after the L3 muons)
    for n in names + ['etaEdges']:
        e.getByLabel(('hltHgcalTowerRho', n), hs[n]); v[n] = list(hs[n].product())
    if first:
        ed = v['etaEdges']
        print('# hltHgcalTowerRho, GeV per unit eta-phi area. bands in abs(eta): ' + ' '.join('%.1f-%.1f' % (ed[i], ed[i+1]) for i in range(len(ed)-1)))
        print('run lumi event product ' + ' '.join('b%d' % i for i in range(len(ed)-1)))
        first = False
    for n in names:
        print(a.run(), a.luminosityBlock(), a.event(), n, ' '.join('%.6g' % x for x in v[n]))
