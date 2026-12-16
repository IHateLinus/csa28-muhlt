"""prints the modules of the chain up to L2 (no event is run)"""
import sys; sys.argv=['x','l2_cfg.py','inputFiles=file:a.root']
exec(open(__file__.replace('config_list','l2_cfg')).read()); print(*labels,sep='\n')
