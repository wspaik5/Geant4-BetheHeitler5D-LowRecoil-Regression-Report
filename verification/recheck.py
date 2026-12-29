"""Independent recalculation from raw CSVs. Usage (from the archive root): python3 verification/recheck.py
Recomputes q = |k - p+ - p-| from the lepton momenta (k along +z for direct sampling, +x for TestEm5),
q68, theta+-*E mode (0.25 MeV rad bins from 0), median pair mass and recoil pT < 1 MeV/c, nuclear conversions only."""
import glob, os, subprocess, sys, tempfile, hashlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)

def stats(n, axis):
    E = n.E_MeV.iloc[0]
    sx, sy, sz = n.ep_px + n.em_px, n.ep_py + n.em_py, n.ep_pz + n.em_pz
    q = np.sqrt((E - sx)**2 + sy**2 + sz**2) if axis == 'x' else np.sqrt(sx**2 + sy**2 + (E - sz)**2)
    dot = n.ep_px*n.em_px + n.ep_py*n.em_py + n.ep_pz*n.em_pz
    nn = np.sqrt((n.ep_px**2 + n.ep_py**2 + n.ep_pz**2) * (n.em_px**2 + n.em_py**2 + n.em_pz**2))
    thE = np.arccos(np.clip(dot / nn, -1, 1)) * E
    h, b = np.histogram(thE, bins=np.arange(0, 50.25, 0.25))
    m = np.sqrt(np.maximum((n.ep_E + n.em_E)**2 - sx**2 - sy**2 - sz**2, 0))
    rpT = np.hypot(n.r_px, n.r_py) if axis == 'z' else np.hypot(n.r_py, n.r_pz)
    return dict(n=len(n), q68=np.percentile(q, 68), mode=b[np.argmax(h)] + 0.125, m50=np.median(m),
                rpT_lt1=int((rpT < 1).sum()) if n.r_px.notna().all() else None)

if not glob.glob(os.path.join(ROOT, 'data/G4-4e/E/results/*.csv.zst')) or not glob.glob(os.path.join(ROOT, 'data/G4-4d/results/A/*.csv')):
    sys.exit('Input data not found. Download and extract the full Zenodo archive (DOI 10.5281/zenodo.25737413), '
             'which contains the data/ directory, and run this script from the archive root. Existing outputs were not changed.')

out = []
with tempfile.TemporaryDirectory() as td:
    for z in sorted(glob.glob(os.path.join(ROOT, 'data/G4-4e/E/results/*.csv.zst'))):
        csv = os.path.join(td, 'x.csv'); subprocess.run([sys.executable, os.path.join(HERE, 'unzst.py'), z, csv], check=True)
        sha = hashlib.sha256(open(csv, 'rb').read()).hexdigest()
        ref = open(z.replace('.csv.zst', '.sha256')).read().split()[0]
        d = pd.read_csv(csv); s = stats(d[d.type == 'nuclear'], 'z')
        out.append(dict(set='G4-4e direct Ar 100 GeV', variant=os.path.basename(z)[:-8], sha_match=sha == ref, **s))
for f in sorted(glob.glob(os.path.join(ROOT, 'data/G4-4d/results/A/*.csv'))):
    d = pd.read_csv(f); s = stats(d[d.type == 'nuclear'], 'x')
    out.append(dict(set='G4-4d TestEm5', variant=os.path.basename(f)[:-4], sha_match=None, **s))
r = pd.DataFrame(out); r.to_csv(os.path.join(HERE, 'recheck_output.csv'), index=False)
pd.set_option('display.width', 200); print(r.to_string(index=False))
