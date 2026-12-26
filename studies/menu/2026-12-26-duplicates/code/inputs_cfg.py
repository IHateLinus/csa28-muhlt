"""Inputs of MuhltPromptMuons in every event (26 Dec 2026, duplicate fix test on BsToMuMu and EtaBToJpsiJpsi): menu_cfg.py with the corrected L1,
reduced to the GT emulation, tracking, muon segments and muhltL3Muons. The release and MUHLT_ trigger paths are not run.
usage: cmsRun inputs_cfg.py inputFiles=file:a.root maxEvents=500 fixL1=1 type2=1 type2All=1 rootOut=in.root"""
import FWCore.ParameterSet.Config as cms
_g = {'__name__': 'inputs'}
exec(open('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code/menu_cfg.py').read(), _g)
process = _g['process']
_isTrig = lambda x: x.label_().startswith('HLT_') or x.label_().startswith('MUHLT_')
assert len([x for x in process.schedule if _isTrig(x)]) == 6 and hasattr(process, 'muhltAllEvents'), [x.label_() for x in process.schedule]
# muhltAllEvents of menu_cfg.py has no beam spot of its own, it relied on the trigger paths for it: put HLTBeginSequence first
process.muhltAllEvents = cms.Path(process.HLTBeginSequence + process.HLTRawToDigiSequence + process.HLTMuonlocalrecoSequence + process.HLTTrackingSequence + process.muhltL3Muons)
process.schedule = cms.Schedule(*([x for x in process.schedule if not _isTrig(x) and x.label_() not in ('muhltAllEvents', 'outPath')] + [process.muhltAllEvents, process.outPath]))
process.out.outputCommands = cms.untracked.vstring('drop *', *['keep *_%s_*_*' % x for x in ('hltGeneralTracks', 'hltDt4DSegments', 'hltCscSegments',
    'muhltTkMuonsGmtFix', 'muhltL3Muons', 'genParticles', 'l1tSAMuonsGmt')],
    'keep *_l1tGTProducer_*_MUHLT', 'keep *_l1tGTAlgoBlockProducer_*_MUHLT', 'keep edmTriggerResults_*_*_MUHLT')
