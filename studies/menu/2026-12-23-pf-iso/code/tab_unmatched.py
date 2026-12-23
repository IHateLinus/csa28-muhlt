# tab_unmatched.py (23 Dec 2026): joins unmatched.py rows with the flow rows (gen class, PF state) and r03_iso.py rows (isolated route).
import json, glob, os, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/../out"
def load():
    out = []
    for f in sorted(glob.glob(D + "/unm/*.json")):
        b = os.path.basename(f)[:-5]
        u = json.load(open(f))["rows"]; fl = json.load(open(D + "/r03/flow_%s_M.json" % b))["rows"]; r3 = json.load(open(D + "/r03/%s_M.json" % b))["rows"]
        assert len(u) == len(fl) == len(r3)
        for a, r, c in zip(u, fl, r3):
            assert abs(a["pt"] - r["pt"]) < 1e-4 and abs(a["pt"] - c["pt"]) < 1e-4
            gp = r["gen_prompt"] if r["gen_dr"] < 0.1 else None
            a.update(sample=b.split("_")[0], cls=("nomatch" if gp is None else ("prompt" if gp else "nonprompt")), pf=bool(r["pf_ref_ok"]),
                     isMuon=r["isMuon"] is True, iso_rel=c["iso_rel"], iso_our=c["iso_our"], sum_rel=c["sum_rel"])
            a["pf_rel"] = a["pf"] or a["iso_rel"]   # PF muon with release R03 filled (isMuon -> PF, inferred)
            out.append(a)
    return out
if __name__ == "__main__":
    rows = load()
    import collections
    pr = sorted(abs(a["dz_gen"]) for a in rows if a["cls"] == "prompt")
    print("prompt muons", len(pr), "|dz_gen| quantiles 50/90/99/max", [round(pr[int(q * (len(pr) - 1))], 4) for q in (0.5, 0.9, 0.99, 1.0)])
    zl = [abs(a["dz_gen"] - a["dz_lead"]) for a in rows]  # = |z_lead - z_gen|, per muon (event repeated)
    print("|z_lead - z_gen| < 0.1 cm for", sum(x < 0.1 for x in zl), "of", len(zl), "muons")
    import collections
    def kind(a):
        if a["gmu_dr"] < 0.1: return "gen muon (pT<3 or other)"
        if abs(a["dz_gen"]) > 0.1: return "pileup (|dz_gen|>0.1)"
        if a["gh_dr"] < 0.05: return "gen hadron %d" % abs(a["gh_id"])
        if a["ndup"] > 0: return "duplicate"
        return "unexplained"
    for lab, sel in (("all unmatched", lambda a: True), ("PF today", lambda a: a["pf"]), ("PF with release R03", lambda a: a["pf_rel"])):
        u = [a for a in rows if a["cls"] == "nomatch" and sel(a)]
        v = sorted(abs(a["dz_gen"]) for a in u)
        print(lab, len(u), dict(collections.Counter(kind(a) for a in u).most_common()), "median |dz_gen|", round(v[len(v) // 2], 2))
        print("   by sample", dict(collections.Counter(a["sample"] for a in u)), "pT<5:", sum(a["pt"] < 5 for a in u), "pT>=20:", sum(a["pt"] >= 20 for a in u))
