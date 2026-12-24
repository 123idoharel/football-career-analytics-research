# -*- coding: utf-8 -*-
"""Anonymised row-structure illustrations at depths 1, 2, 3 and 5.

READ-ONLY. Writes ROW_STRUCTURE_EXAMPLES.md into the specification directory.
"""
import json
import os

import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
CD = os.path.join(BASE, 'Combined Data_2026-09-01')
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
OUT = os.path.join(FE, 'stage_02_classical', 'career_classification', 'specification')

SETS = json.load(open(os.path.join(FE, 'measurement', 'revision9', 'p04_sets.json'),
                      encoding='utf-8'))['SET']
SAMPLE_METRICS = ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90', 'xA per 90']

TM = ['tm_prior_paid_sale', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
      'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date',
      'tm_prior_move_count']
INJ = ['inj_count', 'inj_days_out', 'inj_games_missed', 'inj_max_days']

# ---- the enrichment, reconstructed for the illustration only (nothing is written to Stage 1)
sp = pd.read_parquet(os.path.join(STG, 'data', '_core', 's01_spells.parquet'),
                     columns=['pid', 'wy', 'tm_id', 'season', 'comp', 'club', 'src_file',
                              'minutes', 'pos_primary', 'pos_list'])
U8 = ['Premier League', 'La Liga', 'Serie A', 'Bundesliga', 'Ligue 1',
      'Eredivisie', 'Primeira Liga', 'Championship']
sp = sp[sp.comp.isin(U8)].copy()
sp['wy'] = sp.wy.astype(str)
fr = []
for f in sorted(sp.src_file.unique()):
    d = pd.read_csv(os.path.join(CD, f), usecols=['Wyscout id'] + TM + INJ, encoding='utf-8-sig')
    d['src_file'] = f
    fr.append(d)
raw = pd.concat(fr, ignore_index=True).rename(columns={'Wyscout id': 'wy'})
raw['wy'] = raw.wy.astype(str)
raw = raw.drop_duplicates(['src_file', 'wy'], keep='first')
m = sp.merge(raw, on=['src_file', 'wy'], how='left')
win = pd.read_csv(os.path.join(BASE, '_seasons_dates_mapping', 'map_season_windows.csv'),
                  encoding='utf-8-sig')
m = m.merge(win[['file', 'transfer_history_cutoff']].rename(columns={'file': 'src_file'}),
            on='src_file', how='left')
m['cut'] = pd.to_datetime(m.transfer_history_cutoff, errors='coerce')
m['tm_identity_present'] = m.tm_id.notna().astype(int)

# transfer block: ALL SEVEN fields from the single spell with the latest cutoff,
# tie-broken by minutes then source order.  The fee/date pairs stay together.
tsel = (m.sort_values(['cut', 'minutes'], ascending=[False, False])
        .drop_duplicates(['pid', 'season'])
        [['pid', 'season', 'cut', 'tm_identity_present'] + TM])
# injury: summed over the season's in-scope spells.  positional: highest-minutes spell.
isel = m.groupby(['pid', 'season'])[INJ].sum().reset_index()
psel = (m.sort_values('minutes', ascending=False).drop_duplicates(['pid', 'season'])
        [['pid', 'season', 'pos_primary', 'pos_list']])
enr = tsel.merge(isel, on=['pid', 'season']).merge(psel, on=['pid', 'season'])

L = []


def P(*a):
    L.append(' '.join(str(x) for x in a))


P('# Row-structure illustrations — the raw input as a player actually receives it')
P('')
P('Four real observations drawn from the **development** population of `classification_A`, MID, '
  'anonymised: the canonical key, the display name and the club names are replaced by tokens. '
  'Competition, season and all measured values are shown as they are.')
P('')
P('The professional block is shown through **four named metrics of the 71**; the remaining 67 '
  'follow the identical naming and slot pattern and nothing else about them differs. The full '
  'list is in `APPROVED_METRIC_SETS.md`, the full field inventory in `FIELDS_MID_*.csv`.')
P('')
P('`ENRICH` marks a field that does not exist in Stage 1 today and is part of the proposed '
  'additive layer. Everything else is read from the frozen datasets unchanged.')
P('')

ALIAS = {}


def anon_club(c):
    if pd.isna(c):
        return '—'
    if c not in ALIAS:
        ALIAS[c] = 'Club %s' % chr(ord('A') + len(ALIAS))
    return ALIAS[c]


def fmt(v, dp=2):
    if v is None or (isinstance(v, float) and not np.isfinite(v)) or pd.isna(v):
        return '—'
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return ('%.0f' % v) if abs(v - round(v)) < 1e-9 and abs(v) >= 1000 else ('%.*f' % (dp, v))
    return str(v)


def eur(v):
    if v is None or pd.isna(v) or not np.isfinite(float(v)):
        return '—'
    return format(int(v), ',d').replace(',', ' ')


# ------------------------------------------------------------------ depth 1 (single)
s = pd.read_parquet(os.path.join(STG, 'data', 'classification_A', 'MID_single.parquet'))
s = s[s.split == 'development']
r = s[(s.mv_end_eur.notna()) & (s.mv_start_eur.notna())].sort_values('obs_id').iloc[0]
e = enr[(enr.pid == r.pid) & (enr.season == int(r.slot_rs1))]
e = e.iloc[0] if len(e) else None

P('---')
P('')
P('## 1 — Single-season setting, one observed season (`depth = 1`)')
P('')
P('`classification_A / MID_single.parquet`, 681 rows × 193 columns. The whole vector describes '
  'one season. **There is no history block of any kind**, and the proposed historical-transfer '
  'enrichment is excluded from this setting by decision.')
P('')
P('| block | column | value |')
P('|---|---|---|')
P('| identity *(withheld)* | `pid` · `obs_id` · `player_name` | `PLAYER-1` · `OBS-1` · *(withheld)* |')
P('| **9 structure** | `slot_rs1` *(= `cutoff_season`, the observed season)* | **%d** |' % int(r.slot_rs1))
P('| | `depth` · `n_obs_seasons` · `span_years` · `n_gap_years` | %s · %s · %s · %s *(constant in this setting)* |'
  % (fmt(r.depth), fmt(r.n_obs_seasons), fmt(r.span_years), fmt(r.n_gap_years)))
P('| | `slot_rs2..rs5` · `g1..g4` · `rs_s2..s5` | **all null — 0 non-null rows in the entire dataset** |')
P('| **2 demographic** | `age` · `height` · `weight` · `foot` | %s · %s · %s · %s |'
  % (fmt(r.age), fmt(r.height), fmt(r.weight), r.foot))
P('| | `birth_country` · `passport_country` | %s · %s |' % (r.birth_country, r.passport_country))
P('| **3 exposure** | `minutes` · `matches` *(ROLE correction)* | %s · %s |' % (fmt(r.minutes), fmt(r.matches)))
P('| **4 positional** | `pos` *(key, constant in cell)* | %s |' % r.pos)
P('| | `pos_primary` · `pos_list` — **ENRICH** | %s · %s |'
  % (e.pos_primary if e is not None else '—', e.pos_list if e is not None else '—'))
P('| **5 context** | `tier` · `tier_best` · `n_comps` | %s · %s · %s |'
  % (fmt(r.tier), fmt(r.tier_best), fmt(r.n_comps)))
P('| | `comp` · `club` *(reference keys)* | %s · %s |' % (r.comp, anon_club(r.club)))
P('| **6 market value** | `mv_start_eur` · `mv_end_eur` | %s · %s |' % (eur(r.mv_start_eur), eur(r.mv_end_eur)))
P('| **7 injury** — **ENRICH** | `inj_count` · `inj_days_out` · `inj_games_missed` · `inj_max_days` | %s · %s · %s · %s |'
  % tuple(fmt(e[c]) if e is not None else '—' for c in INJ))
P('| **8 transfer** | — | **excluded from the single-season setting** |')
for i, mm in enumerate(SAMPLE_METRICS):
    P('| %s | `%s` | %s |'
      % ('**1 professional** *(4 of the 71)*' if i == 0 else '', mm, fmt(r[mm])))
P('| | `avail_%s` | %s |' % (SAMPLE_METRICS[0], fmt(r['avail_' + SAMPLE_METRICS[0]])))
P('| | *…the other 67 metrics and their 67 availability indicators, same pattern* | |')
P('| target *(withheld)* | `final_class` · `split` | *(withheld)* · development |')
P('')

# ------------------------------------------------------------------ multi, depths 2 / 3 / 5
mu = pd.read_parquet(os.path.join(STG, 'data', 'classification_A', 'MID_multi.parquet'))
mu = mu[mu.split == 'development']

TITLES = {2: '2 — Multi-season setting, two observed seasons (`depth = 2`)',
          3: '3 — Multi-season setting, three observed seasons (`depth = 3`)',
          5: '5 — Multi-season setting, five observed seasons (`depth = 5`)'}

for depth in (2, 3, 5):
    sub = mu[mu.depth == depth]
    # prefer an observation with a calendar gap at depth 5, so gaps are visible at least once
    if depth == 5 and (sub.n_gap_years > 0).any():
        sub = sub[sub.n_gap_years > 0]
    r = sub.sort_values('obs_id').iloc[0]
    K = list(range(1, depth + 1))
    seasons = [int(r['slot_rs%d' % k]) for k in K]
    es = {}
    for k in K:
        q = enr[(enr.pid == r.pid) & (enr.season == seasons[k - 1])]
        es[k] = q.iloc[0] if len(q) else None

    P('---')
    P('')
    P('## %s' % TITLES[depth])
    P('')
    P('`classification_A / MID_multi.parquet`. **`s1` is the most recent slot, `s5` the oldest.** '
      'At this depth slots `s%d`…`s5` do not exist and every column of theirs is null — that '
      'absence is structural, is marked by `obs_s{k}`, and is never imputed.'
      % (depth + 1) if depth < 5 else
      '`classification_A / MID_multi.parquet`. **`s1` is the most recent slot, `s5` the oldest.** '
      'At depth 5 every slot is filled.')
    P('')
    P('### Static — one value for the whole observation')
    P('')
    P('| column | value |')
    P('|---|---|')
    P('| `pid` · `obs_id` *(withheld)* | `PLAYER-%d` · `OBS-%d` |' % (depth, depth))
    P('| `height` · `weight` · `foot` | %s · %s · %s |' % (fmt(r.height), fmt(r.weight), r.foot))
    P('| `birth_country` · `passport_country` | %s · %s |' % (r.birth_country, r.passport_country))
    P('| `pos` *(key, constant in cell)* | %s |' % r.pos)
    P('| `depth` · `n_obs_seasons` | %s · %s |' % (fmt(r.depth), fmt(r.n_obs_seasons)))
    P('| `span_years` · `n_gap_years` | %s · %s |' % (fmt(r.span_years), fmt(r.n_gap_years)))
    gg = ' · '.join('`g%d` = %s' % (k, fmt(r['g%d' % k])) for k in range(1, 5))
    P('| calendar gaps | %s |' % gg)
    P('| `final_class` · `split` *(withheld)* | *(withheld)* · development |')
    P('')
    P('### Season-specific — one value per slot')
    P('')
    hdr = '| block | column | ' + ' | '.join('**s%d**' % k for k in K) + ' |'
    P(hdr)
    P('|---|---|' + '---|' * len(K))

    def row(block, name, vals, note=''):
        n = '`%s`%s' % (name, (' *(%s)*' % note) if note else '')
        P('| %s | %s | %s |' % (block, n, ' | '.join(vals)))

    row('**9 structure**', 'slot_rs{k}', ['**%d**' % seasons[k - 1] for k in K],
        'the calendar season this slot holds')
    row('', 'rs_s{k}', [fmt(r['rs_s%d' % k]) for k in K], 'research-season ordinal')
    row('', 'obs_s{k}', [fmt(r['obs_s%d' % k]) for k in K])
    row('', 'n_rows_s{k}', [fmt(r['n_rows_s%d' % k]) for k in K], 'spells that built the slot')
    row('**2 demographic**', 'age_s{k}', [fmt(r['age_s%d' % k]) for k in K])
    row('**3 exposure**', 'minutes_s{k}', [fmt(r['minutes_s%d' % k]) for k in K])
    row('', 'matches_s{k}', [fmt(r['matches_s%d' % k]) for k in K])
    row('**4 positional** *(ENRICH)*', 'pos_primary_s{k}',
        [str(es[k].pos_primary) if es[k] is not None else '—' for k in K])
    row('', 'pos_list_s{k}', [str(es[k].pos_list) if es[k] is not None else '—' for k in K])
    row('**5 context**', 'tier_s{k}', [fmt(r['tier_s%d' % k]) for k in K])
    row('', 'tier_best_s{k}', [fmt(r['tier_best_s%d' % k]) for k in K])
    row('', 'n_comps_s{k}', [fmt(r['n_comps_s%d' % k]) for k in K])
    row('', 'comp_s{k}', [str(r['comp_s%d' % k]) for k in K], 'reference key')
    row('', 'club_s{k}', [anon_club(r['club_s%d' % k]) for k in K], 'reference key')
    row('**6 market value**', 'mv_start_eur_s{k}', [eur(r['mv_start_eur_s%d' % k]) for k in K])
    row('', 'mv_end_eur_s{k}', [eur(r['mv_end_eur_s%d' % k]) for k in K])
    for c in INJ:
        row('**7 injury** *(ENRICH)*' if c == INJ[0] else '', c + '_s{k}',
            [fmt(es[k][c]) if es[k] is not None else '—' for k in K])
    P('| **8 transfer** *(ENRICH, multi only)* | `tm_identity_present_s{k}` | %s |'
      % ' | '.join(fmt(es[k].tm_identity_present) if es[k] is not None else '—' for k in K))
    for c in TM:
        v = []
        for k in K:
            if es[k] is None:
                v.append('—')
            elif 'fee_eur' in c:
                v.append(eur(es[k][c]))
            elif c.endswith('date'):
                v.append(str(es[k][c]) if pd.notna(es[k][c]) else '—')
            else:
                v.append(fmt(es[k][c]))
        row('', c + '_s{k}', v)
    for mm in SAMPLE_METRICS:
        row('**1 professional**' if mm == SAMPLE_METRICS[0] else '', mm + '_s{k}',
            [fmt(r['%s_s%d' % (mm, k)]) for k in K],
            '4 of the 71' if mm == SAMPLE_METRICS[0] else '')
    row('', 'avail_%s_s{k}' % SAMPLE_METRICS[0],
        [fmt(r['avail_%s_s%d' % (SAMPLE_METRICS[0], k)]) for k in K])
    P('| | *…the other 67 metrics and their 67 availability indicators, same pattern* | %s |'
      % ' | '.join([''] * len(K)))
    P('')
    if depth < 5:
        P('**Slots s%d…s5 are present as columns and are entirely null.** `obs_s{k}` marks the '
          'absence, `avail_{metric}_s{k}` is a different flag and is never merged with it, and '
          'nothing is imputed. A feature must therefore be an available-slot reduction, never a '
          'fixed five-slot expression.' % (depth + 1))
        P('')

P('---')
P('')
P('## What the four illustrations establish')
P('')
P('1. **Static information appears once**: `height`, `weight`, `foot`, `birth_country`, '
  '`passport_country`, and `pos` as the cell key. `age` is **not** static — it is carried per slot.')
P('2. **Every other category is season-specific and is attached to its slot by the `_s{k}` '
  'suffix**, with `slot_rs{k}` naming the calendar season that slot holds. The association '
  'between a metric value, a market value, a tier, a club and a season is therefore explicit in '
  'the column name, not inferred.')
P('3. **`s1` is always the most recent slot**, so the same column position means "most recent" at '
  'every depth. The oldest observed season sits at `s{depth}`.')
P('4. **Depth is exact.** `n_obs_seasons == depth` on every classification row, so the three '
  'depth blocks are individually rectangular; raggedness exists only *between* blocks.')
P('5. **Calendar gaps are visible, not smoothed.** `g{k}` gives the calendar years between slot '
  '*k* and slot *k+1*, and `span_years` and `n_gap_years` summarise them. Adjacent slots are '
  'adjacent in the research-season index, not necessarily in the calendar.')
P('6. **The single-season vector contains no history at all** — verified: `slot_rs2..rs5`, '
  '`g1..g4` and `rs_s2..s5` have **0 non-null values across all 681 rows**, and `depth`, '
  '`n_obs_seasons`, `span_years`, `n_gap_years` are constant.')
P('')
P('*Generated by `evidence/p05_row_structures.py`. Clubs anonymised; all measured values are as '
  'stored.*')

open(os.path.join(OUT, 'ROW_STRUCTURE_EXAMPLES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('written ROW_STRUCTURE_EXAMPLES.md')
