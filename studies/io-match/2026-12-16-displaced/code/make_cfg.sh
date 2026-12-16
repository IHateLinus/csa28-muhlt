# makes the two configurations, GEN-SIM and DIGI to HLT
source /ceph/users/yagil/muhlt/displaced-gun-50cm/setup.sh; (cd $CMSSW_BASE/src; scram b -j 2 > /ceph/users/yagil/muhlt/displaced-gun-50cm/scram.log 2>&1; echo scram $?)
C="--conditions auto:phase2_realistic_T35 --geometry ExtendedRun4D128 --era Phase2C26I13M9 --no_exec -n 10"
cmsDriver.py MuhltGun/Gun/python/DisplacedMu50cm_cfi.py -s GEN,SIM --beamspot DBrealisticHLLHC --datatier GEN-SIM --eventcontent FEVTDEBUG $C --python_filename gs_cfg.py --fileout file:gs.root --mc
cmsDriver.py step2 -s DIGI:pdigi_valid,L1TrackTrigger,L1,L1P2GT,DIGI2RAW,HLT:@relvalRun4 --datatier GEN-SIM-DIGI-RAW --eventcontent FEVTDEBUGHLT $C --python_filename digi_cfg.py --filein file:gs.root --fileout file:digi.root --mc
