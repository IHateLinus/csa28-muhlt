#!/bin/bash
# two 1-thread jobs of 300 events, then the comparison with python
cd /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v3/code
for s in bs mb; do bash run_one.sh N $s v1 300 > /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v3/out/run-N-$s-v1.log 2>&1 & done; wait
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
for s in bs mb; do python3 /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v3/code/compare_module.py N $s /ceph/users/yagil/muhlt/two-paths-v3/jobs/N-$s-v1/out.root 300; done > /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v3/out/compare_module.txt 2>&1
echo CHECKDONE >> /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-16-module-v3/out/compare_module.txt
