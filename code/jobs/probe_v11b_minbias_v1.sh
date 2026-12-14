#!/bin/bash
# probe-v11b MinBias v1 (14 Dec 2026): the probe ntuple (v11b, |dx| window 50 cm) on the 5 copied MinBias files, one job per file.
# Made from probe_v11b_prod_v1.sh. 5 jobs (no go file needed, under 10). A. Yagil 14 Dec 13:1x PT "launch  agents as said" (agent 2: MinBias fake rate).
# Go: messages/to-cc/go-probe-v11b-prod-v1.txt (A. Yagil 14 Dec 13:0x PT, "1. go").
# Files: code/samples/samples-pre5-muon-v2.txt (10 ZMM, 10 WToMuNu) and code/samples/samples-pre5-highpt-v1.txt
# (5 SingleMuPt1000, 5 ZpToMM_m6000). A job starts when its file is copied (no .part) and when
#   - fewer than MAXJ of these jobs run, and
#   - all processes of user yagil together use less than CAP_GB minus JOB_GB of memory (CLAUDE.md: 120 GB for all our jobs).
# A file still missing after every copy worker logged "all done" is skipped with a warning (FIXME: rerun by hand after a re-copy).
# Outputs /ceph/users/yagil/muhlt/probe-v11b-prod-v1/<dataset>/<file id>_numEvent100.root, logs <file id>.log.
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v11b-minbias-v1
OUT2=/ceph/users/yagil/muhlt/probe-v11b-prod-v1  # the other runner: its running jobs count too
LOGS=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs
MAXJ=10; CAP_GB=120; JOB_GB=6
mkdir -p $OUT
running() { local n=0; for l in $OUT/*/*.log $OUT2/*/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
# memory of all yagil processes except this production's jobs, plus JOB_GB reserved per running job of this production
# (a freshly started job has not reached its full size yet)
memgb() { local base=$(ps -u yagil -o rss=,args= | grep -v 'probe-v11b-prod-v1\|probe-v11b-minbias-v1' | awk '{m+=$1}END{printf "%d", m/1e6}'); echo $(( base + $(running) * JOB_GB )); }
copies_done() { true; }  # MinBias files were copied on 13 Dec
LIST=$(cat $REPO/code/samples/samples-pre5-minbias-v1.txt)
# Poll: start any file that is copied, in list order among the ready ones, while there is room. Ends when every file has a log or was skipped.
while true; do
  left=0
  for f in $LIST; do
    rel=$(echo $f | cut -d/ -f4); ds=$(echo $f | cut -d/ -f5); rest=$(echo $f | cut -d/ -f6-)
    in=/ceph/users/yagil/samples/relval/$rel/$ds/$rest; id=$(basename $f .root)
    mkdir -p $OUT/$ds
    [ -f $OUT/$ds/$id.log ] || [ -f $OUT/$ds/$id.skipped ] && continue
    if [ ! -f $in ]; then
      if copies_done; then echo "$(date) WARNING missing input after all copies ended, skipped: $in" | tee $OUT/$ds/$id.skipped; else left=$((left+1)); fi
      continue
    fi
    left=$((left+1))
    [ $(running) -lt $MAXJ ] && [ $(( $(memgb) + JOB_GB )) -le $CAP_GB ] || continue
    cat > $OUT/$ds/$id.sh <<EOS
#!/bin/bash
source /cvmfs/cms.cern.ch/cmsset_default.sh
cd /ceph/users/yagil/muhlt/CMSSW_20_1_0_pre5/src && eval \$(scramv1 runtime -sh)
cd $OUT/$ds
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cmsRun $REPO/code/Muhlt/Probe/test/probe_cfg.py inputFiles=file:$in maxEvents=-1 outputFile=$id.root ioMaxAbsDx=50 nThreads=1
echo "RUN END rc=\$?"
EOS
    setsid nohup nice -n 19 bash $OUT/$ds/$id.sh > $OUT/$ds/$id.log 2>&1 < /dev/null &
    echo "$(date) started $ds $id (running $(running), yagil memory $(memgb) GB)"
    sleep 20
  done
  [ $left -eq 0 ] && break
  sleep 60
done
echo "$(date) runner: all jobs started or skipped"
