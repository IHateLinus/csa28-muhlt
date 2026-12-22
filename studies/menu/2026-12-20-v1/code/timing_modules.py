"""CPU time per event of chosen modules from a job's resources.json (ResourcesMonitoring). time_thread over the events in which the
module ran, and over all events of the job. One job on a shared machine (load noted in the report). NOT CHECKED.
usage: timing_modules.py <resources.json> label [label ...]"""
import json, sys
d = json.load(open(sys.argv[1])); N = d['total']['events']
M = {m['label']: m for m in d['modules']}
print(f'job events {N}')
for lab in sys.argv[2:]:
    m = M.get(lab)
    if m is None: print(f'{lab}: not in job'); continue
    print(f"{lab} ({m['type']}): ran in {m['events']} events, {m['time_thread'] / max(m['events'], 1):.2f} ms per event where it ran, "
          f"{m['time_thread'] / N:.2f} ms per job event")
