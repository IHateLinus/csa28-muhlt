source $(dirname $0)/../../../timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
E=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-displaced-kf
nice python3 $E/code/count.py displaced 50 $E/out/offline-displaced.npz /ceph/users/yagil/muhlt/displaced-gun-50cm/pt*/probe.root > $E/out/count-displaced.log 2>&1
nice python3 $E/code/rate_all.py 8 30 > $E/out/rate-all.log 2>&1; nice python3 $E/code/plot.py
