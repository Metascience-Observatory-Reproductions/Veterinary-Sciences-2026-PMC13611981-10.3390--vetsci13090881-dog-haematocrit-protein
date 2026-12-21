"""Regenerate five columns of Supplementary Table S1 ("Table S1 included_dogs.xlsx", sheet
"Included dogs") and three cells of Supplementary Table S2 ("Table S2 excluded_dogs.xlsx",
sheet "Excluded, laboratory stage", Dog ID 30) with NumPy's PCG64 generator, seed 88, and
compare every cell.

Recipe (one stream, drawn in order, 62 values per column):
  draws   0- 61  Haematocrit (%)          = round(45 + 5 z, 1)
  draws  62-123  RBC (x10^6/uL)           = round(6.1 + 0.65 (0.82 z_hct + sqrt(1 - 0.82^2) z), 2)
  draws 124-185  (not found in either table)
  draws 186-247  Total protein (g/dL)     = round(clip(6.63 + 0.6 z, 5.5, 7.8), 2)
  draws 248-309  Albumin (g/dL)           = round(total_protein * (0.483 + 0.025 z), 2)
  derived        Albumin/total protein ratio = albumin / total_protein (cell holds 16 significant digits)
Generated row k is the Table S1 dog with Dog ID k + 1. Table S1 has Dog IDs 1-5 and 7-62; generated
row 5 (Dog ID 6) is not in Table S1, and its haematocrit, RBC and albumin are the values of
Table S2's excluded Dog ID 30.

Writes compare.csv and exits non-zero on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 62                                            # rows generated per column (Dog IDs 1-62)

rng = np.random.default_rng(88)
z_hct = rng.standard_normal(N)                    # draws 0-61
z_rbc = rng.standard_normal(N)                    # draws 62-123
z_unused = rng.standard_normal(N)                 # draws 124-185
z_tp = rng.standard_normal(N)                     # draws 186-247
z_alb = rng.standard_normal(N)                    # draws 248-309

RHO = 0.82
gen = {}                                          # column -> (unrounded values, decimals)
gen['Haematocrit (%)'] = (45 + 5 * z_hct, 1)
gen['RBC (×10⁶/µL)'] = (6.1 + 0.65 * (RHO * z_hct + np.sqrt(1 - RHO ** 2) * z_rbc), 2)
gen['Total protein (g/dL)'] = (np.clip(6.63 + 0.6 * z_tp, 5.5, 7.8), 2)
tp_rounded = np.round(gen['Total protein (g/dL)'][0], 2)
gen['Albumin (g/dL)'] = (tp_rounded * (0.483 + 0.025 * z_alb), 2)
alb_rounded = np.round(gen['Albumin (g/dL)'][0], 2)
gen['Albumin/total protein ratio'] = (alb_rounded / tp_rounded, None)   # stored to 16 significant digits


def shown(g, dec):
    """The generated value as the cell holds it: rounded to `dec` decimals, or 16 significant digits."""
    return float(format(g, '.16g')) if dec is None else float(np.round(g, dec))


s1 = list(csv.DictReader(open(HERE / 'table_s1_included_dogs.csv', encoding='utf-8')))
s2 = list(csv.DictReader(open(HERE / 'table_s2_excluded_laboratory_stage.csv', encoding='utf-8')))
assert len(s1) == 61 and len(s2) == 30

# (table, sheet row, Dog ID, group, generated row, published row)
targets = [('S1', r['sheet_row'], r['Dog ID'], r['Study group'], int(r['Dog ID']) - 1, r) for r in s1]
r30 = next(r for r in s2 if r['Dog ID'] == '30')
targets.append(('S2 laboratory stage', r30['sheet_row'], '30', 'Excluded', 5, r30))

out, counts = [], {}
for table, sheet_row, dog, grp, k, r in targets:
    row = {'table': table, 'sheet_row': sheet_row, 'Dog ID': dog, 'group': grp, 'generated_row': k}
    for col, (values, dec) in gen.items():
        if col not in r:                          # Table S2 has no total protein or ratio column
            row.update({f'{col}_published': '', f'{col}_generated': '', f'{col}_diff': ''})
            continue
        g = float(values[k])
        pub = float(r[col])
        key = ('S1' if table == 'S1' else 'S2', col)
        counts.setdefault(key, [0, 0])
        counts[key][0] += pub == shown(g, dec)
        counts[key][1] += 1
        d = pub - g
        row.update({f'{col}_published': r[col], f'{col}_generated': repr(g),
                    f'{col}_diff': '0' if d == 0 else f'{d:.2e}'})
    out.append(row)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

kept = [int(r['Dog ID']) - 1 for r in s1]
raw_tp = 6.63 + 0.6 * z_tp[kept]
clipped = int(np.sum((raw_tp < 5.5) | (raw_tp > 7.8)))
for (table, col), (ok, n) in counts.items():
    note = ''
    if table == 'S1' and col.startswith('Total protein'):
        note = f' ({clipped} held at the bounds 5.5 / 7.8)'
    if col.startswith('Albumin/'):
        note = ' (albumin / total protein of the generated values)'
    where = 'Table S1' if table == 'S1' else 'Table S2, Dog ID 30'
    print(f'{where}, {col}: {ok} of {n} cells reproduced{note}')
total = sum(v[0] for v in counts.values())
n = sum(v[1] for v in counts.values())
print(f'\n{total} of {n} cells reproduced (Table S1: 5 columns x 61 dogs; Table S2: 3 cells).')
sys.exit(0 if total == n else 1)
