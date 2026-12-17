import csv,sys
from common import OUT
R=lambda n:list(csv.DictReader(open(OUT+n)))
h=R("H1.csv"); import collections
for s in("GUN1","GUN2"):
  for par in ("odd",):
    d=collections.OrderedDict()
    for r in h:
      if r["sample"]==s and r["events"]==par: d.setdefault((r["region"],r["dxy"],r["count"],r["tp_pt"],r["muons"]),[]).append(r)
    print(s,par,[r["object"] for r in next(iter(d.values()))])
    for k,v in d.items(): print(*k,"|",*[r["n"] for r in v])
for r in R("H2.csv"):
  if r["events"]=="odd" and (r["region"]=="all" or r["dxy"] in("0-50","all")): print(r["sample"],r["region"],r["dxy"],r["count"],r["tp_pt"],r["diff"],"N",r["muons"],"+",r["gained"],"-",r["lost"],"=",r["difference"],"+-",r["err"],r["err_by_event"])
for r in R("H3.csv"):
  if r["events"]=="odd" and r["tp_pt"]==">10" and (r["region"]=="all" or r["dxy"] in("0-50","all")): print(*list(r.values()))
for r in R("M1.csv"): print(*list(r.values()))
for r in R("M2.csv"): print(*list(r.values()))
