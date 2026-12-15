#!/bin/bash
# unseeded-io, 15 Dec 2026. A. Yagil 15 Dec ~12:02 PT "can do all muons all the time"; go "yes to the 2-4 jobs proposed" (12:05).
# Re-extract the 55 MinBias files of overall-eff run-20261215-0607 with every track that has a muon signal stored (no L1 seed condition).
# cd ~/csa28/exchange/muhlt/studies/io-match/2026-12-15-unseeded-io; setsid nohup nice -n 19 bash code/run_extract.sh > out/runner-$(date +%Y%m%d-%H%M).log 2>&1 < /dev/null &
set -u
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh); cd - > /dev/null
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FL=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff/out/run-20261215-0607/file_list.txt
OUT=out/run-$(date +%Y%m%d-%H%M)
if [ -e $OUT ]; then echo "$OUT exists"; exit 1; fi
mkdir -p $OUT/minbias; cp $FL $OUT/file_list.txt
MARGS=$(awk '$1=="MinBias"{printf " %s=%s", $1, $2}' $FL)
/usr/bin/time -v python3 code/extract_unseeded.py --l1 l1tk,l1tkfix --dump l1tkdfix=fix,l1tkc1=c1 $OUT/minbias $MARGS > $OUT/extract_minbias.log 2>&1
echo "RUN END rc=$?"
