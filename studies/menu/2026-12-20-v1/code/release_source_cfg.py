"""Which release step made each release L3 muon (22 Dec 2026, master's 12:36 question 3 on the 77 barrel muons PF accepts only for the release).
pfprobe_cfg.py unchanged, plus: only the events listed in eventsFile, and the release L3 track collections kept:
hltPhase2L3MuonMerged (the muons' inner tracks), hltPhase2L3OIMuonTrackSelectionHighPurity (outside-in, from L2), hltPhase2L3MuonFilter:L3IOTracksFiltered (inside-out, from L1 tracker muons).
usage: cmsRun release_source_cfg.py inputFiles=file:a.root [inputFiles=...] fixL1=1 eventsFile=<run:lumi:event,...>"""
import sys
_ev = [a.split('=', 1)[1] for a in sys.argv[1:] if a.startswith('eventsFile=')]
sys.argv = [a for a in sys.argv if not a.startswith('eventsFile=')]
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from pfprobe_cfg import *   # noqa: F401,F403
import FWCore.ParameterSet.Config as cms
process.source.eventsToProcess = cms.untracked.VEventRange(*[e + '-' + e for e in open(_ev[0]).read().strip().split(',')])
process.out.outputCommands += ['keep recoTracks_hltPhase2L3MuonMerged_*_*', 'keep recoTracks_hltPhase2L3OIMuonTrackSelectionHighPurity_*_*',
                               'keep recoTracks_hltPhase2L3MuonFilter_L3IOTracksFiltered_*', 'keep recoTrackExtras_hltPhase2L3MuonMerged_*_*']
