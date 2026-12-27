"""Full S7 menu with HM_MUHLTPF=1, customiseMuhlt.py unpatched (ver=base) or patched (ver=patched), same events (26 Dec 2026).
The rest is the master's pset_muset.py, variant S7, read only. Library: demo-dev as it is, only the order of modules differs."""
import sys, importlib.util
W = '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-interface/code'
ver = [a.split('=')[1] for a in sys.argv if a.startswith('ver=')][0]; sys.argv = [a for a in sys.argv if not a.startswith('ver=')]
assert ver in ('base', 'patched'), ver
_sp = importlib.util.spec_from_file_location('customiseMuhlt', '%s/%s/customiseMuhlt.py' % (W, ver)); _m = importlib.util.module_from_spec(_sp); sys.modules['customiseMuhlt'] = _m; _sp.loader.exec_module(_m)
m1 = [a for a in sys.argv if a == 'allpaths']; sys.argv = [a for a in sys.argv if a != 'allpaths']   # allpaths: HM_MUHLTM1=1, where the unpatched menu can run
_s = open('/home/users/yagil/csa28/hltmenu/muon-settings-2026-12-26/pset_muset.py').read()
_a = '"S7": {}'; assert _s.count(_a) == 1
exec(_s.replace(_a, '"S7": {"HM_MUHLTPF": "1"%s}' % (', "HM_MUHLTM1": "1"' if m1 else '')))
process.muOut.outputCommands += ['keep *_hltPfTrack_*_*', 'keep recoPFCandidates_hltParticleFlowTmp_*_*', 'keep recoPFJets_hltAK4PFPuppiJets_*_*']
print('pf_cfg', ver, 'PF sequence starts with', process.HLTParticleFlowSequence.moduleNames().__len__(), 'modules', str(process.HLTParticleFlowSequence)[:80])
