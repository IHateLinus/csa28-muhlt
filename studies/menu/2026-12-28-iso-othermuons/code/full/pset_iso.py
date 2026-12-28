# Full menu of ours on pre7 (pset_full.py of pre7-full-2026-12-27, read only, final settings), with muhltIso040.skipOtherMuons = True when ISOSKIP=1. Nothing else differs.
# usage: ISOSKIP=0|1 cmsRun pset_iso.py menu=ours role=rate loose=0 threads=4 maxEvents=N inputFiles_load=input.txt outDir=.
import os
import FWCore.ParameterSet.Config as cms
_T = '/ceph/users/yagil/hltmenu/pre7-full-2026-12-27/pset_full.py'
_s = os.environ['ISOSKIP']; assert _s == '0' or _s == '1', _s
_n = {'__name__': 'pset_full', '__file__': _T}; exec(open(_T).read(), _n); process = _n['process']
if _s == '1': process.muhltIso040.skipOtherMuons = cms.bool(True)
print('pset_iso ISOSKIP', _s, process.muhltIso040.dumpPython(), process.muhltIso025.dumpPython())
if os.environ.get('ISODUMP'): open(os.environ['ISODUMP'], 'w').write(process.dumpPython())
