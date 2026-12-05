# CKD Dual Transition — Analysis Code, Derived Results and Figures

Analysis code, derived results and figure sources for the manuscript:

**From metabolic risk relay to prolonged morbidity: a dual transition in chronic kidney disease burden across five Asian countries, 1990–2023 — a cross-developmental-stage analysis of GBD 2023**

Tingting Zhao, Li Gang, Lei Zhang, Luxin Kou, Jinquan Xu, Xin Wang, Xiaochen Feng, Peng Lian (corresponding author)

Submitted to *BMC Public Health* (2026).

## Overview

This repository contains all analysis code and derived outputs needed to reproduce the quantitative results, tables and figures of the manuscript. The study is a descriptive, ecological time-series analysis of publicly available aggregate estimates from the Global Burden of Disease Study 2023 (GBD 2023) for five Asian countries: China, India, Indonesia, Japan and Uzbekistan.

Two coupled transitions are analysed:

1. **Metabolic risk relay** — differential estimated annual percentage change (EAPC) and changing attributable DALY shares among three metabolic risks (high fasting plasma glucose, high systolic blood pressure, high body-mass index).
2. **Morbidity shift** — rising years lived with disability (YLD) share of DALYs and a prevalence–mortality decoupling index.

Complementary analyses: Joinpoint regression (BIC-selected breakpoints), an SDI lower-convex-hull frontier analysis, Das Gupta three-factor decomposition (exact six-permutation averaging), and Spearman rank correlations with exact permutation tests (n = 5).

## Repository contents

```
code/
  core_findings.py           Core trend extraction and EAPC computation
  pilot_analysis.py          Pilot metrics: EAPC, risk shares, YLD share, decoupling, cause structure
  advanced_analysis.py       Joinpoint, SDI frontier, Das Gupta decomposition (exact method)
  dasgupta_exact.py          Standalone exact six-permutation Das Gupta decomposition
  gen_figures_frontiers.py   Figures 1, 2, 4, 5 (SVG)
  gen_advanced_figures.py    Figures 3, 6, 7 (Joinpoint, frontier, decomposition; SVG)
  build_supplementary.py     Supplementary Tables S1–S3 from source data
results/
  pilot_result.json          EAPCs, shares, YLD/DALY structure, decoupling
  advanced_result.json       Joinpoint segments, frontier points, decomposition
  sdi_correlation_result.json Spearman rho and exact permutation p values (n = 5)
  dasgupta_exact_result.json Exact decomposition verification output
figures/
  svg/  figure1–figure7 (vector sources)
  png/  figure1–figure7 (200 dpi renders used in the manuscript)
```

## Data source

Raw estimates are NOT redistributed in this repository. They are publicly available from the Institute for Health Metrics and Evaluation (IHME):

- **GBD Results Tool**: https://ghdx.healthdata.org/gbd-results-tool
- Query settings: GBD 2023; cause = Chronic kidney disease (and its aetiological subcategories); measures = Deaths, DALYs, YLDs, YLLs, Prevalence, Incidence; metrics = Rate and Number; age = Age-standardized and 5-year age groups (20–24 to ≥95 years); sex = Both; locations = China, India, Indonesia, Japan, Uzbekistan; years = 1990–2023.
- Risk-attributable DALYs: risks = High fasting plasma glucose, High systolic blood pressure, High body-mass index.
- SDI values: GBD 2023 Socio-demographic Index by location.

Use of GBD data is subject to the IHME Free-of-Charge Non-commercial User Agreement.

## Requirements

- Python 3.9+
- Standard library only for the core analyses (`csv`, `math`, `json`, `itertools`)
- Optional: `pandas`/`openpyxl` for convenience data handling; `Pillow` for PNG export

No proprietary software or licensed libraries are required.

## Reproduction

1. Download the GBD 2023 estimates as CSV (query settings above) and place them in a local directory.
2. Adjust the data-root path constant at the top of each script to that directory.
3. Run in order:
   ```bash
   python code/core_findings.py        # core trends and EAPC
   python code/pilot_analysis.py       # pilot metrics -> results/pilot_result.json
   python code/advanced_analysis.py    # joinpoint/frontier/decomposition -> results/advanced_result.json
   python code/dasgupta_exact.py       # exact decomposition verification
   python code/gen_figures_frontiers.py
   python code/gen_advanced_figures.py
   python code/build_supplementary.py  # supplementary tables S1–S3
   ```
4. Derived JSON outputs are checked into `results/` so all manuscript numbers can be verified without re-running.

## Manuscript numbers

Every figure, table and in-text value in the manuscript can be traced to `results/*.json` (see the audit trail in the accompanying submission package). The decomposition uses the exact three-factor six-permutation method; component contributions sum to 100% of the net change by construction.

## License

Code is released under the MIT License (see `LICENSE`). Derived JSON results and figures are released under CC BY 4.0. GBD source data remain subject to IHME terms and are not redistributed here.

## Contact

Peng Lian (corresponding author) — 15542633414@163.com — ORCID: 0009-0007-9631-3392

## Citation

If you use this code or the derived results, please cite the manuscript (see `CITATION.cff`).
