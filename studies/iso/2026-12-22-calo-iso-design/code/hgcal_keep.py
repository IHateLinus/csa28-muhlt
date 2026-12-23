# Endcap: R03/pT < 0.1 with and without today's HGCAL depth cut (sumSub / pT < 0.738, as muhltIso025), odd events, ana_b1.py definitions.
# His "track only for now, revisit calo later" (12:0x PT, relayed). NOT CHECKED.
import sys
exec(open(__file__.replace("hgcal_keep.py", "ana_b1.py")).read().split('print("# B1')[0])
for leg in ("IsoMu24", "IsoMu20"):
    R = [m for m in M if (leg, "endcap") in legs(m) and m["par"] == 1]
    s = [m for m in R if m["cls"] == "prompt"]; b = [m for m in R if m["cls"] in BKG]
    nn = sum(m["hgsub"] is None for m in R)
    a = lambda m: m["r03"] / m["pt"] < 0.1
    h = lambda m: a(m) and (m["hgsub"] if m["hgsub"] is not None else 0.) / m["pt"] < 0.738
    print("%s endcap: track only prompt %s fakes %s | with HGCAL < 0.738 prompt %s fakes %s | muons without HGCAL value %d" % (leg,
          cp(sum(map(a, s)), len(s)), cp(sum(map(a, b)), len(b)), cp(sum(map(h, s)), len(s)), cp(sum(map(h, b)), len(b)), nn))
    print("   prompt lost by the HGCAL cut: %d; fakes removed: %d" % (sum(a(m) and not h(m) for m in s), sum(a(m) and not h(m) for m in b)))
