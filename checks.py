"""Consistency checks on Supplementary Table S1 that need no generator, plus a few that
describe the generated rows. Reads table_s1_included_dogs.csv (and, if present, the original
workbook in sources/ for its file properties)."""

import csv
import zipfile
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'table_s1_included_dogs.csv', encoding='utf-8')))
col = lambda c: np.array([float(r[c]) for r in rows])
group = np.array([r['Study group'] for r in rows])
GROUPS = [('Subclinical', 'Subclinical'), ('Control', 'Control'), ('Azotaemic CKD', 'CKD')]

HCT, RBC, TP, ALB, RATIO = ('Haematocrit (%)', 'RBC (×10⁶/µL)', 'Total protein (g/dL)',
                            'Albumin (g/dL)', 'Albumin/total protein ratio')

# Table 1 as printed in the article (Section 3.2), Subclinical / Control / CKD, then p
TABLE1 = {
    HCT: ('median', ['47.00 [42.20–48.20]', '44.85 [42.20–49.65]', '42.65 [39.50–43.60]'], '0.262'),
    ALB: ('mean', ['3.10 ± 0.31', '3.19 ± 0.30', '3.16 ± 0.26'], '0.635'),
    TP: ('mean', ['6.47 ± 0.48', '6.70 ± 0.54', '6.67 ± 0.41'], '0.297'),
}

print('1. Table 1 recomputed from the five generated columns of Table S1, by study group')
print(f'   n per group: ' + ', '.join(f'{lab} {np.sum(group == g)}' for g, lab in GROUPS))
for c, (kind, printed, p_printed) in TABLE1.items():
    x = col(c)
    cells = []
    for g, _ in GROUPS:
        v = x[group == g]
        if kind == 'median':
            q1, med, q3 = np.percentile(v, [25, 50, 75])
            cells.append(f'{med:.2f} [{q1:.2f}–{q3:.2f}]')
        else:
            cells.append(f'{v.mean():.2f} ± {v.std(ddof=1):.2f}')
    parts = [x[group == g] for g, _ in GROUPS]
    p = stats.kruskal(*parts).pvalue if kind == 'median' else stats.f_oneway(*parts).pvalue
    test = 'Kruskal-Wallis' if kind == 'median' else 'one-way ANOVA'
    same = sum(a == b for a, b in zip(cells, printed))
    print(f'   {c}: file {cells}, p = {p:.3f} ({test})')
    print(f'   {"":{len(c)}}  Table 1 {printed}, p = {p_printed}; {same} of 3 groups identical, '
          f'p {"identical" if f"{p:.3f}" == p_printed else "differs"}')

print('\n2. The generator parameters and the file')
for c, centre in ((HCT, 45), (TP, 6.63), (RBC, 6.1)):
    x = col(c)
    print(f'   {c}: recipe centre {centre}; file mean {x.mean():.2f}, SD {x.std(ddof=1):.2f}, '
          f'range {x.min()}–{x.max()}')
r = col(RATIO)
print(f'   {RATIO}: recipe 0.483 + 0.025 z; file mean {r.mean():.3f}, SD {r.std(ddof=1):.3f}')
print(f'   Pearson r(haematocrit, RBC) in the file = {np.corrcoef(col(HCT), col(RBC))[0, 1]:.3f} '
      f'(recipe correlation 0.82)')
print('   The same recipe is applied to every row: no group-specific constants are needed '
      '(replay.py uses one mean and SD per column for all 61 dogs).')

print('\n3. Total protein held at the bounds 5.5 and 7.8')
tp = col(TP)
print(f'   cells equal to 5.5: {np.sum(tp == 5.5)} (dogs {[r["Dog ID"] for r in rows if float(r[TP]) == 5.5]}); '
      f'equal to 7.8: {np.sum(tp == 7.8)} (dogs {[r["Dog ID"] for r in rows if float(r[TP]) == 7.8]})')
print(f'   no cell is below 5.5 or above 7.8: {tp.min() >= 5.5 and tp.max() <= 7.8}')

print('\n4. Derived ratio columns equal the quotient of their inputs written to 16 significant digits')
f16 = lambda a: np.array([float(format(v, '.16g')) for v in a])
for name, a, b, op in ((RATIO, ALB, TP, '/'), ('BUN/Cr ratio', 'BUN (mg/dL)', 'sCr (mg/dL)', '/'),
                       ('Na/K ratio', 'Na (mEq/L)', 'K (mEq/L)', '/'),
                       ('Ca × P product', 'Ca (mg/dL)', 'P (mg/dL)', '*')):
    v = col(a) / col(b) if op == '/' else col(a) * col(b)
    exact = np.sum(v == col(name))
    print(f'   {name} = {a} {op} {b}: {np.sum(f16(v) == col(name))} of 61 equal at 16 significant '
          f'digits ({exact} also equal as full doubles)')

print('\n5. Dog IDs and the generated row that is not in the sheet')
ids = [int(r['Dog ID']) for r in rows]
missing = sorted(set(range(1, max(ids) + 1)) - set(ids))
print(f'   {len(ids)} dogs, Dog IDs {min(ids)}-{max(ids)}; IDs not in the sheet: {missing}')
rng = np.random.default_rng(88)
z = rng.standard_normal(310)
print(f'   generated row 5 (Dog ID 6), not in the sheet: haematocrit {45 + 5 * z[5]:.1f}, '
      f'RBC {6.1 + 0.65 * (0.82 * z[5] + np.sqrt(1 - 0.82 ** 2) * z[67]):.2f}, '
      f'total protein {min(max(6.63 + 0.6 * z[191], 5.5), 7.8):.2f}')

s2 = list(csv.DictReader(open(HERE / 'table_s2_excluded_laboratory_stage.csv', encoding='utf-8')))
r30 = next(r for r in s2 if r['Dog ID'] == '30')
print(f'   Table S2 "Excluded, laboratory stage", Dog ID 30: haematocrit {r30[HCT]}, RBC {r30[RBC]}, '
      f'albumin {r30[ALB]}; comment "{r30["Comments"]}"')
others = [r for r in s2 if r['Dog ID'] != '30']
dec = lambda v: len(v.split('.')[1]) if '.' in v else 0
print(f'   the other {len(others)} dogs of that sheet: haematocrit with 0 decimals in '
      f'{sum(dec(r[HCT]) == 0 for r in others)}, RBC with at most 1 decimal in '
      f'{sum(dec(r[RBC]) <= 1 for r in others)}, albumin with at most 1 decimal in '
      f'{sum(dec(r[ALB]) <= 1 for r in others)}; Dog ID 30 has 1, 2 and 2 decimals, like Table S1')
print(f'   Table S2 rows: {len(s2)} laboratory stage + '
      f'{len(list(csv.DictReader(open(HERE / "table_s2_excluded_clinical_stage.csv", encoding="utf-8"))))} clinical stage')

print('\n6. Draws 124-185 of the stream')
z_unused = z[124:186][[int(r['Dog ID']) - 1 for r in rows]]
best = []
for r_ in rows[0].keys():
    try:
        x = col(r_)
    except ValueError:
        continue
    if np.std(x) == 0 or r_ in ('sheet_row',):
        continue
    best.append((abs(stats.spearmanr(x, z_unused)[0]), r_))
best.sort(reverse=True)
print(f'   largest |Spearman rho| between these draws and any numeric column: '
      f'{best[0][0]:.3f} ({best[0][1]}); no column of the sheet follows them')

import re
for name in ('Table S1 included_dogs.xlsx', 'Table S2 excluded_dogs.xlsx'):
    wb = HERE / 'sources' / name
    if not wb.exists():
        continue
    with zipfile.ZipFile(wb) as zf:
        app = zf.read('docProps/app.xml').decode()
        core = zf.read('docProps/core.xml').decode()
    print(f'\n7. File properties of {name} (sources/, not committed)')
    print('   Application:', re.search(r'<Application>(.*?)</Application>', app).group(1))
    print('   creator:', re.search(r'<dc:creator[^>]*>(.*?)</dc:creator>', core).group(1),
          '; created:', re.search(r'<dcterms:created[^>]*>(.*?)</dcterms:created>', core).group(1))

try:
    import io
    import openpyxl
    buf = io.BytesIO()
    wbk = openpyxl.Workbook()
    wbk.active['A1'] = 2.94 / 6.48
    wbk.save(buf)
    with zipfile.ZipFile(buf) as zf:
        stored = re.search(r'<v>(.*?)</v>', zf.read('xl/worksheets/sheet1.xml').decode()).group(1)
    print(f'\n8. openpyxl {openpyxl.__version__} stores 2.94 / 6.48 = {2.94 / 6.48!r} as "{stored}" '
          f'(Table S1 cell BN4 holds 0.4537037037037037)')
except ImportError:
    print('\n8. openpyxl not installed; storage check skipped')

print('\n9. Other Table S1 columns against the seed-88 streams (rank correlation, every offset 0-19,999)')
REPRODUCED = {HCT, RBC, TP, ALB, RATIO}
dog_rows = np.array([int(r['Dog ID']) - 1 for r in rows])   # the generated-row pattern of the sheet
OFFSETS = 20000
for label, draws in (('standard_normal', np.random.default_rng(88).standard_normal(OFFSETS + 62)),
                     ('random (uniform)', np.random.default_rng(88).random(OFFSETS + 62))):
    win = draws[np.arange(OFFSETS)[:, None] + dog_rows[None, :]]
    rk = np.apply_along_axis(stats.rankdata, 1, win)
    rk -= rk.mean(1, keepdims=True)
    rk /= np.linalg.norm(rk, axis=1, keepdims=True)
    best = (0, '', 0)
    n_cols = 0
    for c in rows[0].keys():
        if c in REPRODUCED or c in ('sheet_row', 'Dog ID'):
            continue
        try:
            x = col(c)
        except ValueError:
            continue
        if np.std(x) == 0:
            continue
        n_cols += 1
        xr = stats.rankdata(x)
        xr -= xr.mean()
        xr /= np.linalg.norm(xr)
        cc = np.abs(rk @ xr)
        if cc.max() > best[0]:
            best = (cc.max(), c, int(cc.argmax()))
    xr = stats.rankdata(col(HCT))
    xr -= xr.mean()
    xr /= np.linalg.norm(xr)
    ref = np.abs(rk @ xr)
    print(f'   {label}: {n_cols} columns; largest |Spearman rho| {best[0]:.3f} ({best[1]}, offset {best[2]}); '
          f'haematocrit for comparison: {ref.max():.3f} at offset {int(ref.argmax())}')
