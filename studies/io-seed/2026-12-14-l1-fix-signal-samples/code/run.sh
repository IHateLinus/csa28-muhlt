#!/bin/bash
# Runner (14 Dec 2026). Redo everything on all finished probe v13 files: list, build, validate, analyze.
# usage: run.sh [all|build|analyze]   Start it detached, e.g.
#   setsid nohup nice -n 19 bash code/run.sh all > out/run.log 2>&1 < /dev/null &
# Writes only under this study's out/. Moves an earlier out/ content to out/earlier/<time>/ first (never deletes).
source /cvmfs/cms.cern.ch/cmsset_default.sh; cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval $(scramv1 runtime -sh)
S=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-14-l1-fix-signal-samples
cd $S
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
P=/ceph/users/yagil/muhlt/probe-v13-prod-v1
STEP=${1:-all}
if [ "$STEP" == "all" ] || [ "$STEP" == "build" ]; then
  if [ -f out/files_used.txt ]; then
    E=out/earlier/$(date +%Y%m%d-%H%M%S); mkdir -p $E
    for f in out/files_used.txt out/truth.csv.gz out/l1.csv.gz out/events.csv.gz out/tables out/plots out/validation.txt out/summary.md; do
      [ -e $f ] && mv $f $E/
    done
  fi
  # signal samples only; a file counts when its .log ends with "RUN END rc=0" and the .root exists
  : > out/files_used.txt
  for d in RelValBsToMuMu_14TeV:BsToMuMu RelValZMM_14:ZMM RelValWToMuNu_14TeV:WToMuNu RelValUpsilon1SToMuMu_14:Upsilon1S \
           RelValEtaBToJpsiJpsi_14TeV:EtaBToJpsiJpsi RelValZpToMM_m6000_14TeV:ZpToMM6TeV RelValSingleMuPt1000:SingleMuPt1000; do
    for l in $P/${d%%:*}/*.log; do
      [ -e "$l" ] || continue
      if [ "$(tail -1 $l)" == "RUN END rc=0" ] && [ -f ${l%.log}.root ]; then echo "${d##*:} ${l%.log}.root" >> out/files_used.txt; fi
    done
  done
  echo "files: $(wc -l < out/files_used.txt) at $(date)"
  python3 code/build.py out out/files_used.txt || exit 1
  python3 code/validate.py out > out/validation.txt
fi
if [ "$STEP" == "all" ] || [ "$STEP" == "analyze" ]; then
  python3 code/analyze.py out
fi
echo RUN END rc=$?
