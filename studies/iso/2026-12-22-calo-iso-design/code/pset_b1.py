# B1 calorimeter isolation, step 2 (PLAN_B1_v3.md), 23 Dec 2026. Side M with today's settings: pset_isotest.py (study B side M, fillIsolation
# with HM_MUHLTISO=1, our vertex with HM_VTX=add, keep-all of the thread-made collections), plus what the plan reads offline:
# PF's ECAL and HCAL clusters and rho (B1 sums), the L1 seed bits and the L1 tracker muons (the "reached the isolation step" definition).
exec(open("/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso/code/pset_isotest.py").read())
for k in ("hltParticleFlowClusterECAL", "hltParticleFlowClusterHCAL", "hltFixedGridRhoFastjetAll", "l1tGTAlgoBlockProducer", "l1tTkMuonsGmt"):
    process.cmpOut.outputCommands.append("keep *_%s_*_*" % k)
for _l in ("hltParticleFlowClusterECAL", "hltParticleFlowClusterHCAL", "hltFixedGridRhoFastjetAll", "l1tGTAlgoBlockProducer"):
    assert hasattr(process, _l), _l
print("muhlt B1: extra keeps added")
