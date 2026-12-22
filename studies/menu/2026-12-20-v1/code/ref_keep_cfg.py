"""Reference job of our chain with the inputs of muhltL3Muons kept, for the menu integration check (hltmenu 22 Dec 06:45 PT: muhltL3Muons
kinematics differ in 26 of 58 events between our reference and the menu). menu_cfg.py as in reference-c4416d2-fixL1-0 (lostFixes=1 default,
fixL1=0, rho=1), plus hltGeneralTracks, hltOnlineBeamSpot and the DT and CSC segments kept. No other change.
usage: cmsRun ref_keep_cfg.py inputFiles=file:<file> maxEvents=81"""
import sys
sys.argv = ['menu_cfg.py', 'fixL1=0', 'rootOut=out.root'] + [a for a in sys.argv[1:] if a.startswith(('inputFiles=', 'maxEvents='))]
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from menu_cfg import *   # noqa: F401,F403
process.out.outputCommands += ['keep *_hltGeneralTracks_*_*', 'keep *_hltOnlineBeamSpot_*_*', 'keep *_hltDt4DSegments_*_*', 'keep *_hltCscSegments_*_*']
