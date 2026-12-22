# Improvement report: Miracle or Myth? Assessing the macroeconomic productivity gains from Artificial Intelligence

| | |
|---|---|
| Study | Miracle or Myth? Assessing the macroeconomic productivity gains from Artificial Intelligence |
| Authors | Francesco Filippucci, Peter Gal and Matthias Schief, 2024 |
| Version used | OECD Artificial Intelligence Papers No. 29, November 2024, https://doi.org/10.1787/b524a072-en |
| Census score before | 4 of 7: the OECD posts the data of Figure 8, code not published. The headline, Table 2, stood at 3: method described in detail, no code and no result file |
| Census score after | 7 of 7. The project lead ruled on 22 December 2026 that assumptions of a study may be taken as printed when its data come from public raw files. Code written by the census project starts from public raw data and gives both values of Table 2 within 4 percent; marks "our code; the 30 percent gain, adoption rates and elasticities as printed". Without that ruling it would be 6 of 7 (section 4) |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6, under the census project's improvement protocol, from a plan by Claude Fable 5.2. A second Claude Opus 5.6 agent checked it the same day |
| Cost | 4.27 dollars at API list prices: 2.26 for the code and its checks and 2.01 for the second check |

## 1. Summary
The paper projects how much AI adds to US total factor productivity growth over ten years, and its authors published no code.
This work adds Python code for the whole chain behind Table 2, from public task ratings to a model of 43 linked sectors. It
gives 0.235 and 0.608 percentage points a year, against 0.24 and 0.62 printed. Both are about 2 percent low and neither equals the
printed value when rounded. The match moves the study from 4 to 7 of 7 (its headline, Table 2, from 3 to 7).

## 2. What the authors published
The paper, and one spreadsheet of results.

- The OECD topic page "Understanding the macroeconomic effects of artificial intelligence" posts "AI total factor productivity gains across
  sectors (US calibration)". It was found on 15 December 2026. It holds the data of Figure 8: ten-year gains for 43 sectors in three
  scenarios. It has no code, no input-output shares and no value of Table 2.
- No code was found. Searched on 17 November 2026: GitHub, Zenodo, OSF, Harvard Dataverse and one web search. Searched again on 22
  December 2026: GitHub (three searches), Hugging Face, Zenodo and the oecd.ai page of the paper, which links to no code or data.
- Not searched: the publisher's page and the VoxEU column refused the script. Harvard Dataverse did not answer on 22 December. ICPSR and
  the authors' own pages were not searched for this paper.

## 3. What was improved
All of it is in `improved/`.

- `code/01_read_figures.py` reads the 43 pairs of bars of Figure 4 and the bars and triangles of Figure 8. They are vector drawings.
- `code/02_io_shares.py` computes the shares the model needs from the OECD Input-Output table of the United States for 2019.
- `code/03_exposure.py` computes the exposure of each sector from public data, following Annex A (PDF pages 58 and 59): task ratings,
  then occupations, then industries, then sectors.
- `code/model.py` solves the model of equations 3 to 5 (PDF page 26) and splits the result as in equation 6 (PDF page 27).
- `code/04_table2.py` puts the pieces together and gives Table 2.

The exposure code and the sector map come from the project's improvement of the authors' later paper on the G7. The model is new.

What this work computes from public raw data, and what it takes from the paper:

| Input | Source here |
|---|---|
| Exposure of the 43 sectors, two measures | Computed: task ratings of Eloundou and others, BLS employment, Census industry table |
| Value-added shares, output, input-output links | Computed: OECD input-output table, United States, 2019 |
| Productivity gain on exposed tasks, 30 percent | As printed, an assumption of the authors (PDF pages 17 and 30) |
| Adoption after ten years, 23 and 40 percent | As printed, two assumed rates (PDF pages 21 and 30) |
| Elasticities 0.5, 0.0008 and 0.72 | As printed, chosen by the authors from the literature (PDF pages 27 and 28) |
| Factor 1.5 for labour productivity | As printed (PDF page 27); not used for the two main values |

The bars of Figure 4 are used once in the default run: to pick one of eight variants of the exposure (section 4). No number of the
OECD's posted file is used in it.

## 4. How it was checked
One agent wrote the code and ran the checks. A second agent then ran everything again in a separate copy. All ten output files were
the same, byte for byte. It read the model code against equations 1 to 6 and found no difference. It changed no code and no result. It added
`test/second_check.py`, written with the results known.

**Known before the start.** The agent knew one hand calculation: 0.236 and 0.620 a year, from the OECD's posted file and sector weights,
dividing by 10. So the result was not a surprise. The defaults were written down and hashed before the model was run. The default for annual rates
is not the one used in that calculation.

**Table 2** (PDF page 30), in percentage points a year. The census counts a result as matched within 4 percent.

| Exposures | From ten years to one | Scenario 1 (0.24) | Scenario 2 (0.62) | Within 4 percent | Equal when rounded |
|---|---|---|---|---|---|
| **From public data (tier 2, the default)** | **Compound rate** | **0.235** | **0.608** | **both** | **none** |
| From public data (tier 2) | Divided by 10 | 0.237 | 0.625 (0.6248) | both | both |
| As printed, Figure 4 (tier 1) | Compound rate | 0.235 | 0.608 | both | none |
| As printed, Figure 4 (tier 1) | Divided by 10 | 0.237 | 0.625 (0.6253) | both | scenario 1 |
| OECD posted file (yardstick) | Compound rate | 0.233 | 0.605 | both | none |
| OECD posted file (yardstick) | Divided by 10 | 0.236 | 0.622 | both | both |

**The three parts of Table 2**, with exposures from public data.

| | Direct | Input-output multiplier | Baumol effect |
|---|---|---|---|
| Scenario 1, printed | 0.14 | 0.09 | 0.00 |
| Scenario 1, compound rate | 0.139 | 0.095 | 0.000 |
| Scenario 1, divided by 10 | 0.141 | 0.096 | 0.000 |
| Scenario 2, printed | 0.37 | 0.25 | 0.00 |
| Scenario 2, compound rate | 0.360 | 0.247 | 0.001 |
| Scenario 2, divided by 10 | 0.370 | 0.254 | 0.001 |

**What the level rests on.** The rules of the census point to 7. A model run on the parameters it prints earns 6, and 7 when the numbers it
is calibrated to are computed again from public raw data. Here those are the exposures and the input-output shares, and both are. The authors'
G7 paper stands at 6 with the mark "adoption and speeds as printed". There, current adoption was the authors' own estimate from
surveys and the speeds were read off a figure, so data behind them were not rebuilt. Here the two rates are
assumed: 23 percent follows an earlier study and the path of electricity, 40 percent the path of computers and the internet (PDF page 21).
Table 2 lists them under "Assumptions", and the paper gives no calculation to repeat.
The project lead ruled on 22 December 2026 that the score is 7: assumptions of a study may be taken as printed when its data come from public
raw files. A stricter reading was possible: adoption is a printed input in both papers, so both get 6. The ruling set it aside. The facts
behind that reading stay as written above: the rates are printed, not computed, and no calculation of theirs can be repeated.

**The BLS year.** The paper names the survey and no year (PDF page 58). May 2021 was picked because it is closest to Figure 4. It was
also known, from the work on the G7 paper, to be the closest to the OECD's posted file. Eloundou and others, the source of the ratings,
use the May 2021 survey too. The other years, with the same rules:

| BLS file | Mean gap to Figure 4 | Compound rate | Divided by 10 | Within 4 percent |
|---|---|---|---|---|
| May 2019 | 0.013 | 0.232 and 0.593 | 0.235 and 0.609 | compound: scenario 2 misses (4.3 percent low); divided by 10: both |
| **May 2021** | **0.002** | **0.235 and 0.608** | **0.237 and 0.625** | **both** |
| May 2022 | 0.006 | 0.235 and 0.609 | 0.237 and 0.626 | both |
| May 2023 | 0.008 | 0.235 and 0.610 | 0.237 and 0.627 | both |

The choice does not make the match: 2022 and 2023 give the same answer. Only May 2019 with the compound rate misses.

**Compound or divided by 10.** The paper says it annualises the ten-year gain "to derive annualised growth rates" (PDF page 29). In plain
usage that is a compound rate, so the words favour the default. It also equates 2.6 percent a year with about 30 percent over ten years (PDF
page 16), which is compounding. The numbers of Table 2 lean the other way. Division meets both totals at two decimals, and the text puts the direct effect of scenario 1 at
"slightly more than 0.14" (PDF page 30): 0.141 divided, 0.139 compound. But the text also gives scenario 2 as "about 0.61" (PDF page 31), which is the
compound value. The paper does not settle it. Both readings are within 4 percent.

**The other checks.**

- Exposures from public data against the Figure 4 bars: passed. The mean gap over 43 sectors is 0.001 (baseline) and 0.002 (expanded). The largest
  is 0.027, in fishing.
- The same exposures computed a second time by separate code: passed, equal in all 43 sectors.
- Weighted mean exposure: passed. 0.344 from public data and 0.344 from Figure 4, against "around 35%" (PDF page 19).
- The model on made-up economies: passed, 12 tests of 12. They include known closed-form answers and putting the solution back into equations 3 to 5.
- Table A.1 (PDF page 51): its four Baumol effects follow from equation 10 as printed. This tests the formula, not the model.
- Figure 9 (PDF page 29): passed. Coke and petroleum buys 70 percent of its inputs from energy minerals.
- Figure 8 against the OECD's file: passed, within 0.013 points in all three scenarios.
- Scenario 3, an extra, with gains as printed in Figure 8: 0.524 (compound) and 0.536 (divided by 10), against 0.53. The Baumol effect is -0.077 and -0.079,
  against -0.08. This is the first printed result that tests the model beyond simple weighted sums.
- Scenario 4 of Table 3 (PDF page 36), added by the second check: the model on very uneven gains, with exposures from public data. The total is 0.616
  (compound) or 0.633 (divided by 10), against 0.61. The parts are 0.527, 0.354 and -0.266 (compound), against 0.55, 0.37 and -0.30, so 4 to 11
  percent short. This uses expanded exposure and four sectors. The table does not state the exposure, and it says three sectors where its note says four. The other
  three readings give 0.35 to 0.50.
- Labour productivity, Table 2: 0.352 and 0.912 (compound) or 0.356 and 0.937 (divided by 10), against 0.36 and 0.93. All within 4 percent.
- The OECD's posted file: its numbers were replaced by random ones in a copy. The default results did not change.

**Where a check falls short.**

- No printed total is met at two decimals under the default annual rate. Dividing by 10 meets both. The match rests on the 4 percent rule.
- The multiplier of scenario 1 is 0.095 or 0.096, against 0.09 printed: 6 to 7 percent high, and 0.10 when rounded. The printed parts add to 0.23 and not to
  the printed 0.24.
- In scenarios 1 and 2 the model adds almost nothing. The sector gains weighted by value-added shares, with no model at all, give 0.235 and
  0.607, against 0.235 and 0.608 with it. Giving every sector the same mix of inputs moves the totals by 0.001 at most. The paper finds the same (Baumol
  effect 0.00). So the match tests the exposures, the value-added shares and the arithmetic. It does not test the elasticities or the solution
  of the model. Scenarios 3 and 4 do that. The match is not automatic: a plain mean of the 43 gains gives 0.187 and 0.498, far off.
- The exposure was computed in eight variants (four BLS years, two rules for tasks with no type), and the one closest to Figure 4 was kept. This is
  the rule of the plan. It was applied before the model was run, but the default is not fully independent of the authors' figure.
- 46 results were computed for settings listed before the run: 23 settings, each under two annual rates. One setting repeats the default. 42 results
  have both values within 4 percent. The four misses use the BLS file of May 2019 with the compound rate (0.586 to 0.593 in scenario 2).

## 5. What it does not do
- It covers the United States only. The results for other countries and the additional scenarios of Table 3 are not built.
- It does not test the paper's assumptions: the 30 percent gain, the adoption rates of 23 and 40 percent, the elasticities and the factor 1.5.
- In scenario 3 the uneven gains are taken as printed. They are not rebuilt from the adoption survey.
- A match shows that the arithmetic can be followed. It does not show that the projection is right.

## 6. Choices the paper does not state
All are in `out/choices.tsv`. The ones that matter most:

- From ten years to one: compound rate. The other reading is reported in section 4.
- BLS year: May 2021, the closest to Figure 4. The paper names no year. Section 4 gives the results of the other years.
- Occupations with several detailed codes: a simple mean of the codes. Pooling their tasks instead changes neither total at three
  decimals. This choice is stated in the code and not in `out/choices.tsv`.
- Tasks with no type: kept, with the weight of a supplemental task.
- Occupations with no task rating: left out, 7.0 percent of employment.
- Input-output table: the 2025 edition, with imported inputs included. The paper names no edition, and this one is later than the paper. The
  table of domestic inputs only was not run. The mix of inputs hardly moves the two main values (section 4).
- Final demand: output less sales to other sectors. It is slightly negative in three sectors (0.12 percent of GDP). These are set to zero.
- Farming and fishing: the BLS survey does not cover farms or fishing. The Census table then ties them to related industries.

Ruling of the project lead, 22 December 2026: the score is 7, because assumptions of a study may be taken as printed when its data come from
public raw files. The printed adoption rates are such assumptions. The score also rests on counting the public task ratings of Eloundou and
others as public raw data, as the census project did in earlier improvements. Without either point the score would be 6.

Choices of the agent that the score also rests on, stated here so that they can be checked:

- Both annual rates are reported, and the compound rate is the default.
- The authors' companion paper (OECD Artificial Intelligence Papers No. 15) supplies no value to the chain and was not used.
- A match means both totals within 4 percent.

One difference inside the paper: Figures 4 and 8 do not rest on the same exposures in every sector. For land transport, Figure 4 shows 0.222
and Figure 8 implies 0.210 (baseline).

## 7. How to get the data
All inputs are public. `inputs/SOURCES.tsv` gives addresses, dates and checksums. The repository holds no data.

- The paper: the address at the top. Its PDF is the argument of step 1.
- OECD sector results: the topic page named in section 2, in a browser (it refuses scripts). Used as a yardstick only, but steps 1 and 4
  stop without it.
- OECD input-output tables, 2025 edition: https://www.oecd.org/en/data/datasets/input-output-tables.html.
- Task ratings of Eloundou and others: https://github.com/openai/GPTs-are-GPTs, data folder.
- BLS employment by industry and occupation, May 2019, 2021, 2022 and 2023: https://www.bls.gov/oes/special-requests/oesm21in4.zip
  and the other years, in a browser.
- Census industry tables: https://www.census.gov/naics/concordances/.

## 8. How to run it
From the folder `improved/`. Python 3 with numpy, scipy, pandas, openpyxl and PyMuPDF. Run with Python 3.11.11, numpy 1.26.4, scipy 1.13.1, pandas 2.2.3, openpyxl 3.1.5
and PyMuPDF 1.27.2. A few minutes.

```
python3 code/01_read_figures.py paper.pdf
python3 code/02_io_shares.py
python3 code/03_exposure.py
python3 code/04_table2.py
python3 test/test_model.py
python3 test/check_exposure.py
python3 test/second_check.py
```

A second run from the start gave the same output files, byte for byte.

## 9. Files
- `README.md` and `.gitignore` at the top.
- `improved/`: `README.md`; `code/`, four steps and the model; `test/`, the tests of the model, the second computation of exposure, the second check
  and the result of the exposure check; `out/`, the results, the checks and the choices (the two files of bars read from the authors' figures are
  made by step 1 and are not kept); `inputs/`, the list of sources and our map of sectors (the data files are not included).
