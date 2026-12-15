# 14 Dec 2026: check that the new dump (charge = phCharge, new column hwCharge) equals the old dump (out/<tag>/earlier/charge0-dr0p02/)
# in every other column, row by row; old charge column all 0; new charge == (-1)^hwCharge; hwCharge in {0,1}.
# usage: python3 check_redump.py <dumpdir>:<tag> [...]
import sys, csv, collections
ok_all = True
for arg in sys.argv[1:]:
    d, tag = arg.split(':')
    for kind in ['tkmu', 'stubs', 'gen']:
        new = list(csv.reader(open('%s/%s_%s.csv' % (d, tag, kind))))
        old = list(csv.reader(open('%s/earlier/charge0-dr0p02/%s_%s.csv' % (d, tag, kind))))
        hn, ho = new[0], old[0]
        msg = []
        if kind == 'tkmu':
            assert hn[:-1] == ho and hn[-1] == 'hwCharge', (hn, ho)
            ic = ho.index('charge')
            same_rows = len(new) == len(old) and all(n[:ic] + n[ic + 1:-1] == o[:ic] + o[ic + 1:] for n, o in zip(new[1:], old[1:]))
            oldq = collections.Counter(o[ic] for o in old[1:])
            newq = collections.Counter(n[ic] for n in new[1:]); hwq = collections.Counter(n[-1] for n in new[1:])
            consistent = all(int(n[ic]) == (-1) ** int(n[-1]) for n in new[1:])
            msg = ['other columns identical %s' % same_rows, 'old charge values %s' % dict(oldq), 'new charge %s' % dict(newq),
                   'hwCharge %s' % dict(hwq), 'charge == (-1)^hwCharge %s' % consistent]
            ok = same_rows and consistent and set(oldq) == {'0'}
        else:
            ok = new == old
            msg = ['identical %s' % ok]
        ok_all &= ok
        print(tag, kind, 'rows new %d old %d' % (len(new) - 1, len(old) - 1), '; '.join(msg))
print('ALL OK' if ok_all else 'NOT OK')
