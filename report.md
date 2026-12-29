# G4BetheHeitler5DModel: Low-Recoil Suppression at 100 GeV in Geant4 11.2.2 and 11.5.0

Won Shik Paik, Independent Researcher, Auckland, New Zealand
Contact: wspaik5 [at] gmail.com
Record: Zenodo DOI 10.5281/zenodo.25737413 · GitHub https://github.com/wspaik5/Geant4-BetheHeitler5D-LowRecoil-Regression-Report

## Summary

For nuclear conversion of unpolarised 100 GeV photons on G4_Ar, direct sampling of G4BetheHeitler5DModel gives a recoil-momentum 68 % containment value q68 = 0.35534 MeV/c with the 11.2.1 model source, and q68 = 7.15680 MeV/c with 11.5.0 (about 20 times larger). In the 11.2.2 and 11.5.0 samples, no nuclear conversion had a recoil transverse momentum below 1 MeV/c (0/9475 and 0/9501 events). Two one-line diagnostic changes to the `z1` lower-limit branch in `SampleSecondaries` switch this behaviour on and off.

## Main result (G4_Ar, 100 GeV, unpolarised, direct sampling, nuclear conversions)

| Model source (linked library) | Seed | N nuclear | q68 [MeV/c] | recoil pT < 1 MeV/c |
|---|---|---|---|---|
| 11.0.3 | 46015 | 9452 | 0.35534 | 8301 |
| 11.1.3 | 46015 | 9452 | 0.35534 | 8301 |
| 11.2.1 source ¹ | 46015 | 9452 | 0.35534 | 8301 |
| 11.2.1 source ¹ + z1 limit only (diagnostic) | 46015 | 9475 | 7.15680 | 0 |
| 11.2.2 | 46015 | 9475 | 7.15680 | 0 |
| 11.2.2, z1 condition only changed to −80 (diagnostic) | 46015 | 9452 | 0.35536 | 8301 |
| 11.5.0 | 46015 | 9475 | 7.15680 | 0 |
| 11.5.0, z1 condition only changed to −80 (diagnostic) | 46015 | 9458 | 0.35550 | 8302 |
| 11.5.0 | 48015 | 9501 | 7.14312 | 0 |
| 11.5.0, z1 condition only changed to −80 (diagnostic) | 48015 | 9461 | 0.35834 | 8258 |

¹ The official 11.2.1 `G4BetheHeitler5DModel.cc` compiled against the 11.2.2 library (the model headers of the two versions are identical by SHA256). This is not a full 11.2.1 installation. All other rows use the official model source of the stated version with the conda-forge C++ library of the same version.

Definitions:
- q68: 68th percentile of |k − p₊ − p₋|, computed from the lepton momenta.
- recoil pT: transverse momentum of the recoil particle as directly recorded from the secondaries. This count is an exploratory post-hoc diagnostic.

The two quantities are reported separately.

Reproducibility: 10,000 calls per configuration, triplet conversions excluded. Each configuration was run twice with the same seed and the two output CSVs were byte-identical (SHA256 match in 10/10). Repeats are not added to the statistics. Seeds 46015 and 48015 are independent samples. All values were recomputed independently from the raw CSVs.

Reference: D. Bernard, NIM A 899 (2018) 85, arXiv:1802.08253, Fig. 6 (nuclear conversion on Ar; q68 ≈ 0.36 MeV/c at 100 GeV, digitised).

## Code location

`G4BetheHeitler5DModel::SampleSecondaries`, Geant4 11.5.0:
https://gitlab.cern.ch/geant4/geant4/-/blob/v11.5.0/source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc#L413

```cpp
395  const G4double expLowLim = -20.;
...
412  z1 = xl1 + (xu1 - xl1) * rndmv6[1];
413  if (z1 > expLowLim) {
       x0 = G4Exp(z1); dum0 = 1.0/(1.0 + x0); x1 = dum0*x0;
       cosTheta = -1.0 + 2.0*x1; sinTheta = 2*std::sqrt(x1*(1.0 - x1));
     } else {
       x0 = 0.0; dum0 = 1.0; cosTheta = -1.0; sinTheta = 0.0;
     }
...
504  const G4double Jacob0 = x0 * dum0 * dum0;
615  cross = Norme * Jacob0 * Jacob1 * Jacob2 * betheheitler * FormFactor * RecoilMass / sqrts;
```

In 11.2.1 this step was `x0 = G4Exp(xl1 + (xu1 - xl1)*rndmv6[1])` with no lower limit. The branch was introduced between 11.2.1 and 11.2.2. The `History` file of `source/processes/electromagnetic/standard` (entry 2024-05-28, emstand-V11-02-06) records argument checks for `G4Exp` in `SampleSecondaries` that were added to avoid floating-point exceptions with `-O3`. We understand the branch as part of this numerical-stability protection.

## Bidirectional diagnostic

- Adding only the z1 limit to the 11.2.1 source changes q68 from 0.35534 to 7.15680 MeV/c.
- Changing only the z1 condition in 11.2.2 from `z1 > expLowLim` to `z1 > -80` changes q68 from 7.15680 to 0.35536 MeV/c.

Only the z1 comparison was changed. The shared `expLowLim` constant and all other calculations were left unchanged. The value −80 is a diagnostic only. We do not propose it as a fix.

## Observations

When z1 ≤ −20, the branch sets x0 = 0, so Jacob0 = 0 and the trial point gets zero weight in the acceptance–rejection step. exp(−20) ≈ 2.1 × 10⁻⁹ is representable in double precision. The recoil transverse momentum is proportional to 2√x0 / (1 + x0), so small z1 corresponds to small recoil.

For electron pairs the sampled range is `xl1 = −16 − 2.95 ln(E_available / MeV)` (source lines 278–281, 381–386). This gives xl1 ≈ −29.6 at 100 MeV and ≈ −50.0 at 100 GeV. The sampled z1 range therefore already extends below −20 at 100 MeV. The observed distortion becomes increasingly pronounced as the photon energy increases.

Supporting runs, separate jobs on G4_Ar with 200,000 direct calls each (nuclear conversions; the archive contains the summaries, logs and per-run SHA256 values, but not the full event CSVs):
- 11.5.0 and 11.2.2: q68 = 0.497, 0.647, 1.88 and 7.18 MeV/c at 100 MeV, 1 GeV, 10 GeV and 100 GeV.
- 10.7.p04: q68 = 0.495, 0.389, 0.368 and 0.363 MeV/c at the same energies.

The same increase appears in tracking with the official TestEm5 example (pure C++, emstandard_opt4) on 0.9 mm G4_Si and 1 mm G4_lAr, with q68 = 6.33 and 7.21 MeV/c at 100 GeV. With emstandard_opt0 (BetheHeitlerLPM), q68 stays at 0.77–0.84 MeV/c over the same range.

## Scope

This report concerns the kinematic distribution of the final state after conversion: recoil momentum, pair opening angle and pair invariant mass. We do not claim any error in the total conversion cross-section or probability. We have not tested polarised photons, the μ⁺μ⁻ mode, other energies or materials beyond those listed, or the Geant4 versions between 11.2.2 and 11.5.0. This has not been confirmed by the Geant4 Collaboration.

## Question to the developers

Is the suppression of the low-recoil region at high photon energy an intended consequence of the z1 limit? Is there a way to keep the floating-point-exception protection while preserving the z1 ≤ −20 region of the sampling?

The minimal reproducer is available in the records above: a C++ direct-sampling driver, build and run scripts, the source diffs, summary CSVs, compressed event CSVs and SHA256 lists. We can provide anything else that helps.

## Supplementary table (same samples as the main table)

| Model source | Seed | θ₊₋·E mode [MeV·rad] ² | median pair mass [MeV/c²] |
|---|---|---|---|
| 11.0.3 / 11.1.3 / 11.2.1 source | 46015 | 2.125 | 2.165 |
| 11.2.1 source + z1 limit / 11.2.2 / 11.5.0 | 46015 | 9.375 | 8.943 |
| 11.2.2 and 11.5.0, z1 condition −80 | 46015 | 2.125 | 2.165 |
| 11.5.0 | 48015 | 8.875 | 8.503 |
| 11.5.0, z1 condition −80 | 48015 | 1.625 | 2.211 |

² Bins of 0.25 MeV·rad starting at zero; the bin centre is quoted. The Physics Reference Manual gives a most probable value of 1.6 MeV·rad for this model.

## Acknowledgment and licences

This product includes software developed by Members of the Geant4 Collaboration (http://cern.ch/geant4). Upstream Geant4 source files included in the archive are © Copyright Holders of the Geant4 Collaboration and subject to the Geant4 Software License. Report text and figures: CC BY 4.0. Scripts written for this report: MIT (see `LICENSE-MIT`).

## References

1. D. Bernard, “A 5D, polarised, Bethe-Heitler event generator for γ → e⁺e⁻ conversion”, Nucl. Instrum. Meth. A 899 (2018) 85–93, arXiv:1802.08253.
2. Geant4 Collaboration, Physics Reference Manual, “Five-dimensional (5D) Bethe-Heitler gamma conversion to e⁺e⁻”, https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/electromagnetic/gamma_incident/gammaconversion/5DBHconv.html
3. Geant4 source code, tag v11.5.0: source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc and source/processes/electromagnetic/standard/History, https://gitlab.cern.ch/geant4/geant4
4. Geant4 example TestEm5, examples/extended/electromagnetic/TestEm5 (Geant4 11.5.0).
5. S. Agostinelli et al., “Geant4 — a simulation toolkit”, Nucl. Instrum. Meth. A 506 (2003) 250–303.
6. J. Allison et al., “Geant4 developments and applications”, IEEE Trans. Nucl. Sci. 53 (2006) 270–278.
7. J. Allison et al., “Recent developments in Geant4”, Nucl. Instrum. Meth. A 835 (2016) 186–225.
