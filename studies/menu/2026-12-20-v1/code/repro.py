"""Reproduction check (20 Dec 2026): menu_cfg.py with fixL1=0 must give the stored decisions (process HLT of the input file) for the
L1 GT seeds pSingleTkMuon22, pDoubleTkMuon15_7 and the three release paths, event by event. Also prints ours (MUHLT_*) next to them.
usage: repro.py <out.root> <input.root>. NOT CHECKED."""
import sys
from DataFormats.FWLite import Events, Handle
W = ['pSingleTkMuon22', 'pDoubleTkMuon15_7', 'HLT_IsoMu24_FromL1TkMuon', 'HLT_Mu37_Mu27_FromL1TkMuon', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon']
h = Handle('edm::TriggerResults')
def dec(e, proc):
    e.getByLabel(('TriggerResults', '', proc), h); tr = h.product(); nm = e.object().triggerNames(tr)
    return {nm.triggerName(i): int(tr.accept(i)) for i in range(tr.size())}
stored = {}
for e in Events(sys.argv[2]):
    x = e.eventAuxiliary(); stored[(x.run(), x.luminosityBlock(), x.event())] = dec(e, 'HLT')
n = 0; diff = {w: 0 for w in W}; acc = {w: [0, 0, 0] for w in W}
for e in Events(sys.argv[1]):
    x = e.eventAuxiliary(); s = stored[(x.run(), x.luminosityBlock(), x.event())]; r = dec(e, 'MUHLT'); n += 1
    for w in W:
        diff[w] += s[w] != r[w]; acc[w][0] += s[w]; acc[w][1] += r[w]; acc[w][2] += r.get('MUHLT_' + w, 0)
print('events', n)
for w in W:
    print(f'{w:50s} stored {acc[w][0]:4d} rerun {acc[w][1]:4d} differ {diff[w]:3d} | ours {acc[w][2]}')
