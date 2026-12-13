# gmt-dedup plots: shared labels and style.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
SD = '/home/users/yagil/csa28/exchange/muhlt/studies/sa-loss/2026-12-13-v3-dedup'
SAMPLES = [('singlemu', 'SingleMuPt10', 500, 'singlemu-500'), ('zmm', 'ZMM', 260, 'zmm-260'), ('ttbar', 'TTbar', 200, 'ttbar-200')]
COND = 'CMSSW_20_1_0_pre5, PU200, D128, gmtbypass variant r120bz (emtfRelsMin 120, barrel stub eta from z, omtfMinStubs 2)'
C1, C2, C3, GREY = '#257de0', '#f47230', '#00b894', '#666666'  # dataviz reference palette slots 1-3 (validated all-pairs)
TOLS = [(0.001, 'tolerance 0.001 rad'), (0.03, 'tolerance 0.03 rad')]
plt.rcParams.update({'font.size': 9, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
                     'grid.color': '#dddddd', 'grid.linewidth': 0.6, 'axes.axisbelow': True, 'savefig.dpi': 130})

def save(fig, name):
    fig.savefig(f'{SD}/plots/{name}.png', bbox_inches='tight'); fig.savefig(f'{SD}/plots/{name}.pdf', bbox_inches='tight')
