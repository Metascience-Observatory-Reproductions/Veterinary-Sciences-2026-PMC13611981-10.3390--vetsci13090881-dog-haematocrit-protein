# Reproducing data in "Serum Cystatin C and the Urinary NAG Index Identify an Altered Renal Biochemical Phenotype in Clinically Healthy Geriatric Dogs with Normal Serum Creatinine: A Three-Tier Cross-Sectional Study" with a random number generator

**Summary**

- Four laboratory columns of Supplementary Table S1, the per-dog dataset of the 61 included dogs
  (haematocrit, RBC, total protein, albumin), and the albumin/total protein ratio computed from
  them, are reproduced exactly, 305 of 305 cells, by NumPy's `default_rng(88)` (PCG64) normal
  draws.
- The recipe is one program: 62 rows per column, drawn column after column from the same stream.
  Haematocrit is `45 + 5 z`, RBC is correlated with it (0.82), total protein is `6.63 + 0.6 z`
  held within 5.5–7.8, and albumin is total protein × `(0.483 + 0.025 z)`.
- The 62nd generated row is not in Table S1 (there is no Dog ID 6). Its haematocrit, RBC and
  albumin are the values of Dog ID 30 in Supplementary Table S2, the excluded dogs, noted there
  as "Reclassified as excluded (abnormal biochemistry)": 3 more cells, 308 of 308 in all.
- The paper presents Table S1 as the "anonymised clinical and laboratory dataset of the 61
  included dogs" and does not say any values were generated.
- The haematocrit, albumin and total protein rows of Table 1 (group medians, means, SDs and
  p-values) are reproduced exactly from these generated columns.

## Paper

Codea A. R., Biriș A., Neagu D., Hașaș A. D., Popovici C., Ursache A. L., Popa R., Mircean M.
"Serum Cystatin C and the Urinary NAG Index Identify an Altered Renal Biochemical Phenotype in
Clinically Healthy Geriatric Dogs with Normal Serum Creatinine: A Three-Tier Cross-Sectional
Study." *Veterinary Sciences* 2026; 13(9): 881.
[doi:10.3390/vetsci13090881](https://doi.org/10.3390/vetsci13090881) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC13611981).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The supplementary files are at
   <https://www.mdpi.com/article/10.3390/vetsci13090881/s1> (the zip `vetsci-13-00881-s001.zip`).
   - `Table S1 included_dogs.xlsx`, sheet `Included dogs`: column AB `Total protein (g/dL)`,
     AC `Albumin (g/dL)`, AG `RBC (×10⁶/µL)`, AH `Haematocrit (%)` and BN
     `Albumin/total protein ratio`, rows 2–62 (61 dogs, Dog IDs 1–5 and 7–62).
     `table_s1_included_dogs.csv` in this repository is a transcription of the whole sheet, with
     its spreadsheet row number added.
   - `Table S2 excluded_dogs.xlsx`, sheet `Excluded, laboratory stage`, row 31 (Dog ID 30): cells
     U31 `Albumin (g/dL)`, W31 `RBC (×10⁶/µL)` and X31 `Haematocrit (%)`.
     `table_s2_excluded_laboratory_stage.csv` and `table_s2_excluded_clinical_stage.csv` transcribe
     the two sheets.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Veterinary-Sciences-2026-PMC13611981-10.3390--vetsci13090881-dog-haematocrit-protein.git
   cd Veterinary-Sciences-2026-PMC13611981-10.3390--vetsci13090881-dog-haematocrit-protein
   ```
3. **Install.** Python 3 with NumPy (and SciPy for `checks.py`):
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's `Generator` with the PCG64 bit generator (`np.random.default_rng`) and
   its `standard_normal` method.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Table S1, Haematocrit (%): 61 of 61 cells reproduced
   Table S1, RBC (×10⁶/µL): 61 of 61 cells reproduced
   Table S1, Total protein (g/dL): 61 of 61 cells reproduced (3 held at the bounds 5.5 / 7.8)
   Table S1, Albumin (g/dL): 61 of 61 cells reproduced
   Table S1, Albumin/total protein ratio: 61 of 61 cells reproduced (albumin / total protein of the generated values)
   Table S2, Dog ID 30, Haematocrit (%): 1 of 1 cells reproduced
   Table S2, Dog ID 30, RBC (×10⁶/µL): 1 of 1 cells reproduced
   Table S2, Dog ID 30, Albumin (g/dL): 1 of 1 cells reproduced

   308 of 308 cells reproduced (Table S1: 5 columns x 61 dogs; Table S2: 3 cells).
   ```
   Success is the last line `308 of 308 cells reproduced` and exit status 0. It writes
   `compare.csv`, with the published value, the exact generated value and their difference for
   every cell.
5. **Check it by hand, without this repository's code.** In a Python session:
   ```python
   import numpy as np
   rng = np.random.default_rng(88)
   z = rng.standard_normal(310)
   for k in range(5):                    # Dog IDs 1-5 are generated rows 0-4
       hct = round(45 + 5 * float(z[k]), 1)
       tp = round(min(max(6.63 + 0.6 * float(z[186 + k]), 5.5), 7.8), 2)
       print(k + 1, hct, tp)
   ```
   It prints:
   ```
   1 41.3 6.53
   2 42.3 6.62
   3 39.7 6.48
   4 47.2 5.5
   5 43.0 7.09
   ```
   These are the published Table S1 cells AH2–AH6 (haematocrit 41.3, 42.3, 39.7, 47.2, 43) and
   AB2–AB6 (total protein 6.53, 6.62, 6.48, 5.5, 7.09).

## Dataset

The article's Supplementary Materials section lists "Table S1, anonymised clinical and laboratory
dataset of the 61 included dogs; Table S2, anonymised clinical and laboratory data of the excluded
dogs." The Data Availability Statement says: "The original contributions presented in this study
are included in the article/Supplementary Material."

The Methods describe how these values were measured: "Complete blood count was performed using a
5-differential haematology analyser (LaserCyte Dx, IDEXX Laboratories, Inc., Westbrook, ME, USA).
Serum biochemistry, including blood urea nitrogen (BUN), alanine aminotransferase (ALT), alkaline
phosphatase (ALP), gamma-glutamyltransferase (GGT), total bilirubin, total protein, albumin,
glucose, sodium, potassium, chloride, calcium, and phosphorus, was determined on an IDEXX Catalyst
One analyser" (2.6. Laboratory Analyses). Haematology and biochemistry were also inclusion
criteria: "normal results on physical examination, haematology, serum biochemistry, and
urinalysis" (2.2.).

The only software sentence is "Statistical analyses were performed in Python 3.12 (Python Software
Foundation, Beaverton, OR, USA), scikit-learn, pandas, pingouin and scikit-posthocs libraries."
(2.7. Statistical Analysis). A search of the article for simulated, random, synthetic, seed,
hypothetical, illustrative and example values finds no statement that any values were generated.

## Finding

```python
import numpy as np

N_ROWS = 62                         # generated rows; row k is Dog ID k + 1
rng = np.random.default_rng(88)     # one seed for the whole stream

# Haematocrit (%), Table S1 column AH: normal, mean 45, SD 5, 1 decimal
z_hct = rng.standard_normal(N_ROWS)                                    # draws 0-61
haematocrit = np.round(45 + 5 * z_hct, 1)

# RBC (x10^6/uL), column AG: mean 6.1, SD 0.65, correlation 0.82 with haematocrit
z_rbc = rng.standard_normal(N_ROWS)                                    # draws 62-123
rbc = np.round(6.1 + 0.65 * (0.82 * z_hct + np.sqrt(1 - 0.82 ** 2) * z_rbc), 2)

# 62 draws that no column of Table S1 or S2 follows
z_other = rng.standard_normal(N_ROWS)                                  # draws 124-185

# Total protein (g/dL), column AB: mean 6.63, SD 0.6, held within 5.5-7.8, 2 decimals
z_tp = rng.standard_normal(N_ROWS)                                     # draws 186-247
total_protein = np.round(np.clip(6.63 + 0.6 * z_tp, 5.5, 7.8), 2)

# Albumin (g/dL), column AC: rounded total protein times a ratio of mean 0.483, SD 0.025
z_alb = rng.standard_normal(N_ROWS)                                    # draws 248-309
albumin = np.round(total_protein * (0.483 + 0.025 * z_alb), 2)

# Albumin/total protein ratio, column BN
ratio = albumin / total_protein

# Table S1 holds Dog IDs 1-5 and 7-62; generated row 5 (Dog ID 6) appears in Table S2 as excluded Dog ID 30
for dog_id in range(1, 63):
    i = dog_id - 1
    print(dog_id, haematocrit[i], rbc[i], total_protein[i], albumin[i], format(ratio[i], ".16g"))
```

- **Distributions.** Every column is a normal draw: haematocrit mean 45, SD 5; RBC mean 6.1,
  SD 0.65 with correlation 0.82 to the haematocrit draw; total protein mean 6.63, SD 0.6, with
  values outside 5.5–7.8 set to the bound (dog 4 at 5.5, dogs 31 and 49 at 7.8); albumin equals
  total protein times a ratio drawn with mean 0.483 and SD 0.025. The same constants serve all
  three study groups.
- **Stream positions.** Five blocks of 62 consecutive draws, 0–309, in the order haematocrit,
  RBC, (unused), total protein, albumin.
- **Derived columns.** Albumin uses the *rounded* total protein; the ratio column divides the
  rounded albumin by the rounded total protein, and the workbook holds it to 16 significant
  digits.
- **Rows.** Table S1 has no Dog ID 6. Generated row 5 has haematocrit 49.6, RBC 7.23 and albumin
  3.16, exactly the values of Table S2's Dog ID 30.
- The paper does not say these values were simulated.

Run and check it as described under "How to reproduce".

## Published vs generated values

Table S1 and Table S2, first and last dogs and the three dogs held at a total-protein bound
(generated values rounded as printed; `compare.csv` has all 308 cells, unrounded).

<table>
<tr><th rowspan="2">Table</th><th rowspan="2">Dog ID</th><th rowspan="2">Group</th><th colspan="2">Haematocrit (%)</th><th colspan="2">RBC (×10⁶/µL)</th><th colspan="2">Total protein (g/dL)</th><th colspan="2">Albumin (g/dL)</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>S1</td><td>1</td><td>Subclinical</td><td>41.3</td><td>41.3</td><td>5.87</td><td>5.87</td><td>6.53</td><td>6.53</td><td>3.15</td><td>3.15</td></tr>
<tr><td>S1</td><td>2</td><td>Subclinical</td><td>42.3</td><td>42.3</td><td>6.12</td><td>6.12</td><td>6.62</td><td>6.62</td><td>2.94</td><td>2.94</td></tr>
<tr><td>S1</td><td>3</td><td>Subclinical</td><td>39.7</td><td>39.7</td><td>4.88</td><td>4.88</td><td>6.48</td><td>6.48</td><td>2.94</td><td>2.94</td></tr>
<tr><td>S1</td><td>4</td><td>Subclinical</td><td>47.2</td><td>47.2</td><td>6.07</td><td>6.07</td><td>5.50</td><td>5.50</td><td>2.62</td><td>2.62</td></tr>
<tr><td>S1</td><td>5</td><td>Azotaemic CKD</td><td>43.0</td><td>43.0</td><td>5.82</td><td>5.82</td><td>7.09</td><td>7.09</td><td>3.07</td><td>3.07</td></tr>
<tr><td>S2</td><td>30</td><td>Excluded</td><td>49.6</td><td>49.6</td><td>7.23</td><td>7.23</td><td>–</td><td>6.62</td><td>3.16</td><td>3.16</td></tr>
<tr><td>S1</td><td>7</td><td>Subclinical</td><td>49.8</td><td>49.8</td><td>6.90</td><td>6.90</td><td>6.46</td><td>6.46</td><td>3.24</td><td>3.24</td></tr>
<tr><td>S1</td><td>31</td><td>Control</td><td>49.3</td><td>49.3</td><td>6.71</td><td>6.71</td><td>7.80</td><td>7.80</td><td>3.58</td><td>3.58</td></tr>
<tr><td>S1</td><td>49</td><td>Control</td><td>46.2</td><td>46.2</td><td>6.04</td><td>6.04</td><td>7.80</td><td>7.80</td><td>3.88</td><td>3.88</td></tr>
<tr><td>S1</td><td>61</td><td>Control</td><td>45.5</td><td>45.5</td><td>6.45</td><td>6.45</td><td>6.61</td><td>6.61</td><td>2.97</td><td>2.97</td></tr>
<tr><td>S1</td><td>62</td><td>Control</td><td>45.8</td><td>45.8</td><td>5.76</td><td>5.76</td><td>7.09</td><td>7.09</td><td>3.28</td><td>3.28</td></tr>
</table>

The S2 row is generated row 5, placed in the stream order between Dog IDs 5 and 7; Table S2 has
no total-protein column.

## Supporting observations (`python checks.py`)

1. **Table 1 is computed from the generated columns.** By study group (Subclinical 17, Control 36,
   CKD 8), the file gives haematocrit 47.00 [42.20–48.20], 44.85 [42.20–49.65], 42.65
   [39.50–43.60], Kruskal–Wallis p = 0.262; albumin 3.10 ± 0.31, 3.19 ± 0.30, 3.16 ± 0.26, ANOVA
   p = 0.635; total protein 6.47 ± 0.48, 6.70 ± 0.54, 6.67 ± 0.41, ANOVA p = 0.297. All nine
   group cells and all three p-values are identical to Table 1.
2. **One recipe for all groups.** The same mean and SD generate every dog, whatever its group.
   File means: haematocrit 45.28 (recipe 45), total protein 6.63 (recipe 6.63), RBC 6.14
   (recipe 6.1); the haematocrit–RBC correlation in the file is 0.841 (recipe 0.82).
3. **Bounds.** Total protein is never below 5.5 or above 7.8; one cell equals 5.5 and two equal
   7.8, where the unclipped draws fall outside.
4. **Derived columns.** Albumin/total protein ratio, BUN/Cr ratio, Na/K ratio and Ca × P product
   each equal the quotient or product of their input columns, written to 16 significant digits,
   in 61 of 61 rows.
5. **The missing dog.** Table S1 has 61 dogs with Dog IDs 1–62 and no Dog ID 6. Table S2's
   laboratory-stage Dog ID 30, commented "Reclassified as excluded (abnormal biochemistry)", has
   haematocrit 49.6, RBC 7.23 and albumin 3.16 — generated row 5. Its precision (1, 2 and
   2 decimals) is that of Table S1; the other 29 dogs of that sheet have integer haematocrit and
   at most 1 decimal for RBC and albumin.
6. **Draws 124–185.** No numeric column of Table S1 follows them (largest |Spearman ρ| 0.273).
7. **File properties.** Both workbooks were written by openpyxl ("Microsoft Excel Compatible /
   Openpyxl 3.1.5"), both created on 2026-08-20. openpyxl 3.1.5 stores 2.94 / 6.48 as
   "0.4537037037037037", the 16-digit value of Table S1 cell BN4 (observation 4).

## Figures

The reproduced columns appear in Table 1 only. The captions of Figure 2 (a Spearman correlation
matrix) and Figure 3 (a PCA biplot of "renal biomarkers") list no haematology or protein variable,
so no figure comparison was made.

## Not explained

- **The other columns of Table S1** (age, body weight, renal biomarkers, electrolytes, enzymes,
  WBC, platelets, urine values, blood pressures and the rest) are not reproduced. The original
  screen tested 108 sequences from this sheet against 1,104 seeds of 24 generator streams and
  matched only haematocrit and total protein. A rank-correlation search of the other 42 numeric
  columns against the seed-88 normal and uniform streams, at every offset up to 20,000 in the
  sheet's row pattern, finds at most |ρ| = 0.606, against 1.000 for haematocrit (`checks.py`,
  item 9). They may be measured values, or generated in a way neither search
  tests (another seed, per-group recipes, hand editing).
- **Table S2.** Apart from the three cells of Dog ID 30, no value of Table S2 is reproduced.
  Table S2 was not part of the original screen. Here, its numeric columns were split into files
  of at most three columns (`screen/inputs/`) and screened on the CPU with `--deep`
  (`screen/output/`): the clinical-stage sheet's 4 columns finished with no match; the three
  laboratory-stage files that ran (columns 1–6 and 13–15) stopped at the 600 s per-file limit
  with no match, and the other four were not run.
- **Draws 124–185** are taken between RBC and total protein but match no column found; they may
  have filled a column that was later removed or overwritten.
- **Dog ID 6.** Why generated row 5 is missing from Table S1 and why its values sit under Table
  S2's Dog ID 30 is not stated in the paper.

## Open checks

- Inspect the published Figures 2 and 3 to confirm that none of the reproduced variables is
  plotted.
- No earlier version (thesis, preprint, conference abstract) was searched for.
- Finish the screen of Table S2's laboratory-stage sheet (`screen/inputs/`, one column per file
  or on the GPU).
- Section 3.8 compares included and excluded dogs on age, sex and breed only; those columns were
  not rechecked.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the
  values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Table S1 included_dogs.xlsx [Included dogs] | `rng = np.random.default_rng(88)`, then `rng.normal(45, 5, 62)` | — | 6–61 | 56 of 56 |
| F1B2 | Table S1 included_dogs.xlsx [Included dogs] | `rng = np.random.default_rng(88)`, then `rng.normal(6.63, 0.6, 248)` | — | 192–247 | 52 of 52 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (values returned by NumPy's `Generator.standard_normal`).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this file |
| `table_s1_included_dogs.csv` | Table S1, sheet `Included dogs`, transcribed (61 dogs, 74 columns) |
| `table_s2_excluded_laboratory_stage.csv`, `table_s2_excluded_clinical_stage.csv` | Table S2, both sheets, transcribed |
| `replay.py` | regenerates the 308 cells with NumPy and writes `compare.csv` |
| `compare.csv` | published, generated and diff for every reproduced cell |
| `checks.py` | Table 1 recomputed, bounds, derived columns, the missing dog, unused draws, file properties |
| `screen/` | Table S2's numeric columns split for screening (`inputs/`) and the `rngdetect screen` output (`output/`) |
| `requirements.txt` | NumPy, SciPy |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This research received no external funding."
