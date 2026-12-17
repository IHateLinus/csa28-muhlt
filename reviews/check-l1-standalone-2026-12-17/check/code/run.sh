#!/bin/bash
set --  "$@"
A=("$@"); set --
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh >/dev/null 2>&1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
P=$(command -v python || command -v python3)
exec nice -n 19 $P "${A[@]}"
