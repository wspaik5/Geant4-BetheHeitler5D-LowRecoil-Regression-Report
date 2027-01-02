# G4BetheHeitler5DModel: Low-Recoil Suppression at 100 GeV in Geant4 11.2.2 and 11.5.0

**Minimal reproduction report · v1.0 · 2026-12-29**

- DOI: [10.5281/zenodo.25737413](https://doi.org/10.5281/zenodo.25737413) (full archive with event data)
- Author: Won Shik Paik (Independent Researcher, Auckland, New Zealand)
- Contact: wspaik5 [at] gmail.com
- Status: not confirmed by the Geant4 Collaboration.

## Summary

For nuclear conversion of unpolarised 100 GeV photons on G4_Ar, direct sampling of `G4BetheHeitler5DModel` gives a recoil-momentum 68 % containment value q68 = 0.35534 MeV/c with the 11.2.1 model source and q68 = 7.15680 MeV/c with 11.5.0, about 20 times larger. In the 11.2.2 and 11.5.0 samples, no nuclear conversion had a recoil transverse momentum below 1 MeV/c (0/9475 and 0/9501 events). Two one-line diagnostic changes to the `z1` lower-limit branch in `SampleSecondaries` switch this behaviour on and off.

| Model source (linked library) | Seed | N nuclear | q68 [MeV/c] | recoil pT < 1 MeV/c |
|---|---|---|---|---|
| 11.0.3 | 46015 | 9452 | 0.35534 | 8301 |
| 11.1.3 | 46015 | 9452 | 0.35534 | 8301 |
| 11.2.1 source ¹ | 46015 | 9452 | 0.35534 | 8301 |
| 11.2.1 source ¹ + z1 limit only (diagnostic) | 46015 | 9475 | 7.15680 | 0 |
| 11.2.2 | 46015 | 9475 | 7.15680 | 0 |
| 11.2.2, z1 condition only → −80 (diagnostic) | 46015 | 9452 | 0.35536 | 8301 |
| 11.5.0 | 46015 | 9475 | 7.15680 | 0 |
| 11.5.0, z1 condition only → −80 (diagnostic) | 46015 | 9458 | 0.35550 | 8302 |
| 11.5.0 | 48015 | 9501 | 7.14312 | 0 |
| 11.5.0, z1 condition only → −80 (diagnostic) | 48015 | 9461 | 0.35834 | 8258 |

¹ The official 11.2.1 model `.cc` compiled against the 11.2.2 library (headers identical by SHA256). This is not a full 11.2.1 installation.

The table uses 10,000 direct calls per run, with nuclear conversions only. Same-seed repeats gave byte-identical CSVs in 10/10 cases. Repeats are not added to the statistics.

- q68 is the 68th percentile of |k − p₊ − p₋|.
- Recoil pT is taken from the recorded recoil secondary. This count is an exploratory diagnostic.

Code location (11.5.0): [G4BetheHeitler5DModel.cc#L413](https://gitlab.cern.ch/geant4/geant4/-/blob/v11.5.0/source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc#L413).

The branch was introduced between 11.2.1 and 11.2.2. It is understood as part of the floating-point-exception protection recorded in the History entry emstand-V11-02-06 (2024-05-28). The value −80 is a diagnostic only and is not proposed as a fix.

Full details, the energy dependence (100 MeV–100 GeV, 10.7.p04 vs 11.2.2/11.5.0), the TestEm5 tracking results, the scope and the question to the developers are in the PDF.

## Contents of this repository

Reproduction requires the complete Zenodo archive, including the `data/` directory. This GitHub repository contains the report, the verification scripts, the summary files and a copy of the C++ driver only. Download and extract the full Zenodo archive before running the verification scripts.


- `Geant4_G4BetheHeitler5DModel_..._v1.0_2026-12-29.pdf`: the report
- `report.md`: the report text in Markdown
- `verification/`
  - `recheck.py`: independent recalculation from the raw CSVs
  - `recheck_output.csv`: output of `recheck.py`
  - `unzst.py`: .zst reader using the system libzstd
  - `make_figure.py`: Figure 1
  - `generate_report_pdf.py`: builds the PDF
- `summary/`: summary CSVs and the source diffs
-  `driver/`: C++ direct-sampling driver and run scripts (copies of `data/G4-4e`, with their own SHA256SUMS)
- `LICENSE-MIT`: licence for the scripts

The full archive on Zenodo also contains:

- `data/G4-4e`: the C++ direct-sampling driver, model sources per version, diffs, logs, compressed event CSVs and SHA256 lists.
- `data/G4-4d`: the multi-version and TestEm5 runs, with logs, summaries and the TestEm5 diff.
- `data/G4-4c_extract`: digitised values from Bernard (2018), Fig. 6.

For the 200,000-call direct-sampling runs (G4-4d), the archive contains the summaries, logs and per-run SHA256 values, but not the full event CSVs.

Requirements for the verification scripts: Python 3 with NumPy, pandas, matplotlib and ReportLab; the system library libzstd; DejaVu fonts (for the PDF).

To check the archive, run `sha256sum -c SHA256SUMS` and then `python3 verification/recheck.py` from the archive root.

## Notes

The runs were made in an independent computing environment with Geant4 C++ libraries from conda-forge.

This product includes software developed by Members of the Geant4 Collaboration (http://cern.ch/geant4).

The upstream Geant4 source files are © Copyright Holders of the Geant4 Collaboration and are subject to the Geant4 Software License (`data/G4-4e/LICENSE`). Report text and figures are under CC BY 4.0. The scripts written for this report are under MIT (`LICENSE-MIT`).

The checksum list of `data/G4-4e` was regenerated after an internal working note was removed. The per-run `.sha256` files are unchanged.


## References

1. D. Bernard, “A 5D, polarised, Bethe-Heitler event generator for γ → e⁺e⁻ conversion”, Nucl. Instrum. Meth. A 899 (2018) 85–93, arXiv:1802.08253.
2. Geant4 Collaboration, Physics Reference Manual, “Five-dimensional (5D) Bethe-Heitler gamma conversion to e⁺e⁻”, https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/electromagnetic/gamma_incident/gammaconversion/5DBHconv.html
3. Geant4 source code, tag v11.5.0: source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc and source/processes/electromagnetic/standard/History, https://gitlab.cern.ch/geant4/geant4
4. Geant4 example TestEm5, examples/extended/electromagnetic/TestEm5 (Geant4 11.5.0).
5. S. Agostinelli et al., “Geant4 — a simulation toolkit”, Nucl. Instrum. Meth. A 506 (2003) 250–303.
6. J. Allison et al., “Geant4 developments and applications”, IEEE Trans. Nucl. Sci. 53 (2006) 270–278.
7. J. Allison et al., “Recent developments in Geant4”, Nucl. Instrum. Meth. A 835 (2016) 186–225.
