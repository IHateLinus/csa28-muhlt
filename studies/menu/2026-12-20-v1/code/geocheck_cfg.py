"""Geometry check (20 Dec 2026): the menu v1 job plus tracker clusters and HGCAL rechits kept, to compare the module ids seen in one
sample with those of our D128 relval. usage: cmsRun geocheck_cfg.py inputFiles=<file> maxEvents=3 fixL1=1 rootOut=out.root"""
import sys
sys.path.insert(0, '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-20-v1/code')
from menu_cfg import process
process.out.outputCommands += ['keep *_hltSiPhase2Clusters_*_*', 'keep *_hltHGCalRecHit_*_*']
