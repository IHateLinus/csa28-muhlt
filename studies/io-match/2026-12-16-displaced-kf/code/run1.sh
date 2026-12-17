source $(dirname $0)/../../../timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
E=/home/users/yagil/csa28/exchange/muhlt/studies/io-match/2026-12-16-displaced-kf/code
nice python3 $E/allfit.py 8; nice python3 $E/shift.py
