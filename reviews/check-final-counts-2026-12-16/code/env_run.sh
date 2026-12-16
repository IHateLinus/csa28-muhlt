#!/bin/bash
source /home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-paths-consistent/code/env.sh
exec nice -n 19 python3 "$@"
