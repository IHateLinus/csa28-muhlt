"""Interface test (26 Dec 2026): legs_cfg.py of 2026-12-26-l1legs unchanged, with the table files of the remade muons taken from the package.
The 'as it was' muons keep the absolute paths. bad=unknown or bad=missing breaks muhltL3MuonsS on purpose, the job must stop before the first event."""
import sys
import FWCore.ParameterSet.Config as cms
bad = [a.split('=')[1] for a in sys.argv if a.startswith('bad=')]; sys.argv = [a for a in sys.argv if not a.startswith('bad=')]
exec(open('/home/users/yagil/csa28/exchange/muhlt/studies/menu/2026-12-26-l1legs/code/legs_cfg.py').read())
m = process.muhltL3MuonsS; print('tables before', m.tables.value(), m.type2Tables.value())
m.tables = 'Muhlt/PromptMuons/data/tables-scale0.95.txt'; m.type2Tables = 'Muhlt/PromptMuons/data/type2_tables.txt'
if bad == ['unknown']: m.oneMuonPerL1Typo = cms.bool(True)
if bad == ['missing']: del m.gapScale
