"""PF muon-ID probe (22 Dec 2026, PF reads muhlt muons, his "agree 100% go w b"; hltmenu go 08:51 PT, his word "ok").
The reference job (ref_keep_cfg.py: menu_cfg.py with fixL1=0, lostFixes=1 default, rho=1) plus one analyzer in an EndPath that calls
PFMuonAlgo's tests on hltPhase2L3Muons and muhltL3Muons for every prompt generator muon above 20 GeV, |eta| < 2.4, dR < 0.01.
No other change. Runs in menu-v1-52259 (pre5 + cms-sw#52259), the menu base.
usage: cmsRun pfprobe_cfg.py inputFiles=file:<file> maxEvents=81 [fixL1=1]"""
import sys
_fix = [a for a in sys.argv[1:] if a.startswith('fixL1=')] or ['fixL1=0']   # default fixL1=0 (the menu), fixL1=1 on request
sys.argv = ['menu_cfg.py', _fix[-1], 'rootOut=out.root'] + [a for a in sys.argv[1:] if a.startswith(('inputFiles=', 'maxEvents='))]
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from menu_cfg import *   # noqa: F401,F403
import FWCore.ParameterSet.Config as cms
process.pfProbe = cms.EDAnalyzer('MuhltPFMuonIdProbe', gen=cms.InputTag('genParticles'),
                                 muonLabels=cms.vstring('hltPhase2L3Muons', 'muhltL3Muons'))
process.pfProbeEnd = cms.EndPath(process.pfProbe)
process.schedule.append(process.pfProbeEnd)
