# Negative control for the branch comparator, and the d0 content.
import sys, awkward as ak, uproot
sys.path.insert(0,"code")
import importlib.util
src=open("code/cmp_branches.py").read().split("for name,fa,fb in pairs:")[0]
exec(src)
for tag in ("smu100-02de6b58","mb-001505d3"):
    t=uproot.open(P13+f"v13-{tag}-n100_numEvent100.root")["probe/t"]
    for s in ("pt","nst","qual"):
        a=ak.to_list(t["l1tk_"+s].array()); b=ak.to_list(t["l1tkfix_"+s].array())
        st={'n':0,'nan':0}
        print(tag, s, "events where comparator says l1tk_ != l1tkfix_:", sum(not eq(x,y,st) for x,y in zip(a,b)), "/", len(a))
    for p in ("l1tk_","l1tkfix_"):
        d=ak.flatten(t[p+"d0"].array()); print(tag, p+"d0 nonzero:", int(ak.sum(d!=0)), "/", len(d))
