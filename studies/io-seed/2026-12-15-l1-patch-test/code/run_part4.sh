#!/bin/bash
# l1-patch-test part 4 (15 Dec 2026): one 1-thread job per sample that runs the part-4 variants on every part-3 file of that
# sample, one file after the other (cmsRun, then dump). Request A. Yagil 15 Dec 09:18 "do all".
# usage: run_part4.sh <BsToMuMu|MinBias> [maxEvents per file, default -1] [max files, default all]
# Outputs /ceph/users/yagil/muhlt/l1test/out-patch/part4/<sample>/<id>.root and <id>_{tkmu,stubs}.csv, log per file in logs/.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
R=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5
S=$1; N=${2:--1}; NF=${3:-100000}; nf=0
case $S in BsToMuMu) DS=RelValBsToMuMu_14TeV ;; MinBias) DS=RelValMinBias_14TeV ;; *) echo "bad sample $S"; exit 1 ;; esac
O=/ceph/users/yagil/muhlt/l1test/out-patch/part4/$S; L=/ceph/users/yagil/muhlt/l1test/out-patch/part4/logs
[ "$N" != "-1" ] && O=$O-pilot$N
mkdir -p $O $L
cd /ceph/users/yagil/muhlt/l1test/CMSSW_20_1_0_pre5_patch/src && source /cvmfs/cms.cern.ch/cmsset_default.sh && eval `scramv1 runtime -sh`
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=
cd $O
echo "$(date) start $S maxEvents $N"
for F in $(find $R/$DS -name '*.root' | sort); do
  ID=$(basename $F .root)
  [ $nf -ge $NF ] && break
  [ -f /ceph/users/yagil/muhlt/l1test/out-patch/all/$S/${ID}_tkmu.csv ] || { echo "$(date) skip $ID (not in part 3)"; continue; }
  grep -q 'DUMP END rc=0' $L/$S-$ID-$N.log 2>/dev/null && { echo "$(date) done before $ID"; continue; }
  nf=$((nf+1))
  {
    date; echo "input $F"
    /usr/bin/time -v cmsRun $C/code/rerun_part4_cfg.py inputFiles=file:$F maxEvents=$N outputFile=$O/$ID.root
    rc=$?; echo "RUN END rc=$rc"
    EF=$O/$ID.root; [ "$N" != "-1" ] && EF=$O/${ID}_numEvent$N.root   # VarParsing adds _numEvent<N> when maxEvents is set
    if [ $rc -eq 0 ]; then python3 $C/code/dump_part4.py $O $ID $EF; echo "DUMP END rc=$?"; fi
    date
  } > $L/$S-$ID-$N.log 2>&1
  echo "$(date) $ID $(grep -c 'END rc=0' $L/$S-$ID-$N.log)/2 ok"
done
echo "$(date) all done $S"
