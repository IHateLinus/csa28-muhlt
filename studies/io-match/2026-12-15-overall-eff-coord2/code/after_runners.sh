#!/bin/bash
# Wait until both l1-patch-test runners (part 3 and 3b) logged "all done" with every log ending DUMP END rc=0, then start run_coord2.sh.
A=/ceph/users/yagil/muhlt/l1test/out-patch
cd /home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-15-overall-eff-coord2
until grep -q 'all done' $A/all-runner.log && grep -q 'all done' $A/sig-runner.log; do sleep 60; done
bad=$(grep -L 'DUMP END rc=0' $A/all/logs/*.log | wc -l); n=$(ls $A/all/logs/*.log | wc -l)
echo "$(date) runners done: $n logs, $bad without DUMP END rc=0"
if [ $bad -ne 0 ] || [ $n -ne 150 ]; then echo "$(date) NOT starting run_coord2.sh"; exit 1; fi
bash code/run_coord2.sh > out/runner-$(date +%Y%m%d-%H%M).log 2>&1
echo "$(date) run_coord2 finished: $(tail -1 out/runner-*.log | tail -1)"
