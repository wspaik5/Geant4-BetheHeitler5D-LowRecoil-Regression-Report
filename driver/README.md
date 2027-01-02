# driver/ — C++ direct-sampling driver (G4-4e)

Read-only copy of the C++ driver and run scripts used for the 10,000-call diagnostic runs in the report (Table 1). The files are byte-identical to `data/G4-4e/` in the Zenodo archive ([doi:10.5281/zenodo.25737413](https://doi.org/10.5281/zenodo.25737413)); only the folder layout is flattened here.

| File | Archive path | Purpose |
|---|---|---|
| `main.cc` | `E/src/main.cc` | driver: direct calls to `G4BetheHeitler5DModel::SampleSecondaries`, G4_Ar, 100 GeV, seed 46015 |
| `fresh.cc` | `E/src/fresh.cc` | same driver with the second seed (48015) |
| `stats.cc` | `E/src/stats.cc` | q68 and summary statistics from the event CSV |
| `prepare.sh` | `E/prepare.sh` | creates the diagnostic model variants (`-open`, `-cut`) and the diffs |
| `job.sh`, `jobfresh.sh` | `E/job.sh`, `E/jobfresh.sh` | build and run one version twice, compare outputs byte by byte |
| `run.sh`, `fresh.sh` | `E/run.sh`, `E/fresh.sh` | run all versions |
| `verify.py` | `E/verify.py` | recalculates q68 and the recoil diagnostic from the CSVs (no Geant4 needed) |
| `env.sh`, `packages.lock` | same | Geant4 library and dataset environment |

Build line (from `job.sh`): `g++ -O3 -DNDEBUG -std=c++17 main.cc G4BetheHeitler5DModel.cc -lG4processes ... -lCLHEP`.

The scripts use the archive layout (`E/...`) and are meant to be read here; to run them, download and extract the Zenodo archive. The Geant4 model sources per version and the event CSVs are in the archive only; the one-line diagnostic changes are in `summary/`.

Check: `sha256sum -c SHA256SUMS` in this folder. The hashes are the same as in `data/G4-4e/SHA256SUMS` of the archive.

Licence: the driver and scripts are under MIT (`LICENSE-MIT` in the repository root).
