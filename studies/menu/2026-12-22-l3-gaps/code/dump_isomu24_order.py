"""Writes the module order of HLT_IsoMu24_FromL1TkMuon (side R of study B, the TriggerResults index order: path modules in order,
Task modules not counted). Run with the study B environment (MENU=switch HM_FIXL1=1). usage: python3 dump_isomu24_order.py > order.txt"""
import sys
import FWCore.ParameterSet.Config as cms
sys.argv = ['cmsRun', '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/pset_studyB.py', 'threads=1', 'maxEvents=1',
            'inputFiles=file:/dev/null', 'outputFile=x.root']
exec(open(sys.argv[1]).read())
class V:
    def __init__(self): self.out = []; self.task = 0
    def enter(self, v):
        if isinstance(v, cms.Task): self.task += 1
        elif not self.task and isinstance(v, (cms.EDProducer, cms.EDFilter, cms.EDAnalyzer)): self.out.append(v.label_())
    def leave(self, v):
        if isinstance(v, cms.Task): self.task -= 1
v = V(); process.HLT_IsoMu24_FromL1TkMuon.visit(v)
print('\n'.join(v.out), file=sys.__stdout__)
