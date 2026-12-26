#!/bin/bash
# waits until fewer than 16 of this thread's jobs run, then runs the command. usage: when_free.sh <command ...>
exec 9> /ceph/users/yagil/muhlt/l1legs-2026-12-26/slot.lock
flock 9   # waiters take slots one after the other
while [ $(ps -u yagil -o args= | grep -cE "^(cmsRun|python3) .*2026-12-26-(duplicates|l1legs)|^/bin/bash .*l1legs/code/build.sh") -ge 16 ]; do sleep 3; done
"$@" 9>&- &
sleep 8; flock -u 9; exec 9>&-; wait
