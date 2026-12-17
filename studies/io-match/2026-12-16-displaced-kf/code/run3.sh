source $(dirname $0)/../../../timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
E=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-displaced-kf
nice python3 $E/code/count.py prompt 1 $E/out/offline-prompt.npz /ceph/users/yagil/muhlt/prompt-gun-2to40/pt*/probe.root > $E/out/count-prompt.log 2>&1; nice python3 $E/code/plot.py
