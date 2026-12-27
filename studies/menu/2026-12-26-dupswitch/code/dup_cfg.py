"""Full S7 menu, customiseMuhlt.py unpatched (ver=base) or patched, HM_MUHLTONEPERL1=<one> (26 Dec 2026). The rest is the master's pset_muset.py, variant S7, read only."""
import sys, importlib.util
W = '/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-dupswitch/code'
arg = {k: v for k, v in (a.split('=', 1) for a in sys.argv if a.startswith(('ver=', 'one=', 'dump=')))}; sys.argv = [a for a in sys.argv if not a.startswith(('ver=', 'one=', 'dump='))]
assert arg['ver'] in ('base', 'patched') and arg['one'] in ('unset', '0', '1'), arg
_sp = importlib.util.spec_from_file_location('customiseMuhlt', '%s/%s/customiseMuhlt.py' % (W, arg['ver'])); _m = importlib.util.module_from_spec(_sp); sys.modules['customiseMuhlt'] = _m; _sp.loader.exec_module(_m)
_s = open('/home/users/yagil/csa28/hltmenu/muon-settings-2026-12-26/pset_muset.py').read(); _a = '"S7": {}'; assert _s.count(_a) == 1
exec(_s if arg['one'] == 'unset' else _s.replace(_a, '"S7": {"HM_MUHLTONEPERL1": "%s"}' % arg['one']))
if 'dump' in arg: open(arg['dump'], 'w').write(process.dumpPython())
