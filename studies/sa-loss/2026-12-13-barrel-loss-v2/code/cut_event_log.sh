#!/bin/bash
# usage: cut_event_log.sh <log> <lumi> <event> <out>   cut one event's block out of the verbose cmsRun log
awk -v pat="Event $3, LumiSection $2 on" '/Begin processing/{p=0} index($0,pat) {p=1} p' "$1" | grep -v "^%MSG" > "$4"
