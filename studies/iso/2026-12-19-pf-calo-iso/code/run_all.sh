#!/bin/bash
# Runs every job script of pf-calo-iso-v1, 40 in parallel, nice 19, one log per job.
cd /ceph/users/yagil/muhlt/pf-calo-iso-v1
ls */*.sh | xargs -P 40 -I{} sh -c 'nice -n 19 bash {} > ${0%.sh}.log 2>&1' {}
echo "ALL END $(date)"
