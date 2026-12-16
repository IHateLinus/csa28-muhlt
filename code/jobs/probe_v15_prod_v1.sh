#!/bin/bash
# probe-v15 production v1 (15 Dec 2026): ntuple v15 (v14 plus the segment time) on the 150 files
# of overall-eff-coord2 run-20261215-0853 (95 signal, 55 MinBias), one 1-thread CPU job per file.
# Go: messages/to-cc/go-probe-v15-prod-v1.txt. Pilot: studies/io-match/2026-12-15-probe-v15, all old branches equal to v14.
# Settings: ioMaxAbsDx=100, ioMinMatches=0. At most MAXJ jobs in parallel, and all processes of user yagil together below
# CAP_GB (jobs younger than 2 minutes count JOB_GB each, because their memory is not yet in ps).
# Outputs /ceph/users/yagil/muhlt/probe-v15-prod-v1/<dataset>/<file id>.root and .log. A file with a .log is not started again.
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v15-prod-v1
AREA=/ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5/src
FL=$REPO/studies/io-match/2026-12-15-overall-eff-coord2/out/run-20261215-0853/file_list.txt
MAXJ=8; CAP_GB=115; JOB_GB=4
mkdir -p $OUT
# wait for the timing jobs of the two paths, other load disturbs them
while ! grep -q 'PRODUCTION END' /ceph/users/yagil/muhlt/two-paths-consistent/jobs/production.log 2>/dev/null; do sleep 15; done
running() { local n=0; for l in $OUT/*/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
young() { find $OUT -name '*.log' -newermt '-2 minutes' -size -2k 2>/dev/null | wc -l; }
memgb() { echo $(( $(ps -u yagil -o rss= | awk '{m+=$1}END{printf "%d", m/1e6}') + $(young) * JOB_GB )); }
for v13 in $(awk '{print $2}' $FL); do
  ds=$(basename $(dirname $v13)); id=$(basename $v13 .root); mkdir -p $OUT/$ds
  [ -f $OUT/$ds/$id.log ] && continue
  in=$(find /ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/$ds -name "$id.root" | head -1)
  if [ -z "$in" ]; then echo "$(date) WARNING input missing, skipped: $ds $id"; continue; fi
  while [ $(running) -ge $MAXJ ] || [ $(( $(memgb) + JOB_GB )) -gt $CAP_GB ]; do sleep 20; done
  cat > $OUT/$ds/$id.sh <<EOS
#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd $AREA && eval \$(scramv1 runtime -sh)
cd $OUT/$ds
export CUDA_VISIBLE_DEVICES="" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cmsRun $REPO/code/probe-v15/Muhlt/Probe/test/probe_cfg.py inputFiles=file:$in maxEvents=-1 outputFile=$id.root ioMaxAbsDx=100 ioMinMatches=0 nThreads=1
echo "RUN END rc=\$?"
EOS
  setsid nohup nice -n 19 bash $OUT/$ds/$id.sh > $OUT/$ds/$id.log 2>&1 < /dev/null &
  echo "$(date) started $ds $id (running $(running), yagil memory $(memgb) GB)"
  sleep 10
done
while [ $(running) -gt 0 ]; do sleep 20; done
echo "$(date) PRODUCTION END ok $(grep -l 'RUN END rc=0' $OUT/*/*.log | wc -l) failed $(grep -l 'RUN END rc=[1-9]' $OUT/*/*.log | wc -l)"
