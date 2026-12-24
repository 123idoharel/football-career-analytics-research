# -*- coding: utf-8 -*-
"""Independent coverage/validity/reliability review on the market-value and
destination-performance populations.  READ-ONLY."""
import os
import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
STG = os.path.join(BASE, 'research', 'academic_research', 'full_research',
                   'feature_engineering', 'stage_01_data_construction')
OUT = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering',
                   'stage_02_classical', 'career_classification', 'evidence')
L = []


def P(*a):
    s = ' '.join(str(x) for x in a)
    L.append(s)
    print(s)


POS = ['GK', 'DEF', 'MID', 'FWD']


def dev(fam, pos, st, cols=None):
    f = os.path.join(STG, 'data', fam, '%s_%s.parquet' % (pos, st))
    d = pd.read_parquet(f, columns=cols) if cols else pd.read_parquet(f)
    return d[d.split == 'development'].copy()


P('=' * 108)
P('BROADER-POPULATION RAW FIELD REVIEW - market_value and destination_performance')
P('Development split. Independent of the classification findings.')
P('=' * 108)

# ================================================================== 1 population scale
P('\n1. POPULATION SCALE AND COMPETITION SCOPE')
P('   %-26s %-8s %9s %9s %8s %7s' % ('objective', 'setting', 'dev rows', 'players',
                                     'comps', 'tiers'))
scope = {}
for fam, cc in (('classification_A', 'comp'), ('classification_B', 'comp'),
                ('market_value', 'comp'), ('destination_performance', 'comp_s')):
    for st in ('single', 'multi'):
        n = p = 0
        comps, tiers = set(), set()
        for pos in POS:
            c = cc if st == 'single' or fam != 'market_value' else cc + '_s1'
            try:
                d = dev(fam, pos, st, ['pid', 'split', c,
                                       'tier' if fam != 'destination_performance' else 'tier_s']
                        if st == 'single' else ['pid', 'split'])
            except Exception:
                d = dev(fam, pos, st, ['pid', 'split'])
            n += len(d)
            p += d.pid.nunique()
            if c in d.columns:
                comps |= set(d[c].dropna().unique())
            tc = 'tier' if 'tier' in d.columns else ('tier_s' if 'tier_s' in d.columns else None)
            if tc:
                tiers |= set(pd.to_numeric(d[tc], errors='coerce').dropna().unique())
        scope[(fam, st)] = (n, comps, tiers)
        P('   %-26s %-8s %9s %9s %8s %7s'
          % (fam, st, format(n, ',d').replace(',', ' '), format(p, ',d').replace(',', ' '),
             len(comps) or '-', ('%g-%g' % (min(tiers), max(tiers))) if tiers else '-'))

# ================================================================== 2 static coverage by tier
P('\n2. STATIC PHYSICAL AND NATIONALITY FIELDS - VALID COVERAGE BY TIER')
P('   Combined Data writes 0 for an unknown height or weight, so valid = (> 0).')
P('   Classification covered 8 competitions in tiers 1-2 only; these populations go to tier 8.')
P('')
rows = []
for fam, tcol in (('market_value', 'tier'), ('destination_performance', 'tier_s')):
    frames = []
    for pos in POS:
        cols = ['split', 'height', 'weight', 'foot', 'birth_country', 'passport_country', tcol]
        d = dev(fam, pos, 'single', cols)
        d['pos'] = pos
        frames.append(d)
    A = pd.concat(frames, ignore_index=True)
    A['t'] = pd.to_numeric(A[tcol], errors='coerce')
    P('   --- %s (single, development, n=%d) ---' % (fam, len(A)))
    P('   %-6s %8s %9s %9s %8s %9s %10s'
      % ('tier', 'n', 'height>0', 'weight>0', 'foot', 'birth', 'passport'))
    for t in sorted(A.t.dropna().unique()):
        s = A[A.t == t]
        r = dict(objective=fam, tier=t, n=len(s),
                 height=float((pd.to_numeric(s.height, errors='coerce') > 0).mean()),
                 weight=float((pd.to_numeric(s.weight, errors='coerce') > 0).mean()),
                 foot=float(s.foot.notna().mean()),
                 birth=float(s.birth_country.notna().mean()),
                 passport=float(s.passport_country.notna().mean()))
        rows.append(r)
        P('   %-6g %8d %9.4f %9.4f %8.4f %9.4f %10.4f'
          % (t, len(s), r['height'], r['weight'], r['foot'], r['birth'], r['passport']))
    s = A
    P('   %-6s %8d %9.4f %9.4f %8.4f %9.4f %10.4f'
      % ('ALL', len(s), float((pd.to_numeric(s.height, errors='coerce') > 0).mean()),
         float((pd.to_numeric(s.weight, errors='coerce') > 0).mean()),
         float(s.foot.notna().mean()), float(s.birth_country.notna().mean()),
         float(s.passport_country.notna().mean())))
    P('')
pd.DataFrame(rows).to_csv(os.path.join(OUT, 'broad_population_coverage_by_tier.csv'),
                          index=False, encoding='utf-8-sig')

# ================================================================== 3 nationality redundancy
P('\n3. DOES THE birth_country REDUNDANCY HOLD ON THE BROADER POPULATION?')
P('   Classification: birth_country == first element of passport_country on 1.0000 of rows.')
P('')
import ast


def parse(s):
    try:
        v = ast.literal_eval(str(s).strip('"'))
        return [str(x).strip() for x in v] if isinstance(v, list) else [str(v)]
    except Exception:
        return []


for fam in ('market_value', 'destination_performance'):
    for pos in POS:
        d = dev(fam, pos, 'single', ['split', 'birth_country', 'passport_country'])
        b = d.birth_country.astype(str).str.strip("'\" ")
        pp = d.passport_country.apply(parse)
        first = pp.apply(lambda v: v[0] if v else '')
        P('   %-26s %-4s n=%-6d  parse ok %.4f  birth==first %.4f  birth in list %.4f  '
          'passport distinct %d'
          % (fam, pos, len(d), float((pp.apply(len) > 0).mean()), float((b == first).mean()),
             float(np.mean([x in v for x, v in zip(b, pp)])), int(d.passport_country.nunique())))

# ================================================================== 4 market value temporal
P('\n4. MARKET VALUE - THE ANCHOR, AND WHAT mv_end_eur / mv_start_eur ARE')
P('   The market-value prediction cutoff is the ANCHOR, not a season end.')
P('')
for pos in POS:
    d = dev('market_value', pos, 'single',
            ['split', 'mv_anchor_eur', 'mv_anchor_date', 'mv_end_eur', 'mv_start_eur',
             'mv_start_eur_anchor', 'season_end', 'mv_anchor_season_end'])
    ad = pd.to_datetime(d.mv_anchor_date)
    P('   %-4s n=%-6d  anchor non-null %.4f | mv_end == anchor %.4f | mv_end non-null %.4f | '
      'mv_start non-null %.4f | mv_start_anchor non-null %.4f'
      % (pos, len(d), float(d.mv_anchor_eur.notna().mean()),
         float((d.mv_anchor_eur == d.mv_end_eur).mean()), float(d.mv_end_eur.notna().mean()),
         float(d.mv_start_eur.notna().mean()), float(d.mv_start_eur_anchor.notna().mean())))
P('')
d = dev('market_value', 'MID', 'single',
        ['split', 'mv_anchor_date', 'season_end', 'mv_start_eur', 'mv_end_eur',
         'mv_anchor_eur', 'mv_start_eur_anchor'])
ad = pd.to_datetime(d.mv_anchor_date)
se = pd.to_datetime(d.season_end)
P('   MID: anchor_date - season_end (days)  min %d  p05 %d  median %d  p95 %d  max %d'
  % ((ad - se).dt.days.min(), (ad - se).dt.days.quantile(.05), (ad - se).dt.days.median(),
     (ad - se).dt.days.quantile(.95), (ad - se).dt.days.max()))
P('   -> mv_end_eur IS the anchor valuation on ~99%% of rows: the same number under two names.')
P('      mv_start_eur_anchor is the start-of-window partner of the anchor and is the')
P('      temporally correct "season start" value for this objective.')

# ================================================================== 5 destination temporal
P('\n5. DESTINATION PERFORMANCE - PRE-TRANSFER INFORMATION versus DESTINATION CONTEXT')
P('   The prediction cutoff is `transfer_cutoff`.')
P('')
P('   %-4s %-7s %8s %12s %11s %12s %12s' % ('pos', 'setting', 'dev rows', 'src ends AFTER',
                                            'cross_cal', 'mv_pre nn', 'mv_src_end nn'))
for pos in POS:
    for st in ('single', 'multi'):
        d = dev('destination_performance', pos, st,
                ['split', 'transfer_cutoff', 'season_end_s', 'cross_calendar',
                 'mv_pre_transfer_eur', 'mv_source_season_end_eur'])
        tc = pd.to_datetime(d.transfer_cutoff)
        se = pd.to_datetime(d.season_end_s)
        bad = se > tc
        P('   %-4s %-7s %8d %7d (%.4f) %11.4f %12.4f %12.4f'
          % (pos, st, len(d), int(bad.sum()), float(bad.mean()), float(d.cross_calendar.mean()),
             float(d.mv_pre_transfer_eur.notna().mean()),
             float(d.mv_source_season_end_eur.notna().mean())))
P('')
d = dev('destination_performance', 'MID', 'single',
        ['split', 'transfer_cutoff', 'season_end_s', 'mv_pre_transfer_eur',
         'mv_pre_transfer_lag_days', 'mv_source_season_end_eur', 'mv_end_eur', 'mv_start_eur',
         'dst_minutes', 'dst_matches', 'minutes_d', 'ctx_dst_tier', 'ctx_dst_club'])
tc = pd.to_datetime(d.transfer_cutoff)
se = pd.to_datetime(d.season_end_s)
bad = se > tc
P('   MID single: of the %d rows whose SOURCE season ends after the cutoff (%.2f%%),'
  % (int(bad.sum()), 100 * bad.mean()))
P('     mv_end_eur present on %.4f - those valuations are resolved AFTER the prediction cutoff.'
  % float(d.mv_end_eur[bad].notna().mean()))
P('   mv_pre_transfer_eur: non-null %.4f, median lag %.0f days before the cutoff'
  % (float(d.mv_pre_transfer_eur.notna().mean()), d.mv_pre_transfer_lag_days.median()))
P('   mv_end_eur == mv_source_season_end_eur on %.4f of rows'
  % float((d.mv_end_eur == d.mv_source_season_end_eur).mean()))
P('')
P('   The destination-side blocks, which describe the OUTCOME period:')
P('     dst_minutes / dst_matches non-null %.4f / %.4f  - post-transfer exposure, NOT an input'
  % (float(d.dst_minutes.notna().mean()), float(d.dst_matches.notna().mean())))
P('     minutes_d non-null %.4f - the destination season itself' % float(d.minutes_d.notna().mean()))
P('   The ctx_* block, which is destination context KNOWN AT PREDICTION TIME:')
P('     ctx_dst_tier non-null %.4f   ctx_dst_club non-null %.4f'
  % (float(d.ctx_dst_tier.notna().mean()), float(d.ctx_dst_club.notna().mean())))

# ================================================================== 6 exposure / position
P('\n6. EXPOSURE AND POSITION ON THE BROADER POPULATIONS')
for fam, mcol, tcol in (('market_value', 'minutes', 'matches'),
                        ('destination_performance', 'minutes_s', 'matches_s')):
    for pos in POS:
        d = dev(fam, pos, 'single', ['split', mcol, tcol])
        mn = pd.to_numeric(d[mcol], errors='coerce')
        mt = pd.to_numeric(d[tcol], errors='coerce')
        P('   %-26s %-4s n=%-6d  %s>0 %.4f  %s>0 %.4f  min %s %.0f  minutes>120*matches %d'
          % (fam, pos, len(d), mcol, float((mn > 0).mean()), tcol, float((mt > 0).mean()),
             mcol, mn.min(), int((mn > 120 * mt).sum())))
P('')
for pos in POS:
    d = dev('destination_performance', pos, 'single', ['split', 'pos_primary_s', 'pos_source'])
    P('   destination pos_primary_s  %-4s non-null %.4f  distinct %d'
      % (pos, float(d.pos_primary_s.notna().mean()), int(d.pos_primary_s.nunique())))

open(os.path.join(OUT, 'BROAD_POPULATION_REVIEW.txt'), 'w', encoding='utf-8').write(
    '\n'.join(L) + '\n')
print('\nwritten')
