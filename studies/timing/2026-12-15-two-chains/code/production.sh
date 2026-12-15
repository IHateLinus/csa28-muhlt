#!/bin/bash
# The approved 4 jobs: 2 chains x 2 repeats of 300 events. Both chains of a repeat run together, repeat 2 follows repeat 1.
H=/home/users/yagil/csa28/exchange/muhlt/studies/timing/2026-12-15-two-chains
for r in 1 2; do bash $H/code/start_pair.sh bs300-r$r 300; done
echo "$(date) PRODUCTION END"
