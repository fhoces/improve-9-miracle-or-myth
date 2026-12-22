# Improvement of "Miracle or Myth? Assessing the macroeconomic productivity gains from Artificial Intelligence" (Filippucci, Gal and Schief)

OECD Artificial Intelligence Papers No. 29, November 2024.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors published no
code. The code here, written from the paper by the census project, runs the chain behind Table 2 (AI adds 0.24 and 0.62 percentage points
a year to US total factor productivity growth): from public task ratings, employment counts and an input-output table to a model of 43
linked sectors. It gives 0.235 and 0.608 with the default annual rate, 0.237 and 0.625 when the ten-year gain is divided by 10. The
project lead ruled on 22 December 2026 that the study scores 7 of 7: the 30 percent gain, the adoption rates and the elasticities are taken
as printed, and the data come from public raw files. Everything is in `improved/`. The repository holds none of the authors' materials:
no paper, no file of the OECD and no file of values read off their figures.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/b524a072-en (OECD Artificial Intelligence Papers No. 29). Step 1 reads two figures from its PDF,
  which is the argument of that step. The authors published no code.
- **The OECD's results file** "AI total factor productivity gains across sectors (US calibration)", used as a yardstick: on the topic page
  https://www.oecd.org/en/topics/policy-issues/productivity-and-long-term-growth/understanding-macro-effects-of-ai.html. It refuses scripts, so
  download it in a browser and save it as `improved/inputs/SectoralProductivityGains_website.xlsx`. Steps 1 and 4 stop without it.
- **OECD input-output tables, 2025 edition** (public): https://www.oecd.org/en/data/datasets/input-output-tables.html. Save United States 2019,
  total flows, as `improved/inputs/USA2019ttl.csv`.
- **Task ratings of Eloundou and others** (public): https://github.com/openai/GPTs-are-GPTs, file `data/full_labelset.tsv`, saved as
  `improved/inputs/eloundou/full_labelset.tsv`.
- **BLS employment by industry and occupation** (public), May 2019, 2021, 2022 and 2023, national by 3-digit industry:
  https://www.bls.gov/oes/special-requests/oesm21in4.zip and the same name with oesm19, oesm22 and oesm23. The BLS refuses scripts, so use a
  browser. Save each workbook as `improved/inputs/oews/nat3d_M<year>_dl.xlsx`.
- **Census industry concordances** (public): https://www.census.gov/naics/concordances/ files `2017_NAICS_to_ISIC_4.xlsx` and
  `2022_to_2017_NAICS.xlsx`, saved in `improved/inputs/census/`.

Addresses, dates and checksums are in `improved/inputs/SOURCES.tsv`. Our own map of sectors, `improved/inputs/sector_map.tsv`, is included.

## Running

Python 3 with numpy, scipy, pandas, openpyxl and PyMuPDF. From `improved/`, with the files above in `inputs/`:

    python3 code/01_read_figures.py paper.pdf   # bars of Figures 4 and 8 (made here, not kept)
    python3 code/02_io_shares.py                # shares of the 43 sectors
    python3 code/03_exposure.py                 # exposures from public data
    python3 code/04_table2.py                   # Table 2 and the variants
    python3 test/test_model.py                  # the model on made-up economies
    python3 test/check_exposure.py              # the exposures a second time, by another route
    python3 test/second_check.py                # what the model adds, each BLS year, scenario 4 of Table 3

A few minutes. The outputs are written to `improved/out/`. A script that lacks one of the files above stops and says which.
