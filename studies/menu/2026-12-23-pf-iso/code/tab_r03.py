# tab_r03.py (23 Dec 2026): joins r03_iso.py rows with the PF flow rows of the fresh agent's report
# (hltmenu/reviews/muon-pf-flow-2026-12-23, flow/<dir>_M.json, copied to out/r03/flow_<dir>_M.json; same file and muon order, pT checked)
# and counts, among muons failing isMuon today, how many would pass the isolated route with each R03 definition.
import json, glob, os, collections, sys
D = os.path.dirname(os.path.abspath(__file__)) + "/../out/r03"
cnt = collections.Counter(); lines = []
for f in sorted(glob.glob(D + "/*_M.json")):
    if os.path.basename(f).startswith("flow_"): continue
    b = os.path.basename(f)[:-7]
    mine = json.load(open(f))["rows"]; flow = json.load(open(D + "/flow_%s_M.json" % b))["rows"]
    assert len(mine) == len(flow), (b, len(mine), len(flow))
    for a, r in zip(mine, flow):
        assert abs(a["pt"] - r["pt"]) < 1e-4 and a["idx"] == r["idx"], (b, a, r)
        gp = r["gen_prompt"] if r["gen_dr"] < 0.1 else None
        cls = "nomatch" if gp is None else ("prompt" if gp else "nonprompt")
        lo = "pT<10" if a["pt"] < 10 else ("10-20" if a["pt"] < 20 else "20+")
        tight = r["isMuon"] is True
        state = "tight" if tight else ("looseonly" if r["isLoose"] is True else "neither")
        for k in ("all", state):
            for c in ("all", cls):
                key = (k, c)
                cnt[key + ("N",)] += 1; cnt[key + ("rel",)] += a["iso_rel"]; cnt[key + ("our",)] += a["iso_our"]
                cnt[key + ("pf",)] += bool(r["pf_ref_ok"])
                cnt[key + ("G",)] += bool(a["G"])
                cnt[key + ("relPF",)] += a["iso_rel"] and not r["pf_ref_ok"]
                cnt[key + ("ourPF",)] += a["iso_our"] and not r["pf_ref_ok"]
        if not tight: lines.append("%s %d %d pt %.2f eta %.2f %s %s G=%d rel %.2f our %.2f smallest %.2f iso_rel %d iso_our %d pf %d" % (b, a["event"], a["idx"], a["pt"], a["eta"], cls, state, a["G"], a["sum_rel"], a["sum_our"], a["smallest"], a["iso_rel"], a["iso_our"], bool(r["pf_ref_ok"])))
print("PF route state today | gen class | N | global | PF muon today | iso route, release R03 def | of which not PF today | iso route, our def | of which not PF today")
for s in ("all", "tight", "looseonly", "neither"):
    for c in ("all", "prompt", "nonprompt", "nomatch"):
        k = (s, c); print(s, "|", c, "|", cnt[k + ("N",)], "|", cnt[k + ("G",)], "|", cnt[k + ("pf",)], "|", cnt[k + ("rel",)], "|", cnt[k + ("relPF",)], "|", cnt[k + ("our",)], "|", cnt[k + ("ourPF",)])
open(D + "/../r03_nontight_muons.txt", "w").write("\n".join(lines) + "\n")
