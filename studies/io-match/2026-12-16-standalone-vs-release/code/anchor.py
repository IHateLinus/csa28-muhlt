"""Reproduces the known counts before anything else. 2898 of 3720 and 618 of 649, MinBias 3306 candidates above 3 GeV and 951 above 5, 832 leftover above 5 of which 30 in the time window."""
from lib import *
for s, k, t in (('BsToMuMu', 2898, 3720), ('ZMM', 618, 649)):
    C = load(s); x = own(C); f = nearest(mu(C), x, x[:, 3] > 3)[1] < CONE; print(s, int(f.sum()), 'of', len(f)); assert (f.sum(), len(f)) == (k, t)
C = load('MinBias'); x = own(C); y = own(C, 'free'); r = (C['n'], int((x[:, 3] > 3).sum()), int((x[:, 3] > 5).sum()), int((y[:, 3] > 5).sum()), int(((y[:, 3] > 5) & tin(y[:, 5])).sum())); print('MinBias', r); assert r == (2750, 3306, 951, 832, 30)
print('ANCHOR ok')
