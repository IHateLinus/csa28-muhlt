# muhlt 27 Dec 2026. "ours" = our menu with all our switches: the master's pset_allon.py (allA) plus HM_MUHLTONEPERL1=1 (his 26 Dec 17:12 decision).
# The master's file is executed as it is, one text replacement adds the switch, and the job stops if the text is not found once.
_f = "/home/users/yagil/csa28/hltmenu/integration-2026-12-26/pset_allon.py"
_t = open(_f).read(); _a = '"HM_PUPPIOURS": "1"}'
if _t.count(_a) != 1: raise RuntimeError("pset_ours: anchor found %d times" % _t.count(_a))
exec(compile(_t.replace(_a, '"HM_PUPPIOURS": "1", "HM_MUHLTONEPERL1": "1"}'), _f, "exec"))
if not process.muhltL3Muons.oneMuonPerL1.value(): raise RuntimeError("pset_ours: oneMuonPerL1 is off")
