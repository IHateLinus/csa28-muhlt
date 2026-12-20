"""Check 2 (20 Dec 2026): for the events where the release path and ours decide differently, the module where the failing path stopped
(TriggerResults index of the last module run, names from the job's path). Odd events. usage: ana_check2_diff.py > ../out/check2_diff.txt.
NOT CHECKED."""
import glob, os, sys, collections
from DataFormats.FWLite import Events, Handle
sys.argv = sys.argv[:1]
O = os.environ.get('CHECK2_DIR', '/ceph/users/yagil/muhlt/menu-v1/check2')
S = [('ZMM', 'RelValZMM_14'), ('WToMuNu', 'RelValWToMuNu_14TeV'), ('TTbar', 'RelValTTbar_14TeV')]
P = [('IsoMu24', 'HLT_IsoMu24_FromL1TkMuon'), ('Mu37_Mu27', 'HLT_Mu37_Mu27_FromL1TkMuon'), ('Mu17_Mu8', 'HLT_Mu17_TrkIsoVVL_Mu8_TrkIsoVVL_DZ_FromL1TkMuon')]
# module labels of each path, in order, from the job configuration
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
sys.argv = ['menu_cfg.py', 'fixL1=1']
import menu_cfg
proc = menu_cfg.process
def labels(path):
    from FWCore.ParameterSet.SequenceVisitors import ModuleNodeVisitor
    v = []; getattr(proc, path).visit(ModuleNodeVisitor(v)); return [m.label_() for m in v]
L = {p: labels(p) for _, pp in P for p in (pp, 'MUHLT_' + pp)}
h = Handle('edm::TriggerResults')
for sn, sd in S:
    c = collections.Counter()
    for f in sorted(glob.glob(f'{O}/{sd}/*/out.root')):
        for e in Events(f):
            if e.eventAuxiliary().event() % 2 == 0:
                continue
            e.getByLabel(('TriggerResults', '', 'MUHLT'), h); tr = h.product(); nm = e.object().triggerNames(tr)
            idx = {nm.triggerName(i): i for i in range(tr.size())}
            for pn, pp in P:
                r, o = tr.accept(idx[pp]), tr.accept(idx['MUHLT_' + pp])
                if r == o:
                    continue
                fail = pp if not r else 'MUHLT_' + pp
                stop = L[fail][tr.index(idx[fail])]
                c[(pn, 'release only' if r else 'ours only', ('release' if fail == pp else 'ours') + ' stopped at ' + stop)] += 1
    print(f'== {sn}, odd events, paths deciding differently')
    for k, v in sorted(c.items()):
        print(f'{v:4d}  {k[0]:10s} {k[1]:13s} {k[2]}')
