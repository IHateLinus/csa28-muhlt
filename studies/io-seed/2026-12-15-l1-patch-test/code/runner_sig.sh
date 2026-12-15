#!/bin/bash
# l1-patch-test part 3b runner (15 Dec 2026): all six variants on the other signal files of the overall-eff study
# (ZMM, WToMuNu, Upsilon1S, EtaBToJpsiJpsi, ZpToMM_m6000, SingleMuPt1000: the files of overall-eff run-20261215-0607/file_list.txt).
# Request: A. Yagil 15 Dec, "start both 1 & 2" (2 = union efficiency with the fixed L1 + coord2 scale).
# Go: messages/to-cc/go-l1-patch-test-sig-2026-12-15.txt. Same job script and limits as runner_all.sh (shares its MAXJ count).
C=/home/users/yagil/csa28/exchange/muhlt/studies/io-seed/2026-12-15-l1-patch-test
R=/ceph/users/yagil/samples/relval/CMSSW_20_1_0_pre5
FL=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-14-overall-eff/out/run-20261215-0607/file_list.txt
L=/ceph/users/yagil/muhlt/l1test/out-patch/all/logs; mkdir -p $L
MAXJ=6; MEMCAP=110
mem() { ps -u yagil -o rss= | awk '{m+=$1}END{printf "%d", m/1e6}'; }
njobs() { pgrep -u yagil -f 'run_job_all.sh' | wc -l; }
n=0
while read S P; do
  [ "$S" == BsToMuMu ] || [ "$S" == MinBias ] && continue
  ds=$(basename $(dirname $P)); ID=$(basename $P .root)
  F=$(find $R/$ds -name "$ID.root" | head -1)
  [ -n "$F" ] || { echo "$(date) WARNING no RAW file for $S $ID, skipped"; continue; }
  grep -q 'DUMP END rc=0' $L/$S-$ID.log 2>/dev/null && { echo "$(date) skip $S $ID"; continue; }
  while [ $(njobs) -ge $MAXJ ] || [ $(mem) -ge $MEMCAP ]; do sleep 30; done
  nice -n 19 $C/code/run_job_all.sh $S $F < /dev/null &
  n=$((n+1)); echo "$(date) started $S $ID (job $n, running $(njobs), yagil memory $(mem) GB)"
  sleep 5
done < $FL
wait; echo "$(date) runner: all done"
