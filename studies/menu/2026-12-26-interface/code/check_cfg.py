"""Config check of customiseMuhlt_iface.patch (26 Dec 2026), no events. usage: check_cfg.py <base|patched> <name> [HM_X=1 ...] [tau]
Loads S7 plus the given switches. For every scheduled path: a reader of muhltL3Muons or muhltGlobalMuons must have its producer earlier on the path, and every
input of the two that the menu makes must be made earlier on the path. A path that holds one of them without a reader is listed.
'tau' = put a module named tauhltL1SeededPFJets on the IsoMu20 path, then call customiseMuhlt (it must stop)."""
import os, sys, importlib.util, io, contextlib
W = os.path.dirname(os.path.abspath(__file__)); H = '/home/users/yagil/csa28/hltmenu'; ver, name = sys.argv[1:3]; args = sys.argv[3:]
for k in [k for k in os.environ if k.startswith('HM_')] + ['MENU']:
    os.environ.pop(k, None)
for l in list(open(H + '/menu-env/S7.env')) + [a for a in args if '=' in a]:
    l = l.strip()
    if l and l[0] != '#':
        k, v = l.split('=', 1); os.environ[k] = v
tau = 'tau' in args
if tau: os.environ.pop('HM_MUHLT')
import FWCore.ParameterSet.Config as cms
sp = importlib.util.spec_from_file_location('customiseMuhlt', '%s/%s/customiseMuhlt.py' % (W, ver))
m = importlib.util.module_from_spec(sp); sys.modules['customiseMuhlt'] = m; sp.loader.exec_module(m)
g = {'__name__': 'check'}; sys.argv = ['x']; buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        exec(open(H + '/switch/menu_switch_cfg.py').read(), g)
    p = g['process']
    if tau:
        n = 'HLT_IsoMu20_eta2p1_LooseDeepTauPFTauHPS27_eta2p1_CrossL1'
        p.tauhltL1SeededPFJets = p.hltAK4PFJetsForTaus.clone(); getattr(p, n).insert(0, p.tauhltL1SeededPFJets)
        with contextlib.redirect_stdout(buf):
            m.customiseMuhlt(p, 'switch', m1='mu50,isomu20', pf=False)
except RuntimeError as e:
    print(ver, name, 'STOPPED:', e); sys.exit()


def labels(o):
    r = set()
    for n in o.parameterNames_():
        v = getattr(o, n)
        if isinstance(v, cms.InputTag): r.add(v.getModuleLabel())
        elif isinstance(v, cms.VInputTag): r |= {(x if isinstance(x, cms.InputTag) else cms.InputTag(x)).getModuleLabel() for x in v}
        elif isinstance(v, cms.PSet): r |= labels(v)
        elif isinstance(v, cms.VPSet):
            for x in v: r |= labels(x)
    return r


TASKS = tuple(getattr(cms, n) for n in ('Task', 'ConditionalTask') if hasattr(cms, n))


class V(object):
    def __init__(self): self.s = []; self.t = set(); self.d = 0
    def enter(self, x):
        if isinstance(x, TASKS): self.d += 1
        elif isinstance(x, (cms.EDProducer, cms.EDFilter)) and x.hasLabel_():
            if self.d: self.t.add(x.label_())
            else: self.s.append(x.label_())
    def leave(self, x):
        if isinstance(x, TASKS): self.d -= 1


bad, on, made = [], {}, set(p.producers_())
first = set(p.muhltFixL1.moduleNames()) if hasattr(p, 'muhltFixL1') and p.schedule[0] is p.muhltFixL1 else set()   # first path of the schedule, no filter: made in every event
for q in p.schedule:
    v = V(); q.visit(v); pos = {}
    for i, x in enumerate(v.s): pos.setdefault(x, i)
    for our in ('muhltL3Muons', 'muhltGlobalMuons'):
        rd = [x for x in pos if x != our and our in labels(getattr(p, x))]
        if our in pos:
            on.setdefault(our, []).append(q.label_())
            if not rd: bad.append('%s: %s has no reader' % (q.label_(), our))
            for i in sorted(labels(getattr(p, our)) & made):
                if i in v.t or i in first: continue
                if i not in pos: bad.append('%s: %s input %s not on the path' % (q.label_(), our, i))
                elif pos[i] > pos[our]: bad.append('%s: %s input %s comes later' % (q.label_(), our, i))
        for x in rd:
            if our not in pos or pos[our] > pos[x]: bad.append('%s: %s reads %s, not made before it' % (q.label_(), x, our))
tri = 'HLT_TriMu_10_5_5_DZ_FromL1TkMuon'
print(ver, name, '| paths with muhltL3Muons', len(on.get('muhltL3Muons', [])), 'with muhltGlobalMuons', len(on.get('muhltGlobalMuons', [])), '| TriMu holds', [o for o in on if tri in on[o]], '| problems', len(bad))
for b in bad: print('   ', b)
