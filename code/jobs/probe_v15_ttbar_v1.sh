#!/bin/bash
# probe-v15 ntuples on 30 RelValTTbar_14TeV files (CMSSW_20_1_0_pre5, PU200, D128), 17 Dec 2026.
# Go: messages/to-cc/go-samples-pre5-ttbar-v1.txt. Same config and settings as probe_v15_prod_v1.sh (ioMaxAbsDx=100, ioMinMatches=0, 1 thread).
# A job starts when its input copy is complete (no .part left, copy log says done). At most MAXJ jobs in parallel,
# and all processes of user yagil together below CAP_GB (jobs younger than 2 minutes count JOB_GB each).
# Outputs /ceph/users/yagil/muhlt/probe-v15-prod-v1/RelValTTbar_14TeV/<file id>.root and .log. A file with a .log is not started again.
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v15-prod-v1
AREA=/ceph/users/yagil/muhlt/v15/CMSSW_20_1_0_pre5/src
FL=$REPO/code/samples/samples-pre5-ttbar-v1.txt
SAM=/ceph/users/yagil/samples/relval
MAXJ=8; CAP_GB=100; JOB_GB=4
ds=RelValTTbar_14TeV; mkdir -p $OUT/$ds
running() { local n=0; for l in $OUT/$ds/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
young() { find $OUT/$ds -name '*.log' -newermt '-2 minutes' -size -2k 2>/dev/null | wc -l; }
memgb() { echo $(( $(ps -u yagil -o rss= | awk '{m+=$1}END{printf "%d", m/1e6}') + $(young) * JOB_GB )); }
todo=$(cat $FL)
while [ -n "$todo" ]; do
  left=""
  for f in $todo; do
    id=$(basename $f .root); in=$SAM/$(echo $f | cut -d/ -f4-)
    [ -f $OUT/$ds/$id.log ] && continue
    if [ ! -f "$in" ]; then left="$left $f"; continue; fi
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
    echo "$(date) started $id (running $(running), yagil memory $(memgb) GB)"
    sleep 10
  done
  todo=$left; [ -n "$todo" ] && sleep 60
done
while [ $(running) -gt 0 ]; do sleep 20; done
echo "$(date) PRODUCTION END ok $(grep -l 'RUN END rc=0' $OUT/$ds/*.log | wc -l) failed $(grep -l 'RUN END rc=[1-9]' $OUT/$ds/*.log | wc -l)"
