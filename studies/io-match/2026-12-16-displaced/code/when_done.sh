# waits for the nine gun jobs, then counts
D=/ceph/users/yagil/muhlt/displaced-gun-50cm; N=~/csa28/exchange/muhlt/studies/io-match/2026-12-16-displaced
until [ $(grep -l JOBDONE $D/pt*.log | wc -l) -eq 9 ]; do sleep 20; done
source ~/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh; cd $N
grep -h "rc=" $D/pt*.log | sort | uniq -c
nice python3 code/disp.py gun-50cm 50 9 $D/pt*/probe.root 2>&1 | grep -v TInterp | tail -5
