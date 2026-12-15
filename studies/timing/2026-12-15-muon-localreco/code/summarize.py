"""Per-module mean time per event from FastTimerService JSON (15 Dec 2026)."""
import json, sys
for f in sys.argv[1:]:
    j = json.load(open(f)); print('==', f)
    tot = 0
    for m in j['modules']:
        if m['label'].startswith('hlt'):
            ev = m['events'] or 1; r = m['time_real'] / ev; t = m['time_thread'] / ev; tot += t
            print(f"  {m['label']:18s} events {m['events']:5d}  real {r:7.2f} ms  cpu {t:7.2f} ms")
    print(f"  {'sum of 7 modules':18s} cpu {tot:7.2f} ms per event")
