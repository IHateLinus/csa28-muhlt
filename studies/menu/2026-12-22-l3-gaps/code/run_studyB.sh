#!/bin/bash
# Study B (PF end to end on our muons), 22 Dec 2026. 7 inputs x 2 sides = 14 one-thread cmsRun jobs of pset_studyB.py in the HLT menu
# session's build (demo-dev, branch hltmenu-muhltA, built 21:51 PT). Side R: release muons. Side M: HM_MUHLT=switch HM_MUHLTM1=1 HM_MUHLTPF=1.
# Inputs: ZMM 2 files (all events), TTbar 3 files (all events), QCD MuEnrichedPt5 50-80 and 80-120 Fall26 PU200 1 file each (300 events, xrootd;
# master decision MD-1 22 Dec 21:53 PT, caveat: made with CMSSW_20_0_0_patch2). At most NP jobs at once (default 14).
# usage: run_studyB.sh <tag> [NP]
TAG=$1; NP=${2:-14}; OUT=/ceph/users/yagil/muhlt/studyB-$TAG; PSET=/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-22-l3-gaps/code/pset_studyB.py
RV=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5; V=GEN-SIM-DIGI-RAW/PU_200X_mcRun4_realistic_v1_STD_D128_RegeneratedGS_PU_20261031_202411_RV37-v1/2830000
Q=root://cmsxrootd.fnal.gov//store/mc/Phase2Fall26DIGI
mkdir -p $OUT
cat > $OUT/inputs.txt <<EOT
zmm_1245615f -1 file:$RV/RelValZMM_14/$V/1245615f-b2fc-440e-823f-ecccc9090891.root
zmm_040171cf -1 file:$RV/RelValZMM_14/$V/040171cf-52cb-4f99-9b27-bb6bc15ba501.root
tt_013c3a1c -1 file:$RV/RelValTTbar_14TeV/$V/013c3a1c-3848-4bd4-b934-5b687927285c.root
tt_03051ea8 -1 file:$RV/RelValTTbar_14TeV/$V/03051ea8-16a8-4fa2-8963-85ade53dbbbd.root
tt_07fe1bbd -1 file:$RV/RelValTTbar_14TeV/$V/07fe1bbd-757f-44ce-80a9-90644716b415.root
qcd50_0326ba84 300 $Q/QCD_Pt-50to80_MuEnrichedPt5_TuneCP5_14TeV_pythia8/GEN-SIM-DIGI-RAW/PU200_200X_mcRun4_realistic_v1-v2/2520000/0326ba84-6e97-4dfc-b9e2-7347e18f311a.root
qcd80_04b9fb46 300 $Q/QCD_Pt-80to120_MuEnrichedPt5_TuneCP5_14TeV_pythia8/GEN-SIM-DIGI-RAW/PU200_200X_mcRun4_realistic_v1-v2/100000/04b9fb46-635e-4d50-a3fc-7e62af566009.root
EOT
one() {  # $1 name, $2 maxEvents, $3 input, $4 side
  d=$OUT/$1/$4; mkdir -p $d; cd $d
  source /cvmfs/cms.cern.ch/cmsset_default.sh >/dev/null 2>&1
  cd /ceph/users/yagil/hltmenu/demo-dev/CMSSW_20_1_0_pre5/src && eval $(scram runtime -sh) >/dev/null 2>&1; cd $d
  export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES= MENU=switch HM_FIXL1=1   # MD-4 (master, 22 Dec 21:58 PT): fixed L1 on both sides
  if [ $4 = M ]; then export HM_MUHLT=switch HM_MUHLTM1=1 HM_MUHLTPF=1; fi
  echo "$(date) RUN START $1 $4 $3 branch $(git -C $CMSSW_BASE/src rev-parse --abbrev-ref HEAD) $(git -C $CMSSW_BASE/src rev-parse --short HEAD)" > job.log
  /usr/bin/time -v nice -n 19 cmsRun $PSET threads=1 maxEvents=$2 inputFiles=$3 outputFile=$d/out.root >> job.log 2>&1
  rc=$?; echo "$(date) RUN END rc=$rc" >> job.log; echo "$1 $4 done"   # 22 Dec 23:28 fix: $(date) had reset $? to 0; run 5744401 checked by its time -v exit status
}
export -f one; export OUT PSET
# Shared gate (the HLT menu session, 22 Dec 22:15 PT): before each job, all yagil cmsRun threads (threads= argument, else nlwp) plus this
# job's 1 must stay within 32, else wait 2 min and retry. NP still caps this script's own jobs.
used() { ps -u yagil -o nlwp=,args= | awk '$2 ~ /cmsRun$/ || $2 == "cmsRun" {t=$1; for(i=3;i<=NF;i++) if($i ~ /^threads=/){split($i,a,"="); t=a[2]} s+=t} END{print s+0}'; }
while read n m f; do for side in R M; do
  while [ $(( $(used) + 1 )) -gt 32 ] || [ $(jobs -rp | wc -l) -ge $NP ]; do sleep 120; done
  echo "$(date +%H:%M:%S) start $n $side, yagil cmsRun threads before $(used)"; one $n $m $f $side &
  sleep 5
done; done < $OUT/inputs.txt
wait
echo "$(date) ALL DONE"
