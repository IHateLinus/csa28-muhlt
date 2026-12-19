"""HLT PF candidates for calorimeter isolation of muons. A. Yagil 19 Dec 2026 (message read 13:47 PT), "measure cal iso. can use PF as
it will be run after the muon path."
Reads GEN-SIM-DIGI-RAW of CMSSW_20_1_0_pre5 (HLT_75e33 products stored). Reruns HLT PF of the release menu from
the stored calorimeter rec hits, with the stored hltGeneralTracks, hltPhase2L3Muons, hltPfTICL and vertices; release module settings.
Writes a flat NanoAOD-style table: event id, rho, PF candidates above ptMin (pdgId, pt, eta, phi, vz), and the release HLT muon
candidates. Isolation is computed later in python by matching to our muons by run, lumi, event.
usage: cmsRun pf_cfg.py inputFiles=file:... outputFile=... maxEvents=N"""
import FWCore.ParameterSet.Config as cms
from FWCore.ParameterSet.VarParsing import VarParsing
opts = VarParsing('analysis')
opts.register('ptMin', 0.5, VarParsing.multiplicity.singleton, VarParsing.varType.float, 'PF candidates stored above this pT (GeV)')
opts.register('edmOut', '', VarParsing.multiplicity.singleton, VarParsing.varType.string, 'if set, also write the rerun PF products to this EDM file (checks)')
opts.register('nThreads', 1, VarParsing.multiplicity.singleton, VarParsing.varType.int, 'threads')
opts.parseArguments()

from Configuration.Eras.Era_Phase2C26I13M9_cff import Phase2C26I13M9
process = cms.Process('MUHLTPF', Phase2C26I13M9)
process.load('Configuration.StandardSequences.Services_cff')
process.load('FWCore.MessageService.MessageLogger_cfi')
process.MessageLogger.cerr.FwkReport.reportEvery = 100
process.load('Configuration.Geometry.GeometryExtendedRun4D128Reco_cff')
process.load('Configuration.StandardSequences.MagneticField_cff')
process.load('Configuration.StandardSequences.FrontierConditions_GlobalTag_cff')
from Configuration.AlCa.GlobalTag import GlobalTag
process.GlobalTag = GlobalTag(process.GlobalTag, 'auto:phase2_realistic_T35', '')
process.options.numberOfThreads = opts.nThreads
process.options.numberOfStreams = 0
process.maxEvents.input = opts.maxEvents
process.source = cms.Source('PoolSource', fileNames=cms.untracked.vstring(opts.inputFiles))

import importlib, os, re
# the event setup of the release menu: every eventsetup file that HLT_75e33_cff.py loads (ES modules only, no event modules)
process.load('Configuration.StandardSequences.Accelerators_cff')  # as the menu, for its @alpaka ES modules (CPU here)
_cff = os.path.join(os.environ['CMSSW_RELEASE_BASE'], 'src/HLTrigger/Configuration/python/HLT_75e33_cff.py')
for _l in open(_cff):
    _m = re.match(r'fragment\.load\("(HLTrigger/Configuration/HLT_75e33/(?:eventsetup|psets)/\w+)"\)', _l.strip())
    if _m:
        process.load(_m.group(1).replace('/', '.'))
def mod(name):
    m = importlib.import_module('HLTrigger.Configuration.HLT_75e33.modules.%s_cfi' % name)
    setattr(process, name, getattr(m, name).clone())
    return getattr(process, name)
# rerun the release PF from the stored calorimeter rec hits (stored PF rec hits lose their neighbours and cannot be clustered
# again, 19 Dec 14:02 PT). Release sequences, in the release order, without TICL and vertexing: their stored products are used
# (hltPfTICL, hltOfflinePrimaryVertices), as are hltGeneralTracks and hltPhase2L3Muons (process HLT).
for seq in ('HLTPfRecHitUnseededSequence', 'HLTParticleFlowClusterSequence', 'HLTParticleFlowSuperClusteringSequence'):
    process.load('HLTrigger.Configuration.HLT_75e33.sequences.%s_cfi' % seq)
# The HLT that made these samples (CMSSW_20_1_0_pre5, provenance of the RAW, edmProvDump; aging 1000, see the end) ran HCAL barrel thresholds of 0.8, 1.2,
# 1.2, 1.2 GeV (seeds 1, 1.5, 1.5, 1.5) in the PF rec hits and clusters, where the menu file has 0.1, 0.2, 0.3, 0.3 (seeds 0.125,
# 0.25, 0.35, 0.35). Found 19 Dec 14:30 PT by comparing every rerun module with the provenance; all other parameters agree. The
# values the samples were made with are set here, in every place the provenance shows them.
_HB_OLD, _HB_NEW = (0.1, 0.2, 0.3, 0.3), cms.vdouble(0.8, 1.2, 1.2, 1.2)
_SEED_OLD, _SEED_NEW = (0.125, 0.25, 0.35, 0.35), cms.vdouble(1.0, 1.5, 1.5, 1.5)
_nset = [0]
def _hb(ps):
    for k in ps.parameterNames_():
        v = getattr(ps, k)
        if isinstance(v, cms.PSet):
            _hb(v)
        elif isinstance(v, cms.VPSet):
            for x in v:
                _hb(x)
        elif isinstance(v, cms.vdouble) and tuple(round(a, 6) for a in v) == _HB_OLD:
            setattr(ps, k, _HB_NEW); _nset[0] += 1
        elif isinstance(v, cms.vdouble) and tuple(round(a, 6) for a in v) == _SEED_OLD:
            setattr(ps, k, _SEED_NEW); _nset[0] += 1
for _n in ('hltParticleFlowRecHitHBHE', 'hltParticleFlowClusterHBHE', 'hltParticleFlowClusterHCAL'):
    _hb(getattr(process, _n))
print('muhlt pf_cfg: HCAL barrel thresholds set to the values of the sample production in', _nset[0], 'places (provenance shows 7)')
names = ['hltPfTrack', 'hltParticleFlowBlock', 'hltParticleFlowTmpBarrel', 'hltParticleFlowTmp']
pfSeq = cms.Sequence(process.HLTPfRecHitUnseededSequence + process.HLTParticleFlowClusterSequence
                     + process.HLTParticleFlowSuperClusteringSequence + sum([mod(n) for n in names[1:]], mod(names[0])))

process.pfTable = cms.EDProducer('SimplePFCandidateFlatTableProducer',
    src=cms.InputTag('hltParticleFlowTmp'), cut=cms.string('pt > %g' % opts.ptMin), name=cms.string('pf'), doc=cms.string('HLT PF'),
    singleton=cms.bool(False), extension=cms.bool(False),
    variables=cms.PSet(
        pt=cms.PSet(expr=cms.string('pt'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(12)),
        eta=cms.PSet(expr=cms.string('eta'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(12)),
        phi=cms.PSet(expr=cms.string('phi'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(12)),
        vz=cms.PSet(expr=cms.string('vz'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(12)),
        pdgId=cms.PSet(expr=cms.string('pdgId'), type=cms.string('int'), doc=cms.string(''))))
process.muTable = cms.EDProducer('SimpleCandidateFlatTableProducer',
    src=cms.InputTag('hltPhase2L3MuonCandidates', '', 'HLT'), cut=cms.string(''), name=cms.string('relmu'), doc=cms.string('release L3 muon candidates'),
    singleton=cms.bool(False), extension=cms.bool(False),
    variables=cms.PSet(
        pt=cms.PSet(expr=cms.string('pt'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(14)),
        eta=cms.PSet(expr=cms.string('eta'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(14)),
        phi=cms.PSet(expr=cms.string('phi'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(14))))
# check that the rerun reproduces the release: rho and PF MET from our PF next to the values stored by the release in the same event
from HLTrigger.Configuration.HLT_75e33.modules.hltFixedGridRhoFastjetAll_cfi import hltFixedGridRhoFastjetAll
from HLTrigger.Configuration.HLT_75e33.modules.hltPFMET_cfi import hltPFMET
process.muhltRho = hltFixedGridRhoFastjetAll.clone(pfCandidatesTag='hltParticleFlowTmp')
process.muhltPFMET = hltPFMET.clone(src='hltParticleFlowTmp')
process.rhoTable = cms.EDProducer('GlobalVariablesTableProducer', name=cms.string(''),
    variables=cms.PSet(rhoHLT=cms.PSet(src=cms.InputTag('hltFixedGridRhoFastjetAll', '', 'HLT'), type=cms.string('double'), doc=cms.string('stored HLT rho')),
                       rhoOurs=cms.PSet(src=cms.InputTag('muhltRho'), type=cms.string('double'), doc=cms.string('rho from the rerun PF'))))
def metTable(name, tag):
    return cms.EDProducer('SimpleMETFlatTableProducer', src=tag, name=cms.string(name), doc=cms.string(''),
        singleton=cms.bool(True), extension=cms.bool(False),
        variables=cms.PSet(pt=cms.PSet(expr=cms.string('pt'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(-1)),
                           sumEt=cms.PSet(expr=cms.string('sumEt'), type=cms.string('float'), doc=cms.string(''), precision=cms.int32(-1))))
process.metHLTTable = metTable('metHLT', cms.InputTag('hltPFMET', '', 'HLT'))
process.metOursTable = metTable('metOurs', cms.InputTag('muhltPFMET'))
# release HLT muon calorimeter isolation (HLT_IsoMu24_FromL1TkMuon), release modules and settings, for the release muon candidates
relIso = ['hltPhase2L3MuonsEcalIsodR0p3dRVeto0p000', 'hltPhase2L3MuonsHcalIsodR0p3dRVeto0p000',
          'hltPhase2L3MuonsHgcalLCIsodR0p2dRVetoEM0p00dRVetoHad0p02minEEM0p00minEHad0p00']
relIsoSeq = sum([mod(n) for n in relIso[1:]], mod('hltFixedGridRhoFastjetAllCaloForEGamma') + mod(relIso[0]))
process.relIsoTable = cms.EDProducer('MuhltIsoMapTable', name=cms.string('relmu'), src=cms.InputTag('hltPhase2L3MuonCandidates', '', 'HLT'),
    maps=cms.VInputTag(*[cms.InputTag(n) for n in relIso]), columns=cms.vstring('ecalIso', 'hcalIso', 'hgcalIso'))
process.rhoTable.variables.rhoCaloForEGamma = cms.PSet(src=cms.InputTag('hltFixedGridRhoFastjetAllCaloForEGamma'), type=cms.string('double'),
    doc=cms.string('rho of the release calorimeter isolation'))
process.out = cms.OutputModule('NanoAODOutputModule', fileName=cms.untracked.string(opts.outputFile),
    outputCommands=cms.untracked.vstring('drop *', 'keep nanoaodFlatTable_*Table_*_*'), compressionAlgorithm=cms.untracked.string('LZMA'),
    compressionLevel=cms.untracked.int32(9))
# FIXME, one change to the release: the ECAL cluster time assigner is skipped, because its inputs (EE time digis, 4D vertices)
# are not in the RAW. ECAL PF clusters then carry no time. hltParticleFlowClusterECAL reads the uncorrected clusters directly.
process.hltParticleFlowClusterECAL.inputECAL = cms.InputTag('hltParticleFlowClusterECALUncorrected')
for _n in ('hltParticleFlowTimeAssignerECAL', 'hltEcalBarrelClusterFastTimer'):
    if hasattr(process, _n):
        process.HLTParticleFlowClusterSequence.remove(getattr(process, _n))
print('FIXME muhlt pf_cfg: ECAL cluster time assigner skipped (inputs not stored), ECAL PF clusters without time')
process.p = cms.Path(pfSeq + process.muhltRho + process.muhltPFMET + relIsoSeq + process.pfTable + process.muTable + process.rhoTable + process.metHLTTable + process.metOursTable + process.relIsoTable)
process.e = cms.EndPath(process.out)
# The samples were made with the HL-LHC aging customisation for 1000 fb-1 (provenance of the HLT step: es_hardcode iLumi 1000 with
# HB and HF recalibration, ECAL TL1000 conditions). Found 19 Dec 14:33 PT. The same release customisation is applied here.
from SLHCUpgradeSimulations.Configuration.aging import customise_aging_1000
process = customise_aging_1000(process)
if opts.edmOut:
    process.edm = cms.OutputModule('PoolOutputModule', fileName=cms.untracked.string(opts.edmOut),
        outputCommands=cms.untracked.vstring('drop *', 'keep *_*_*_MUHLTPF', 'keep *_hltParticleFlowClusterECALUnseeded_*_HLT',
            'keep *_hltParticleFlowClusterHCAL_*_HLT', 'keep *_hltPfTICL_*_HLT', 'keep *_hltAK4PFJets_*_HLT', 'keep *_hltPFMET_*_HLT',
            'keep *_hltPhase2L3Muons_*_HLT', 'keep *_hltParticleFlowBlock_*_HLT'))
    process.e += process.edm
