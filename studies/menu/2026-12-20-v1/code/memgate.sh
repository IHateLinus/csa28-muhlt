#!/bin/bash
# usage: memgate.sh <GB needed> <command...>. Waits until all processes of user yagil plus <GB needed> fit in 120 GB (CLAUDE.md machine limit), then runs the command. 21 Dec 2026.
NEED=$1; shift
while true; do U=$(ps -u yagil -o rss= | awk '{s+=$1} END {printf "%d", s/1e6}'); [ $((U + NEED)) -le 120 ] && break; sleep 60; done
echo "$(date) memgate: $U GB in use, starting"; exec "$@"
