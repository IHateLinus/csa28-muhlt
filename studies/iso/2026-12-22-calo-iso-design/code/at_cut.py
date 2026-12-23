# Prompt efficiency and background rejection on odd events for R03 / pT < cut (his 11:51 PT ".1 for both"), ana_b1.py definitions.
import sys
src = open(__file__.replace("at_cut.py", "ana_b1.py")).read(); CUT = float(sys.argv[2]); sys.argv = sys.argv[:2]
exec(src.split('print("# B1')[0])
for leg, region in itertools.product(("IsoMu24", "IsoMu20"), ("barrel", "endcap")):
    R = [m for m in M if (leg, region) in legs(m) and m["par"] == 1]
    s = [m for m in R if m["cls"] == "prompt"]; b = [m for m in R if m["cls"] in BKG]
    print("%s %s R03/pT < %g: prompt eff %s | background rejection %s | today's cut: %s | %s" % (leg, region, CUT,
          cp(sum(m["r03"] / m["pt"] < CUT for m in s), len(s)), cp(sum(m["r03"] / m["pt"] >= CUT for m in b), len(b)),
          cp(sum(bool(m["iso025"]) for m in s), len(s)), cp(sum(not m["iso025"] for m in b), len(b))))
