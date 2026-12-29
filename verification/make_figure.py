"""Figure 1: q68 vs photon energy, G4_Ar nuclear conversion. Usage: python3 verification/make_figure.py out.png"""
import os, sys, pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
need = [os.path.join(R, p) for p in ('data/G4-4c_extract/part0/Fig6_nuclear.csv', 'data/G4-4d/summary.csv', 'verification/recheck_output.csv')]
if not all(os.path.exists(p) for p in need):
    sys.exit('Input data not found. Download and extract the full Zenodo archive (DOI 10.5281/zenodo.25737413) and run from the archive root.')
f6 = pd.read_csv(os.path.join(R, 'data/G4-4c_extract/part0/Fig6_nuclear.csv')); ar = f6[f6.target == 'Ar'].sort_values('Eprime_MeV')
s = pd.read_csv(os.path.join(R, 'data/G4-4d/summary.csv'))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8})
fig, ax = plt.subplots(figsize=(6.4, 3.4))
m = (ar.Eprime_MeV > 5) & (ar.Eprime_MeV < 3e5)
ax.plot(ar.Eprime_MeV[m] + 1.022, ar.q68_MeV_c[m], '-', color='#888888', lw=2, label='Bernard (2018) Fig. 6, Ar, nuclear (digitised)')
def pts(part, ver, mk, col, lab):
    d = s[(s.part == part) & (s.version == ver)].sort_values('E_MeV'); ax.plot(d.E_MeV, d.q68_MeV_c, mk, color=col, ms=6, label=lab)
pts('B1', '10.7.4', 'o-', '#2a6fdb', '10.7.p04, direct sampling')
pts('A0', '11.5.0', 's-', '#d9534f', '11.5.0, direct sampling (11.2.2 agrees at the displayed precision)')
t = s[(s.part == 'A') & (s.material == 'G4_lAr') & (s.configuration == 'opt4')].sort_values('E_MeV')
ax.plot(t.E_MeV, t.q68_MeV_c, '^', color='#d9534f', mfc='white', ms=7, label='11.5.0, TestEm5 tracking, 1 mm G4_lAr (opt4)')
e = pd.read_csv(os.path.join(R, 'verification/recheck_output.csv')); e = e[e.set.str.startswith('G4-4e')]
op = e[e.variant == '11.2.1'].q68.iloc[0]; cut = e[e.variant == '11.5.0'].q68.iloc[0]
ax.plot([1e5], [op], 'D', color='#2a6fdb', mfc='white', ms=7, label='11.2.1 model source, 100 GeV (10,000 calls)')
ax.annotate('', xy=(1e5, cut), xytext=(1e5, op), arrowprops=dict(arrowstyle='<->', color='#444444', lw=0.8))
ax.text(1.25e5, 1.6, 'one-line z1\nbranch', fontsize=7, color='#444444')
ax.set_xscale('log'); ax.set_yscale('log'); ax.set_xlim(50, 3e5); ax.set_ylim(0.2, 15)
ax.set_xlabel('photon energy (MeV)'); ax.set_ylabel('q68 (MeV/c)')
for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
ax.grid(True, which='major', color='#e6e6e6', lw=0.6); ax.legend(frameon=False, fontsize=6.5, loc='upper left')
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=220)
