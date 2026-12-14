#!/bin/bash
# probe-v12 production v1 (14 Dec 2026): the probe ntuple v12 (v11b plus the shower measure io_ch_nrh*, |dx| window 50 cm),
# one job per file. Go: messages/to-cc/go-probe-v12-prod-v1.txt (A. Yagil 14 Dec 15:24 PT, "start these. Will respond to 1-8 next").
# Code: code/probe-v12/Muhlt, built in /ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5 (separate from the v11b area).
# Files: code/samples/samples-pre5-lowpt-v1.txt (20 BsToMuMu, 20 MinBias), samples-pre5-lowpt-v2.txt (Upsilon1S, EtaB->JpsiJpsi,
# SinglePiFlatPt0p7To10), reruns of samples-pre5-minbias-v1.txt and the BsToMuMu files of samples-pre5-muon-v1.txt, and the files of
# samples-pre5-muon-v2.txt and samples-pre5-highpt-v1.txt that v11b production v1 had not started (a v11b log exists = skipped here).
# A job starts when its file is copied (no .part) and when
#   - fewer than MAXJ jobs of this production and of v11b production v1 together run, and
#   - all processes of user yagil together use less than CAP_GB minus JOB_GB of memory (CLAUDE.md: 120 GB for all our jobs).
# A file still missing after every copy worker logged "all done" is skipped with a warning (FIXME: rerun by hand after a re-copy).
# Outputs /ceph/users/yagil/muhlt/probe-v12-prod-v1/<dataset>/<file id>_numEvent100.root, logs <file id>.log.
REPO=/home/users/yagil/csa28/exchange/muhlt
OUT=/ceph/users/yagil/muhlt/probe-v12-prod-v1
OUT11=/ceph/users/yagil/muhlt/probe-v11b-prod-v1
AREA=/ceph/users/yagil/muhlt/v12/CMSSW_20_1_0_pre5/src
LOGS=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5/logs
MAXJ=10; CAP_GB=120; JOB_GB=6
mkdir -p $OUT
running() { local n=0; for l in $OUT/*/*.log $OUT11/*/*.log; do [ -f "$l" ] && ! grep -q "RUN END" "$l" && n=$((n+1)); done; echo $n; }
memgb() { local base=$(ps -u yagil -o rss=,args= | grep -v "probe-v11b-prod-v1\|probe-v12-prod-v1" | awk '{m+=$1}END{printf "%d", m/1e6}'); echo $(( base + $(running) * JOB_GB )); }
CLOGS="copy-v2-zmm copy-v2-wmunu copy-highpt-v1 copy-lowpt-v1-bs-a copy-lowpt-v1-bs-b copy-lowpt-v1-mb-a copy-lowpt-v1-mb-b copy-lowpt-v2-ups copy-lowpt-v2-etab copy-lowpt-v2-pi"
copies_done() { local n=0; for c in $CLOGS; do grep -q "all done" $LOGS/$c.log 2>/dev/null && n=$((n+1)); done; [ $n -eq $(echo $CLOGS | wc -w) ]; }
S=$REPO/code/samples
LIST=$(cat $S/samples-pre5-lowpt-v1.txt $S/samples-pre5-minbias-v1.txt; grep BsToMuMu $S/samples-pre5-muon-v1.txt; cat $S/samples-pre5-lowpt-v2.txt $S/samples-pre5-muon-v2.txt $S/samples-pre5-highpt-v1.txt)
while true; do
  left=0
  for f in $LIST; do
    rel=$(echo $f | cut -d/ -f4); ds=$(echo $f | cut -d/ -f5); rest=$(echo $f | cut -d/ -f6-)
    in=/ceph/users/yagil/samples/relval/$rel/$ds/$rest; id=$(basename $f .root)
    [ -f $OUT11/$ds/$id.log ] && continue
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
cd $AREA && eval \$(scramv1 runtime -sh)
cd $OUT/$ds
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cmsRun $REPO/code/probe-v12/Muhlt/Probe/test/probe_cfg.py inputFiles=file:$in maxEvents=-1 outputFile=$id.root ioMaxAbsDx=50 nThreads=1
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
