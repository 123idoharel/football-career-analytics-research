# -*- coding: utf-8 -*-
"""Quality review part C - the reconsidered fields in depth, and the availability flags."""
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


def dev(fam, pos, st, cols=None):
    f = os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st))
    d = pd.read_parquet(f, columns=cols) if cols else pd.read_parquet(f)
    return d[d.split == 'development'].copy()


P('=' * 104)
P('PART C - THE RECONSIDERED FIELDS, AND THE AVAILABILITY INDICATORS')
P('=' * 104)

# =============================================================== C.1 height / weight
P('\nC.1  height AND weight - IS THE VALUE CONTEMPORANEOUS WITH THE SEASON?')
P('     Test: a player observed in >=3 distinct calendar seasons. Real adult weight moves')
P('     a few kg a year; adult height does not move at all. If both are near-constant AND')
P('     vary at the same rate, the variation is source revision, not measurement.')
sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['pid', 'wy', 'season', 'comp', 'src_file', 'age'])
sp = sp[sp.comp.isin(U8)].copy()
sp['wy'] = sp.wy.astype(str)
fr = []
for f in sorted(sp.src_file.unique()):
    d = pd.read_csv(os.path.join(CD, f), usecols=['Wyscout id', 'Height', 'Weight', 'Foot'],
                    encoding='utf-8-sig')
    d['src_file'] = f
    fr.append(d)
raw = pd.concat(fr, ignore_index=True).rename(columns={'Wyscout id': 'wy'})
raw['wy'] = raw.wy.astype(str)
raw = raw.drop_duplicates(['src_file', 'wy'], keep='first')
m = sp.merge(raw, on=['src_file', 'wy'], how='left')
P('')
P('     Combined Data writes 0 for an unknown height or weight, so "non-null" is not')
P('     coverage. On the %d in-scope spells:' % len(m))
P('       Height == 0 : %d (%.4f)   Weight == 0 : %d (%.4f)   either null: %d'
  % (int((m.Height == 0).sum()), float((m.Height == 0).mean()),
     int((m.Weight == 0).sum()), float((m.Weight == 0).mean()),
     int(m.Height.isna().sum() + m.Weight.isna().sum())))
mz = m[(m.Height > 0) & (m.Weight > 0)].copy()
ns = mz.groupby('pid')['season'].nunique()
mm = mz[mz.pid.isin(ns[ns >= 3].index)]
P('')
P('     excluding the placeholder zeros, players in >=3 distinct seasons: %d (%d spells)'
  % (mm.pid.nunique(), len(mm)))
for c in ('Height', 'Weight'):
    nd = mm.groupby('pid')[c].nunique()
    sub = mm[mm.pid.isin(nd[nd > 1].index)]
    rng = sub.groupby('pid')[c].agg(lambda s: s.max() - s.min())
    P('       %-7s constant across all his seasons: %.4f   varies: %.4f   '
      'when it varies, range median %.1f  p95 %.1f  max %.1f'
      % (c, float((nd == 1).mean()), float((nd > 1).mean()),
         rng.median(), rng.quantile(.95), rng.max()))
P('')
young = mm.groupby('pid')['age'].min()
for c in ('Height', 'Weight'):
    nd = mm.groupby('pid')[c].nunique()
    v = nd > 1
    P('       %-7s varies for %.4f of players aged <=19 at some observed season, '
      'and %.4f of those always >=20'
      % (c, float(v[young.reindex(v.index) <= 19].mean()),
         float(v[young.reindex(v.index) >= 20].mean())))
P('')
P('     Reading: adult height cannot change, so every Height change is a source revision.')
P('     Weight changes at a similar rate and with a similar age pattern, so the Weight')
P('     series is not a per-season measurement either. Both behave as ONE value per player,')
P('     revised occasionally, and carried unchanged into every season file.')

# =============================================================== C.2 nationality
P('\nC.2  birth_country AND passport_country')
P('     Stage 1 stores both as the Python repr of the source value, so passport_country is')
P('     the string of a LIST, e.g. "[\'Angola\', \'Portugal\']", and birth_country carries')
P('     its own quote characters.')
P('')
rows = []
for fam in FAM:
    for pos in POS:
        d = dev(fam, pos, 'single', ['split', 'birth_country', 'passport_country'])
        b = d.birth_country.astype(str).str.strip("'\" ")
        pl = d.passport_country.astype(str)

        def parse(s):
            try:
                v = ast.literal_eval(s.strip('"'))
                return [str(x).strip() for x in v] if isinstance(v, list) else [str(v)]
            except Exception:
                return []
        pp = pl.apply(parse)
        ok = pp.apply(len) > 0
        n_p = pp.apply(len)
        firstp = pp.apply(lambda v: v[0] if v else '')
        rows.append(dict(cell='%s/%s' % (fam[-1], pos), n=len(d),
                         b_uq=int(b.nunique()), p_raw_uq=int(pl.nunique()),
                         p_parsed_uq=int(len(set([x for v in pp for x in v]))),
                         parse_ok=float(ok.mean()), one_pass=float((n_p == 1).mean()),
                         b_eq_first=float((b == firstp).mean()),
                         b_in_p=float(np.mean([x in v for x, v in zip(b, pp)]))))
R = pd.DataFrame(rows)
P('     %-8s %6s %7s %10s %12s %9s %10s %10s' % ('cell', 'n', 'birth uq', 'passp raw uq',
                                                 'passp parsed', 'one pass', 'b==first', 'b in list'))
for _, r in R.iterrows():
    P('     %-8s %6d %7d %10d %12d %9.4f %10.4f %10.4f'
      % (r.cell, r.n, r.b_uq, r.p_raw_uq, r.p_parsed_uq, r.one_pass, r.b_eq_first, r.b_in_p))
P('')
P('     -> birth_country is the first listed passport on %.4f of rows and appears somewhere'
  % R.b_eq_first.mean())
P('        in the passport list on %.4f. As raw categoricals the two are near-duplicates,'
  % R.b_in_p.mean())
P('        and passport_country in its stored form is a list string, not a category.')

# =============================================================== C.3 foot
P('\nC.3  foot')
for fam in FAM:
    for pos in POS:
        d = dev(fam, pos, 'single', ['split', 'foot'])
        vc = d.foot.value_counts(dropna=False)
        P('     %-8s n=%-5d  %s' % ('%s/%s' % (fam[-1], pos), len(d),
                                    '  '.join('%s %d (%.3f)' % (k, v, v / len(d))
                                              for k, v in vc.items())))

# =============================================================== C.4 availability flags
P('\nC.4  METRIC AVAILABILITY INDICATORS - how many actually vary?')
P('     A flag that is constant on a cell carries no information there. Measured on the')
P('     development split of each single-season cell.')
P('')
P('     %-8s %7s %9s %10s %12s %12s' % ('cell', 'n', 'n_flags', 'constant', 'vary <1%',
                                        'vary >=1%'))
for fam in FAM:
    for pos in POS:
        d = dev(fam, pos, 'single')
        fl = [c for c in d.columns if c.startswith('avail_')]
        mn = d[fl].mean()
        const = int(((mn == 1) | (mn == 0)).sum())
        lo = int((((mn > 0) & (mn < 1)) & ((1 - mn) < 0.01)).sum())
        hi = int((((mn > 0) & (mn < 1)) & ((1 - mn) >= 0.01)).sum())
        P('     %-8s %7d %9d %10d %12d %12d'
          % ('%s/%s' % (fam[-1], pos), len(d), len(fl), const, lo, hi))
P('')
P('     the flags that genuinely vary, with their valid share (A/FWD single, the clearest):')
d = dev('classification_A', 'FWD', 'single')
fl = [c for c in d.columns if c.startswith('avail_')]
mn = d[fl].mean().sort_values()
for k, v in mn[mn < 0.999].items():
    P('       %-58s %.4f' % (k.replace('avail_', ''), v))

# =============================================================== C.5 context redundancy
P('\nC.5  tier_best AND n_comps - DO THEY CARRY ANYTHING BEYOND tier?')
P('     Both exist to describe the rare player-season spanning two in-scope competitions.')
P('')
P('     %-8s %6s %12s %12s %9s' % ('cell', 'n', 'tier==best', 'n_comps==1', 'tier uq'))
for fam in FAM:
    for pos in POS:
        d = dev(fam, pos, 'single', ['split', 'tier', 'tier_best', 'n_comps'])
        P('     %-8s %6d %12.4f %12.4f %9d'
          % ('%s/%s' % (fam[-1], pos), len(d), float((d.tier == d.tier_best).mean()),
             float((d.n_comps == 1).mean()), int(d.tier.nunique())))
P('')
for fam in FAM:
    tot = [0, 0]
    for pos in POS:
        c = (['split', 'depth'] + ['tier_s%d' % k for k in range(1, 6)]
             + ['tier_best_s%d' % k for k in range(1, 6)])
        d = dev(fam, pos, 'multi', c)
        for k in range(1, 6):
            o = d[d.depth >= k]
            tot[0] += int((o['tier_s%d' % k] != o['tier_best_s%d' % k]).sum())
            tot[1] += len(o)
    P('     %s multi: tier_best differs from tier on %d of %d occupied slots (%.4f)'
      % (fam, tot[0], tot[1], tot[0] / tot[1]))
P('')
P('     -> on the GK cells both are CONSTANT. Elsewhere they move on under 1.5% of rows.')
P('        They describe how the row was built, not the player.')

open(os.path.join(OUT, '_partC.txt'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('\n--- PART C written ---')
