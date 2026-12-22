"""Diagnostic run for the good muons MuhltPromptMuons loses (21 Dec 2026, A. Yagil "yes, run the diagnostic job"). menu_cfg.py as in the
signal rerun (fixL1=1, rho on), restricted to the events of out/l3_loss_muons.csv where the release L3 finds a prompt muon and ours does not,
and also keeping the HLT general tracks and the DT and CSC segments. Event IDs can repeat between ZMM and W files, so a few extra events may run.
usage: cmsRun diag_cfg.py inputs=<file with two lines: input files, run:lumi:event list>"""
import sys
lines = open([a.split('=', 1)[1] for a in sys.argv if a.startswith('inputs=')][0]).read().split('\n')
sys.argv = ['menu_cfg.py', 'fixL1=1', 'maxEvents=-1', 'rootOut=out.root', 'inputFiles=' + lines[0].split()[0]] + (['fixVariants=1'] if __import__('os').environ.get('FIXVAR') == '1' else [])   # FIXVAR=1: the loosened clones side by side (21 Dec)
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from menu_cfg import *   # noqa: F401,F403
import FWCore.ParameterSet.Config as cms
process.source.fileNames = cms.untracked.vstring(*lines[0].split())
process.source.eventsToProcess = cms.untracked.VEventRange(*[f'{e}-{e}' for e in lines[1].split()])
process.out.outputCommands += ['keep *_hltGeneralTracks_*_*', 'keep *_hltDt4DSegments_*_*', 'keep *_hltCscSegments_*_*']
import os
if os.environ.get('KEEP_TRACKING') == '1':   # 21 Dec 14:2x PT, his "why does tracking miss these tracks?": every track collection of the job and the initial step classifier scores
    process.out.outputCommands += ['keep recoTracks_*_*_MUHLT', 'keep *_hltInitialStepTrackTorchClassifierOutput_*_*', 'keep *_hltPhase2PixelTracks_*_*', 'keep *_hltPhase2PixelVertices_*_*', 'keep *_hltOfflinePrimaryVertices_*_*']
if os.environ.get('MUHLT_DEBUG') == '1':   # 21 Dec 16:0x PT, fix 2 approved "2 & 3 are OK": print why barrel tracks above 15 GeV match no DT segment
    process.muhltL3Muons.debug = cms.bool(True)
