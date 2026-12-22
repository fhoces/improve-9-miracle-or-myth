# Improvement of "Miracle or Myth? Assessing the macroeconomic productivity gains from Artificial Intelligence"

Filippucci, Gal and Schief, OECD Artificial Intelligence Papers No. 29, November 2024. The authors published no code. This folder holds
Python code, written from the paper, for Table 2: AI adds 0.24 (scenario 1) and 0.62 (scenario 2) percentage points a year to US
total factor productivity growth. The full account is in [IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

## Scripts (run in order from this folder)

1. `python3 code/01_read_figures.py <paper.pdf>`: reads the bars of Figures 4 and 8 (`out/fig4.csv`, `out/fig8.csv`). These two files are made by the run and are not kept in the repository.
2. `python3 code/02_io_shares.py`: shares of the 43-sector model from the OECD table (`out/sectors.csv`, `out/omega.csv`) and a first gate.
3. `python3 code/03_exposure.py`: exposures of the 43 sectors from public data (`out/exposure43_tier2.csv`, `out/exposure43_variants.csv`).
4. `python3 code/04_table2.py`: Table 2 and the variants (`out/table2.csv`, `out/variants.csv`). The model is `code/model.py`.

Tests: `python3 test/test_model.py` (made-up economies only) and `python3 test/check_exposure.py` (the exposures a second time, by another route).
`python3 test/second_check.py` (added by a second agent after the build) shows what the model adds to a weighted sum, what each BLS year gives, and scenario 4
of Table 3. Its output is `out/second_check.txt`.

"Tier 2" is the default: exposures computed from public data. "Tier 1" uses the exposures as printed in Figure 4. "Tier 1, posted" uses the
OECD's posted file. Every check is in `out/checks.txt`. Every choice is in `out/choices.tsv`, fixed before the model was run (`out/FREEZE.txt` has its
hash; step 4 stops if the file has changed). Sources, dates and hashes of the inputs are in `inputs/SOURCES.tsv`. The inputs themselves are not in the repository: the top `README.md` says where to get each one.

`code/03_exposure.py`, `test/check_exposure.py` and `inputs/sector_map.tsv` come from this project's improvement of the authors' G7 paper
(https://github.com/fhoces/improve-10-oecd-g7-productivity). In step 3 only the yardstick changed: Figure 4 of this paper in place of the OECD's file.
