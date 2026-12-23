"""Real time per event of named modules from the TimeReport Module Summary of cmsRun logs, averaged over the jobs weighted by events.
usage: python3 timereport.py <module,module,...> <job.log ...>"""
import sys, re
mods = sys.argv[1].split(','); tot = {m: 0. for m in mods}; nev = 0; loop = 0.
for f in sys.argv[2:]:
    L = open(f).read().splitlines()
    m = re.search(r'TrigReport Events total = (\d+)', '\n'.join(L)); n = int(m.group(1))
    i = next(k for k, l in enumerate(L) if 'TimeReport ---------- Module Summary' in l)
    for l in L[i + 2:]:
        if not l.startswith('TimeReport') or '----------' in l: break
        w = l.split()
        if len(w) >= 5 and w[-1] in mods: tot[w[-1]] += float(w[1]) * n
    loop += float(next(l for l in L if 'event loop Real/event' in l).split()[-1]) * n
    nev += n
print(f'events {nev}, jobs {len(sys.argv) - 2}, event loop real {loop / nev * 1e3:.0f} ms/event')
for m in mods: print(f'{m:35s} {tot[m] / nev * 1e3:8.2f} ms/event (real)')
