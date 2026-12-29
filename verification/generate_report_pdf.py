"""Builds the report PDF. Usage (from archive root): python3 verification/generate_report_pdf.py OUT.pdf"""
import os, sys, subprocess, pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, Preformatted, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1]
DOI = '10.5281/zenodo.25737413'; GH = 'https://github.com/wspaik5/Geant4-BetheHeitler5D-LowRecoil-Regression-Report'
for n, p in [('DejaVu', 'DejaVuSans.ttf'), ('DejaVu-Bold', 'DejaVuSans-Bold.ttf'), ('DejaVu-Italic', 'DejaVuSans-Oblique.ttf'),
             ('DejaVu-BoldItalic', 'DejaVuSans-BoldOblique.ttf'), ('DejaVuMono', 'DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(n, '/usr/share/fonts/truetype/dejavu/' + p))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#777777'); LT = HexColor('#dddddd'); WHITE = HexColor('#ffffff')
S = lambda **k: ParagraphStyle('x', **k)
sT = S(fontName='DejaVu-Bold', fontSize=15, leading=19, textColor=BLUE, alignment=TA_CENTER, spaceAfter=3*mm)
sA = S(fontName='DejaVu', fontSize=9, leading=12, textColor=GREY, alignment=TA_CENTER, spaceAfter=5*mm)
sH = S(fontName='DejaVu-Bold', fontSize=11.5, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sB = S(fontName='DejaVu', fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBu = S(fontName='DejaVu', fontSize=9, leading=12, leftIndent=5*mm, firstLineIndent=-3*mm, spaceAfter=1.2*mm)
sBox = S(fontName='DejaVu', fontSize=9, leading=12, backColor=HexColor('#fff8e1'), borderPadding=4, spaceBefore=1*mm, spaceAfter=4*mm, alignment=TA_JUSTIFY)
sN = S(fontName='DejaVu', fontSize=8.5, leading=11, backColor=HexColor('#eef3f8'), borderPadding=4, spaceAfter=4*mm)
sC = S(fontName='DejaVu-Italic', fontSize=8, leading=10, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sTH = S(fontName='DejaVu-Bold', fontSize=7.5, leading=9.5, textColor=WHITE, alignment=TA_CENTER)
sTD = S(fontName='DejaVu', fontSize=7.5, leading=9.5, alignment=TA_CENTER)
sTL = S(fontName='DejaVu', fontSize=7.5, leading=9.5, alignment=TA_LEFT)
sCode = S(fontName='DejaVuMono', fontSize=7, leading=9, backColor=HexColor('#f4f4f4'), borderPadding=4, spaceAfter=3*mm)
P = lambda t, s=sB: Paragraph(t, s)
def table(h, rows, w):
    t = Table([[P(x, sTH) for x in h]] + [[P(str(c), sTL if i == 0 else sTD) for i, c in enumerate(r)] for r in rows], colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('GRID', (0, 0), (-1, -1), 0.4, LT), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]), ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t
e = pd.read_csv(os.path.join(R, 'verification/recheck_output.csv')).set_index('variant')
def row(label, v, seed):
    r = e.loc[v]; return [label, seed, int(r.n), f'{r.q68:.5f}', int(r.rpT_lt1)]
MAIN = [row('11.0.3', '11.0.3', 46015), row('11.1.3', '11.1.3', 46015), row('11.2.1 source ¹', '11.2.1', 46015),
        row('11.2.1 source ¹ + z1 limit only (diagnostic)', '11.2.1-cut', 46015), row('11.2.2', '11.2.2', 46015),
        row('11.2.2, z1 condition only → −80 (diagnostic)', '11.2.2-open', 46015), row('11.5.0', '11.5.0', 46015),
        row('11.5.0, z1 condition only → −80 (diagnostic)', '11.5.0-open', 46015), row('11.5.0', '11.5.0-fresh', 48015),
        row('11.5.0, z1 condition only → −80 (diagnostic)', '11.5.0-open-fresh', 48015)]
SUP = [[l, s, f'{e.loc[v]['mode']:.3f}', f'{e.loc[v].m50:.3f}'] for l, v, s in
       [('11.2.1 source', '11.2.1', 46015), ('11.2.2', '11.2.2', 46015), ('11.5.0', '11.5.0', 46015),
        ('11.5.0, z1 condition → −80', '11.5.0-open', 46015), ('11.5.0', '11.5.0-fresh', 48015), ('11.5.0, z1 condition → −80', '11.5.0-open-fresh', 48015)]]
t5 = e[e.set == 'G4-4d TestEm5']
def te(mat, opt): return ', '.join(f'{t5.loc[f"{mat}-{E}-{opt}"].q68:.2f}' for E in (100, 1000, 10000, 100000))
fig = '/tmp/_fig1.png'; subprocess.run([sys.executable, os.path.join(R, 'verification/make_figure.py'), fig], check=True)
st = []
st += [P('G4BetheHeitler5DModel: Low-Recoil Suppression at 100 GeV in Geant4 11.2.2 and 11.5.0', sT),
       P('Minimal Reproduction Report · v1.0 · 2026-12-29', S(fontName='DejaVu', fontSize=10.5, leading=13, textColor=BLUE, alignment=TA_CENTER, spaceAfter=2*mm)),
       P(f'Won Shik Paik · Independent Researcher, Auckland, New Zealand · Contact: wspaik5 [at] gmail.com<br/>DOI: {DOI} · {GH}', sA)]
st += [P('Summary', sH), P(
    'For nuclear conversion of unpolarised 100 GeV photons on G4_Ar, direct sampling of <i>G4BetheHeitler5DModel</i> gives a recoil-momentum '
    '68 % containment value q<sub>68</sub> = 0.35534 MeV/c with the 11.2.1 model source and q<sub>68</sub> = 7.15680 MeV/c with 11.5.0, about 20 times larger. '
    'In the 11.2.2 and 11.5.0 samples, no nuclear conversion had a recoil transverse momentum below 1 MeV/c (0/9475 and 0/9501 events). '
    'Two one-line diagnostic changes to the z1 lower-limit branch in <i>SampleSecondaries</i> switch this behaviour on and off. '
    'This has not been confirmed by the Geant4 Collaboration.', sBox)]
st += [P('<b>Notation.</b> k, p<sub>+</sub>, p<sub>−</sub>: photon, positron, electron momenta · '
         'q = |k − p<sub>+</sub> − p<sub>−</sub>|: momentum transferred to the target · q<sub>68</sub>: 68th percentile of q · '
         'recoil p<sub>T</sub>: transverse momentum of the recoil particle as recorded from the secondaries · '
         'θ<sub>+−</sub>·E: pair opening angle times photon energy (MeV·rad) · z1: sampled variable with x0 = exp(z1) in <i>SampleSecondaries</i> · '
         'opt4 / opt0: G4EmStandardPhysics_option4 (5D model) / standard EM (BetheHeitlerLPM).', sN)]
st += [P('1. Main result', sH), P('G4_Ar, 100 GeV, unpolarised, photon along +z, direct calls to <i>SampleSecondaries</i> (no tracking), 10,000 calls per run, nuclear conversions only.'),
       table(['Model source (linked library)', 'Seed', 'N nuclear', 'q<sub>68</sub> [MeV/c]', 'recoil p<sub>T</sub> < 1 MeV/c'], MAIN, [68*mm, 16*mm, 20*mm, 28*mm, 32*mm]),
       P('¹ Official 11.2.1 <i>G4BetheHeitler5DModel.cc</i> compiled against the 11.2.2 library (model headers identical by SHA256); not a full 11.2.1 installation. '
         'All other rows: official model source of the stated version with the conda-forge C++ library of the same version. '
         'Each configuration was run twice with the same seed; the output CSVs were byte-identical in 10/10 cases and repeats are not added to the statistics. '
         'Seeds 46015 and 48015 are independent samples. All values were recomputed from the raw CSVs (verification/recheck.py). '
         'Reference [1], Fig. 6 (Ar, nuclear): q<sub>68</sub> ≈ 0.36 MeV/c at 100 GeV.', sC)]
st += [KeepTogether([Image(fig, width=165*mm, height=165*mm*3.4/6.4),
       P('Figure 1. q<sub>68</sub> of nuclear conversion versus photon energy. Lines: digitised reference and direct sampling (200,000 calls per point). '
         'Triangles: tracking in the official TestEm5 example. The arrow marks the bidirectional diagnostic at 100 GeV.', sC)])]
st += [P('2. Code location', sH), P(f'<i>G4BetheHeitler5DModel::SampleSecondaries</i>, Geant4 11.5.0 [3] (gitlab.cern.ch/geant4/geant4, tag v11.5.0, '
       'source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc, line 413):'),
       Preformatted('395  const G4double expLowLim = -20.;\n...\n412  z1 = xl1 + (xu1 - xl1) * rndmv6[1];\n413  if (z1 > expLowLim) {\n'
                    '       x0 = G4Exp(z1); dum0 = 1.0/(1.0 + x0); x1 = dum0*x0;\n       cosTheta = -1.0 + 2.0*x1; sinTheta = 2*std::sqrt(x1*(1.0 - x1));\n'
                    '     } else {\n       x0 = 0.0; dum0 = 1.0; cosTheta = -1.0; sinTheta = 0.0;\n     }\n...\n504  const G4double Jacob0 = x0 * dum0 * dum0;\n'
                    '615  cross = Norme * Jacob0 * Jacob1 * Jacob2 * betheheitler * FormFactor * RecoilMass / sqrts;', sCode),
       P('In 11.2.1 this step was <font name="DejaVuMono">x0 = G4Exp(xl1 + (xu1 - xl1)*rndmv6[1])</font> with no lower limit; the branch was introduced between 11.2.1 and 11.2.2. '
         'The History file of source/processes/electromagnetic/standard (entry 2024-05-28, emstand-V11-02-06) records argument checks for G4Exp in SampleSecondaries, '
         'added to avoid floating-point exceptions with -O3. We understand the branch as part of this numerical-stability protection.')]
st += [P('3. Bidirectional diagnostic', sH),
       P('• Adding only the z1 limit to the 11.2.1 source changes q<sub>68</sub> from 0.35534 to 7.15680 MeV/c.', sBu),
       P('• Changing only the z1 condition in 11.2.2 from <font name="DejaVuMono">z1 &gt; expLowLim</font> to <font name="DejaVuMono">z1 &gt; -80</font> changes q<sub>68</sub> from 7.15680 to 0.35536 MeV/c.', sBu),
       P('Only the z1 comparison was changed. The shared expLowLim constant and all other calculations were left unchanged. The value −80 is a diagnostic only and is not proposed as a fix.')]
st += [P('4. Observations', sH),
       P('When z1 ≤ −20 the branch sets x0 = 0, so Jacob0 = 0 and the trial point has zero weight in the acceptance–rejection step; exp(−20) ≈ 2.1 × 10<super>−9</super> is representable in double precision. '
         'The recoil transverse momentum scales as 2√x0 / (1 + x0), so small z1 corresponds to small recoil. '
         'For electron pairs the sampled range starts at xl1 = −16 − 2.95 ln(E<sub>available</sub>/MeV) (source lines 278–281, 381–386), i.e. about −29.6 at 100 MeV and −50.0 at 100 GeV. '
         'The sampled z1 range therefore already extends below −20 at 100 MeV; the observed distortion becomes increasingly pronounced as the photon energy increases.'),
       P('Supporting runs (G4_Ar, direct sampling, 200,000 calls, nuclear): 11.5.0 and 11.2.2 give q<sub>68</sub> = 0.497, 0.647, 1.88, 7.18 MeV/c at 100 MeV, 1, 10, 100 GeV; '
         '10.7.p04 gives 0.495, 0.389, 0.368, 0.363 MeV/c (summaries, logs and per-run SHA256 values are archived; the full event CSVs of these runs are not).  Tracking with the official TestEm5 example [4] (pure C++, serial, changes in main only) at the same energies:'),
       table(['Target', 'opt4 (5D) q<sub>68</sub> [MeV/c]', 'opt0 (LPM) q<sub>68</sub> [MeV/c]'],
             [['G4_Si 0.9 mm', te('G4_Si', 'opt4'), te('G4_Si', 'opt0')], ['G4_lAr 1 mm', te('G4_lAr', 'opt4'), te('G4_lAr', 'opt0')]], [40*mm, 62*mm, 62*mm]),
       P('About 2,000–2,400 nuclear conversions per point. At 100 GeV with opt4, recoil p<sub>T</sub> < 1 MeV/c was observed in 0/2188 (Si) and 0/2173 (lAr) conversions.', sC)]
st += [P('5. Scope', sH), P(
    'This report concerns the kinematic distribution of the final state after conversion (recoil momentum, pair opening angle, pair invariant mass). '
    'No error in the total conversion cross-section or probability is claimed. Not tested: polarised photons, the μ<super>+</super>μ<super>−</super> mode, '
    'energies and materials other than those listed, and Geant4 versions between 11.2.2 and 11.5.0. The recoil p<sub>T</sub> count is an exploratory post-hoc diagnostic.')]
st += [P('6. Question to the developers', sH), P(
    'Is the suppression of the low-recoil region at high photon energy an intended consequence of the z1 limit? '
    'Is there a way to keep the floating-point-exception protection while preserving the z1 ≤ −20 region of the sampling?')]
st += [P('Supplementary table', sH), table(['Model source', 'Seed', 'θ<sub>+−</sub>·E mode [MeV·rad] ²', 'median pair mass [MeV/c²]'], SUP, [62*mm, 18*mm, 42*mm, 42*mm]),
       P('Same samples as Section 1. ² Bins of 0.25 MeV·rad from zero; bin centre quoted. The Geant4 Physics Reference Manual [2] gives a most probable value of 1.6 MeV·rad for this model.', sC)]
st += [P('Data and reproduction', sH), P(
    f'The archive (Zenodo DOI {DOI}; GitHub repository above) contains: the C++ direct-sampling driver, build and run scripts and source diffs (data/G4-4e); '
    'the multi-version and TestEm5 runs with their logs, summaries and TestEm5 diff (data/G4-4d); the digitised reference values (data/G4-4c_extract); '
    'compressed event CSVs with SHA256 lists; and the independent recalculation, figure and PDF scripts (verification/). '
    'Geant4 references: [5–7]. This product includes software developed by Members of the Geant4 Collaboration (http://cern.ch/geant4). ' 
    'Runs were made in an independent computing environment with Geant4 libraries from conda-forge. Upstream Geant4 source files are © the Geant4 Collaboration and subject to the Geant4 Software License (included). '
    'Report text and figures: CC BY 4.0; scripts written for this report: MIT (LICENSE-MIT).')]
st += [P('References', sH)] + [P(f'[{i+1}] ' + r, S(fontName='DejaVu', fontSize=7.5, leading=9.5, leftIndent=6*mm, firstLineIndent=-6*mm, spaceAfter=0.8*mm)) for i, r in enumerate(['D. Bernard, “A 5D, polarised, Bethe-Heitler event generator for γ → e<super>+</super>e<super>−</super> conversion”, Nucl. Instrum. Meth. A 899 (2018) 85–93, arXiv:1802.08253.', 'Geant4 Collaboration, Physics Reference Manual, “Five-dimensional (5D) Bethe-Heitler gamma conversion to e<super>+</super>e<super>−</super>”, https://geant4.web.cern.ch/documentation/dev/prm_html/PhysicsReferenceManual/electromagnetic/gamma_incident/gammaconversion/5DBHconv.html', 'Geant4 source code, tag v11.5.0: source/processes/electromagnetic/standard/src/G4BetheHeitler5DModel.cc and source/processes/electromagnetic/standard/History, https://gitlab.cern.ch/geant4/geant4', 'Geant4 example TestEm5, examples/extended/electromagnetic/TestEm5 (Geant4 11.5.0).', 'S. Agostinelli et al., “Geant4 — a simulation toolkit”, Nucl. Instrum. Meth. A 506 (2003) 250–303.', 'J. Allison et al., “Geant4 developments and applications”, IEEE Trans. Nucl. Sci. 53 (2006) 270–278.', 'J. Allison et al., “Recent developments in Geant4”, Nucl. Instrum. Meth. A 835 (2016) 186–225.'])]
def foot(c, d):
    c.saveState(); c.setFont('DejaVu-Italic', 7); c.setFillColor(GREY)
    c.drawCentredString(A4[0]/2, 10*mm, f'G4BetheHeitler5DModel low-recoil suppression · minimal reproduction report v1.0 · DOI {DOI} · page {d.page}'); c.restoreState()
SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=14*mm, bottomMargin=16*mm,
                  title='G4BetheHeitler5DModel: Low-Recoil Suppression at 100 GeV in Geant4 11.2.2 and 11.5.0', author='Won Shik Paik').build(st, onFirstPage=foot, onLaterPages=foot)
print('written', OUT)
