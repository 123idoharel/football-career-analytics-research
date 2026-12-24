# -*- coding: utf-8 -*-
"""Final raw input quality and coverage review.  READ-ONLY."""
import os
import ast
import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering',
                   'stage_02_classical', 'career_classification', 'evidence')
L = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    L.append(s)
    print(s)


U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
POS = ['GK', 'DEF', 'MID', 'FWD']
FAM = ['classification_A', 'classification_B']
STATIC = ['height', 'weight', 'foot', 'birth_country', 'passport_country']
SLOTTED = ['age', 'minutes', 'matches', 'tier', 'tier_best', 'n_comps',
           'mv_start_eur', 'mv_end_eur']

P('=' * 104)
P('FINAL RAW INPUT QUALITY AND COVERAGE REVIEW   (read-only; development split unless stated)')
P('=' * 104)


def load(fam, pos, st, cols):
    d = pd.read_parquet(os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st)),
                        columns=cols)
    return d[d.split == 'development'].copy()


# ===================================================================== PART A
P('\n\n' + '=' * 104)
P('PART A - STAGE 1 NON-PERFORMANCE FIELDS: COVERAGE AND VALIDITY')
P('=' * 104)
P('\nA.1  STATIC FIELDS (single value per player; identical in both settings)')
P('     "valid" excludes the placeholder zero that Combined Data writes for a missing')
P('     height or weight, and excludes an unparseable nationality string.')
P('')
P('     %-18s %-18s %8s %8s %9s %7s' % ('cell', 'field', 'rows', 'non-null', 'valid', 'nuniq'))
rowsA = []
for fam in FAM:
    for pos in POS:
        d = load(fam, pos, 'single', ['split'] + STATIC)
        for c in STATIC:
            s = d[c]
            nn = float(s.notna().mean())
            if c in ('height', 'weight'):
                v = float((pd.to_numeric(s, errors='coerce') > 0).mean())
            else:
                v = float(s.notna().mean())
            P('     %-18s %-18s %8d %8.4f %9.4f %7d'
              % ('%s/%s' % (fam[-1], pos), c, len(d), nn, v, s.nunique()))
            rowsA.append(dict(scope='%s/%s/single' % (fam[-1], pos), field=c, n=len(d),
                              nonnull=nn, valid=v, nuniq=int(s.nunique())))

P('\nA.2  THE PLACEHOLDER ZERO IN height / weight - every cell, both settings')
for fam in FAM:
    for st in ('single', 'multi'):
        tot = {'height': [0, 0], 'weight': [0, 0]}
        for pos in POS:
            d = load(fam, pos, st, ['split', 'height', 'weight'])
            for c in ('height', 'weight'):
                tot[c][0] += int((pd.to_numeric(d[c], errors='coerce') == 0).sum())
                tot[c][1] += len(d)
        P('     %-18s %-6s  height==0: %4d / %5d (%.4f)   weight==0: %4d / %5d (%.4f)'
          % (fam, st, tot['height'][0], tot['height'][1], tot['height'][0] / tot['height'][1],
             tot['weight'][0], tot['weight'][1], tot['weight'][0] / tot['weight'][1]))

P('\nA.3  SLOTTED FIELDS, PER OCCUPIED SLOT')
P('     Denominator for slot k = rows whose depth >= k.  Structurally absent slots excluded.')
P('     "valid" for a market value excludes null; for minutes/matches excludes <= 0.')
rowsB = []
for fam in FAM:
    P('\n     --- %s ---' % fam)
    # single
    for pos in POS:
        d = load(fam, pos, 'single', ['split'] + SLOTTED)
        line = []
        for c in SLOTTED:
            s = pd.to_numeric(d[c], errors='coerce')
            v = float(s.notna().mean()) if c.startswith('mv_') else float((s > 0).mean())
            line.append('%s %.4f' % (c.replace('_eur', ''), v))
            rowsB.append(dict(scope='%s/%s/single' % (fam[-1], pos), slot='season', field=c,
                              n=len(d), valid=v))
        P('     single %-4s n=%-5d  %s' % (pos, len(d), '  '.join(line)))
    # multi, per slot
    for pos in POS:
        cols = ['split', 'depth'] + ['%s_s%d' % (c, k) for c in SLOTTED for k in range(1, 6)]
        d = load(fam, pos, 'multi', cols)
        for k in range(1, 6):
            occ = d[d.depth >= k]
            if not len(occ):
                continue
            line = []
            for c in SLOTTED:
                s = pd.to_numeric(occ['%s_s%d' % (c, k)], errors='coerce')
                v = float(s.notna().mean()) if c.startswith('mv_') else float((s > 0).mean())
                line.append('%s %.4f' % (c.replace('_eur', ''), v))
                rowsB.append(dict(scope='%s/%s/multi' % (fam[-1], pos), slot='s%d' % k, field=c,
                                  n=len(occ), valid=v))
            P('     multi  %-4s s%d n=%-5d  %s' % (pos, k, len(occ), '  '.join(line)))

P('\nA.4  DISTRIBUTIONAL CHARACTERISTICS AND IMPLAUSIBILITY  (pooled development, slot 1 / season)')
agg = []
for fam in FAM:
    for pos in POS:
        d = load(fam, pos, 'single', ['split', 'age', 'height', 'weight', 'minutes', 'matches',
                                      'mv_start_eur', 'mv_end_eur', 'n_comps'])
        d['cell'] = '%s/%s' % (fam[-1], pos)
        agg.append(d)
A = pd.concat(agg, ignore_index=True)
for c in ['age', 'height', 'weight', 'minutes', 'matches', 'mv_start_eur', 'mv_end_eur']:
    s = pd.to_numeric(A[c], errors='coerce')
    s = s[s > 0] if c in ('height', 'weight') else s
    P('     %-14s n=%-5d  min %10.1f  p05 %10.1f  median %10.1f  p95 %10.1f  max %12.1f'
      % (c, s.notna().sum(), s.min(), s.quantile(.05), s.median(), s.quantile(.95), s.max()))
P('')
P('     implausibility screens (pooled single-season development, n=%d):' % len(A))
mn, mt = pd.to_numeric(A.minutes, errors='coerce'), pd.to_numeric(A.matches, errors='coerce')
hh, ww = pd.to_numeric(A.height, errors='coerce'), pd.to_numeric(A.weight, errors='coerce')
P('       minutes > 120 * matches                 : %d' % int((mn > 120 * mt).sum()))
P('       matches == 0 while minutes > 0           : %d' % int(((mt == 0) & (mn > 0)).sum()))
P('       height outside 150-215 cm (excl. 0)      : %d' % int(((hh > 0) & ~hh.between(150, 215)).sum()))
P('       weight outside 50-110 kg (excl. 0)       : %d' % int(((ww > 0) & ~ww.between(50, 110)).sum()))
P('       BMI outside 17-30 (both valid)           : %d'
  % int((((ww > 0) & (hh > 0)) & ~(ww / (hh / 100) ** 2).between(17, 30)).sum()))
P('       mv_end_eur == 0                          : %d'
  % int((pd.to_numeric(A.mv_end_eur, errors='coerce') == 0).sum()))
P('       age outside 15-45                        : %d'
  % int((~pd.to_numeric(A.age, errors='coerce').between(15, 45)).sum()))

P('\nA.5  MARKET VALUE - WHAT THE MISSINGNESS IS')
P('     mv is resolved from the Transfermarkt valuation series inside a dated window.')
P('     A null therefore means "no valuation resolved in that window", never "worth zero".')
for fam in FAM:
    for st in ('single', 'multi'):
        c1 = 'mv_start_eur' if st == 'single' else 'mv_start_eur_s1'
        c2 = 'mv_end_eur' if st == 'single' else 'mv_end_eur_s1'
        tot = [0, 0, 0]
        for pos in POS:
            d = load(fam, pos, st, ['split', c1, c2])
            tot[0] += int(d[c1].notna().sum()); tot[1] += int(d[c2].notna().sum()); tot[2] += len(d)
        P('     %-18s %-6s  mv_start %.4f   mv_end %.4f   (n=%d)'
          % (fam, st, tot[0] / tot[2], tot[1] / tot[2], tot[2]))
P('     both present (needed for a within-season change): computed per cell below')
for fam in FAM:
    for pos in POS:
        d = load(fam, pos, 'single', ['split', 'mv_start_eur', 'mv_end_eur'])
        both = float((d.mv_start_eur.notna() & d.mv_end_eur.notna()).mean())
        P('       %-18s %-4s single  both present %.4f' % (fam, pos, both))

pd.DataFrame(rowsA + rowsB).to_csv(os.path.join(OUT, 'quality_coverage_detail.csv'),
                                   index=False, encoding='utf-8-sig')
open(os.path.join(OUT, '_partA.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n--- PART A written ---')
