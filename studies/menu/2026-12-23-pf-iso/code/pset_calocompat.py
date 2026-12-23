# pset_calocompat.py (23 Dec 2026): PLAN_calocompat.md section 4. pset_isotest.py (side M of study B, isolation filled with HM_MUHLTISO=1,
# keep all thread-made collections) plus MuhltGlobalFit V7 fillCaloCompatibility=True when HM_MUHLTCALO=1, and muhltL3Muons.type2=True when
# HM_TYPE2=1 (his 06:18 PT "I would keep it on as it is meant as a recovery pass.").
import os
exec(open("/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-23-pf-iso/code/pset_isotest.py").read())
if os.environ.get("HM_MUHLTCALO") == "1":
    process.muhltGlobalMuons.fillCaloCompatibility = cms.bool(True)
if os.environ.get("HM_TYPE2") == "1":
    process.muhltL3Muons.type2 = cms.bool(True)
print("pset_calocompat: fillCaloCompatibility", process.muhltGlobalMuons.fillCaloCompatibility.value() if hasattr(process.muhltGlobalMuons, "fillCaloCompatibility") else "absent",
      "type2", (process.muhltL3Muons.type2.value() if hasattr(process.muhltL3Muons, "type2") else "absent (module default)"), "fillIsolation", process.muhltGlobalMuons.fillIsolation.value())
