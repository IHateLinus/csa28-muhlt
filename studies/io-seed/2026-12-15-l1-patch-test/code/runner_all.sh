#!/bin/bash
# l1-patch-test part 3 runner. Go: messages/to-cc/go-l1-patch-test-all-2026-12-15.txt.
# Pilot first: the first file alone, checked (RUN END rc=0, DUMP END rc=0, tkmu rows > 1).
# Then up to MAXJ jobs together. A job starts only while all yagil processes use less than MEMCAP GB (btag shares the machine).
# Skips files whose log already has DUMP END rc=0.
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
R=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5
L=/ceph/users/yagil/muhlt/l1test/out-patch/all/logs; mkdir -p $L
MAXJ=6; MEMCAP=110
list=()
for f in $(find $R/RelValBsToMuMu_14TeV -name '*.root' | sort); do list+=("BsToMuMu $f"); done
for f in $(find $R/RelValMinBias_14TeV -name '*.root' | sort); do list+=("MinBias $f"); done
echo "$(date) runner: ${#list[@]} files"
mem() { ps -u yagil -o rss= | awk '{m+=$1}END{printf "%d", m/1e6}'; }
njobs() { pgrep -u yagil -f 'run_job_all.sh' | wc -l; }
first=1
for item in "${list[@]}"; do
  set -- $item; S=$1; F=$2; ID=$(basename $F .root)
  grep -q 'DUMP END rc=0' $L/$S-$ID.log 2>/dev/null && { echo "$(date) skip $S $ID"; continue; }
  while [ $(njobs) -ge $MAXJ ] || [ $(mem) -ge $MEMCAP ]; do sleep 30; done
  nice -n 19 $C/code/run_job_all.sh $S $F &
  echo "$(date) started $S $ID (running $(njobs), yagil memory $(mem) GB)"
  if [ $first -eq 1 ]; then
    first=0; wait
    n=$(wc -l < /ceph/users/yagil/muhlt/l1test/out-patch/all/$S/${ID}_tkmu.csv 2>/dev/null || echo 0)
    if grep -q 'RUN END rc=0' $L/$S-$ID.log && grep -q 'DUMP END rc=0' $L/$S-$ID.log && [ "$n" -gt 1 ]; then
      echo "$(date) pilot OK ($n tkmu rows) $(grep -E 'Elapsed|Maximum resident' $L/$S-$ID.log | tr '\n' ' ')"
    else echo "$(date) pilot FAILED, stopping"; exit 1; fi
  fi
  sleep 5
done
wait; echo "$(date) runner: all done"
