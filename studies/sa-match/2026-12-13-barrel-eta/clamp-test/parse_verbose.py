# clamp-test: summarize the verbose KMTF logs (verbose-clamped.log, verbose-released.log) per event and per seed:
# the seed's initial z and kSlope, the stubs of the chain (station, wheel, sector, z, kSlope), the propagated z and kSlope at the
# step where the chain stops, the rejection message printed just before a break, and the final chi2 lines of built tracks.
# For a break after "kSlope has saturated" (KMTFCore.cc:1108-1111, updateLUT) it also recomputes
# kSlopeNew = trackSlope - G8 * (z_stub - z_track) + G9 * (kSlope_stub - trackSlope) from the printed gains (fp: G6 G7 G8 G9 printed as
# "Gains (fp): a b c d" = GAIN_THETA[0..3]) and the printed numbers, to show which term crosses the 16-bit limit.
# usage: python3 parse_verbose.py <dir>   -> <dir>/verbose_summary.txt
import sys, os, re
D = sys.argv[1]
out = open(os.path.join(D, 'verbose_summary.txt'), 'w')
def P(s=''):
    print(s); out.write(s + '\n')
for v in ['clamped', 'released']:
    P('==== %s (%s)' % (v, 'CMSSW_20_1_0_pre5-ktheta' if v == 'clamped' else 'CMSSW_20_1_0_pre5 release'))
    lines = [l.rstrip('\n') for l in open(os.path.join(D, 'verbose-%s.log' % v))]
    evt = None; seed = None; stubs = []; prop = None; gains = None; last_reason = None
    for l in lines:
        m = re.search(r'Begin processing .* Event (\d+),', l)
        if m:
            evt = m.group(1); P('-- event %s' % evt); continue
        m = re.match(r'New Kalman fit staring at step=(\d+), phi=(-?\d+), phiB=(-?\d+), z=(-?\d+),kSlope =  (-?\d+), with curvature=(-?\d+)', l)
        if m:
            seed = m.groups(); stubs = []; prop = None; gains = None; last_reason = None
            P('  seed station %s: z %s kSlope %s K %s' % (seed[0], seed[3], seed[4], seed[5])); continue
        m = re.match(r'station=(\d+) phi=(-?\d+) .* sector=(-?\d+) wheel=(-?\d+) z= (-?\d+) kSlope = (-?\d+)', l)
        if m and seed is not None:
            stubs.append(m.groups()); P('    stub station %s sector %s wheel %s z %s kSlope %s' % (m.group(1), m.group(3), m.group(4), m.group(5), m.group(6))); continue
        m = re.match(r'propagated Coordinates step:(\d+)phi=(-?\d+)phiB=(-?\d+)K=(-?\d+), z=(-?\d+), kSlope=(-?\d+)', l)
        if m:
            prop = m.groups(); continue
        m = re.match(r'Gains \(fp\): (\S+) (\S+) (\S+) (\S+)', l)
        if m:
            gains = [float(x) for x in m.groups()]; continue
        m = re.match(r'Found match =(\d) index=(\d+)', l)
        if m:
            match_idx = int(m.group(2)); continue
        if re.search(r'saturated|low energy', l):
            last_reason = l.strip(); continue
        if l.startswith('updated Coordinates'):
            P('    update OK at %s' % l.split('updated Coordinates ')[1]); continue
        if l.startswith('[KMTF_VALIDDBG] Breaking'):
            st = re.search(r'step=(\d+) mask=(\d+)', l).groups()
            P('    BREAK at step %s mask %s, message before it: %s' % (st[0], st[1], last_reason or 'none (no-match, or phiB out of range at KMTFCore.cc:1091-1092 which prints nothing)'))
            if last_reason == 'kSlope has saturated' and prop and gains:
                # the stub used: the matched one among stubs with depth == step (index counts over all stubs of the chain)
                s = stubs[match_idx]
                zt, kt = int(prop[4]), int(prop[5]); zs, ks = int(s[4]), int(s[5])
                rz, rk = zs - zt, ks - kt
                knew = kt - gains[2] * rz + gains[3] * rk
                P('      check: track z %d kSlope %d, stub z %d kSlope %d -> residual z %d, residual kSlope %d;'
                  ' kSlopeNew ~ %d - %.3f*%d + %.3f*%d = %.0f (allowed -32768..32767)' % (zt, kt, zs, ks, rz, rk, kt, gains[2], rz, gains[3], rk, knew))
            continue
        m = re.search(r'\[KMTF_CHI2DBG\] final (\w+) chi=(\d+) chiErr=(\d+) pass=(\d)', l)
        if m:
            P('    track built, final %s chi2 %s cut %s pass %s' % m.groups()); continue
        m = re.match(r'Cleaned Tracks Prompt=(\d+) Displaced=(\d+)', l)
        if m:
            P('  event result: cleaned prompt %s displaced %s' % m.groups())
out.close()
