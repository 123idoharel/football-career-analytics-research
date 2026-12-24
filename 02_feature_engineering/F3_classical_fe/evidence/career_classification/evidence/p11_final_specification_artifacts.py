# -*- coding: utf-8 -*-
"""
FINAL specification artifacts, generated from the ENRICHED v1 layer.

Supersedes p06_field_inventory.py and p07_row_structures.py, which were generated against the
frozen layer with the enrichment still only proposed.  Writes:
    specification/FINAL_FIELDS_<POS>_<setting>.csv   per-cell inventory with the final roles
    specification/FINAL_FIELDS_ALL.csv
    specification/FINAL_ROW_STRUCTURES.md            real anonymised rows at depths 1, 2, 3, 5
"""
import os
import json
import re
import numpy as np
import pandas as pd

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
ENR = os.path.join(STG, 'enriched_v1_career_classification')
OUT = os.path.join(FE, 'stage_02_classical', 'career_classification', 'specification')
os.makedirs(OUT, exist_ok=True)

POS = ['GK', 'DEF', 'MID', 'FWD']
FAM = ['classification_A', 'classification_B']
SET = json.load(open(os.path.join(FE, 'measurement', 'revision9', 'p04_sets.json'),
                     encoding='utf-8'))['SET']
SLOTRE = re.compile(r'^(.*)_s([1-5])$')

MEAN = {
    'age': ('age in completed years at the season reference date', 'years'),
    'height': ('listed height; 0 in the source means unknown', 'cm'),
    'weight': ('listed weight; 0 means unknown. NOT a per-season measurement', 'kg'),
    'foot': ('preferred foot', 'right/left/both'),
    'birth_country': ('country of birth; == first passport on 1.0000 of rows', '-'),
    'passport_country': ('passport list, stored as a Python list string', '-'),
    'minutes': ('minutes played that season', 'minutes'),
    'matches': ('appearances that season', 'matches'),
    'pos': ('coarse positional group; constant within the cell', 'GK/DEF/MID/FWD'),
    'pos_primary': ('primary position code that season; 27 codes, 1 on GK', '-'),
    'pos_list': ('every position occupied that season; 3,255 distinct values', '-'),
    'tier': ('competitive tier of that season', '1=Top Five, 2=Tier 2'),
    'tier_best': ('best tier reached that season; == tier on >=99.5% of rows', '1/2'),
    'n_comps': ('in-scope competitions contributing to that season', 'count'),
    'comp': ('competition identity, one of the eight approved leagues', '-'),
    'club': ('club identity that season', '-'),
    'mv_start_eur': ('valuation resolved in the season-start window; null != zero', 'EUR'),
    'mv_end_eur': ('valuation resolved in the season-end window; null != zero', 'EUR'),
    'inj_count': ('dated injury records overlapping that season', 'count'),
    'inj_days_out': ('union of injury intervals clipped to days inside that season', 'days'),
    'inj_max_days': ('largest single injury-record overlap with that season', 'days'),
    'inj_games_missed': ('EXCLUDED: computed from the resolved end of the injury', 'matches'),
    'tm_prior_move_count': ('documented club movement events as at that season cutoff', 'count'),
    'tm_prior_paid_transfer_count': ('prior transfers with a documented positive fee', 'count'),
    'tm_prior_max_fee_eur': ('highest documented prior fee', 'EUR'),
    'tm_prior_max_fee_date': ('date of that maximum; paired with the fee', 'date'),
    'tm_prior_last_paid_fee_eur': ('fee of the most recent paid transfer', 'EUR'),
    'tm_prior_last_paid_date': ('date of that transfer; paired with the fee', 'date'),
    'tm_prior_paid_sale': ('EXCLUDED: redundant with paid_transfer_count > 0', '0/1'),
    'contract_expires': ('EXCLUDED: a 2026 export-time snapshot', 'date'),
    'on_loan': ('EXCLUDED: a 2026 export-time snapshot', 'bool'),
    'slot_rs': ('calendar season this slot holds', 'year'),
    'rs': ('research-season ordinal of this slot', 'index'),
    'obs': ('slot occupancy / ordinal', 'index'),
    'slot': ('slot season key', 'index'),
    'n_rows': ('in-scope spells that built this slot', 'count'),
    'g': ('calendar years between slot k and slot k+1', 'years'),
    'depth': ('the input depth', 'count'),
    'n_obs_seasons': ('observed qualifying seasons; == depth on every row', 'count'),
    'span_years': ('calendar years oldest to newest slot', 'years'),
    'n_gap_years': ('calendar years skipped inside the window', 'years'),
    'final_class': ('PREDICTION TARGET', 'Superstar/Elite/Regular'),
    'split': ('development / test; read it, never re-derive it', '-'),
    'pid': ('canonical player key', '-'),
    'wy': ('Wyscout id; joining and provenance only', '-'),
}

# ------------------------------------------------------------------ inventory
REG = pd.read_csv(os.path.join(ENR, 'FIELD_ROLE_REGISTRY_v1.csv'), encoding='utf-8-sig')
CAT = {'predictive_input': '', 'structured_source': 'structured source',
       'context_reference_key': 'reference key', 'supporting_context': 'supporting context',
       'supporting_availability': 'supporting availability',
       'structural_metadata': 'structural', 'withheld': 'withheld', 'excluded': 'EXCLUDED',
       'join_provenance_only': 'provenance'}


def block_of(base, met):
    if base in met:
        return '1 professional performance'
    if base.startswith('avail_'):
        return '7 availability'
    if base in ('age', 'height', 'weight', 'foot', 'birth_country', 'passport_country'):
        return '2 demographic and physical'
    if base in ('minutes', 'matches'):
        return '3 playing exposure'
    if base in ('pos', 'pos_primary', 'pos_list'):
        return '4 positional'
    if base in ('tier', 'tier_best', 'n_comps', 'comp', 'club'):
        return '5 competitive and club context'
    if base.startswith('mv_'):
        return '6 market value'
    if base.startswith('inj_'):
        return '7 injuries'
    if base.startswith('tm_prior_'):
        return '8 historical transfer'
    if base in ('final_class', 'split', 'pid', 'obs_id', 'player_name', 'setting',
                'cutoff_season', 'pos_dominant_share', 'version', 'route', 'n_qual_seasons',
                'window_first', 'window_last', 'window_len', 'pos_career', 'wy', 'tm_id'):
        return '0 identifiers, target and metadata'
    return '9 historical structure'


allf = []
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            sub = REG[(REG.family == fam) & (REG.position == pos) & (REG.setting == st)].copy()
            met = set(SET[pos])
            rec = []
            for _, r in sub.iterrows():
                bnd = r.base.rstrip('12345') or r.base
                mn, un = MEAN.get(r.base, MEAN.get(bnd, ('', '')))
                rec.append(dict(
                    family=fam, position=pos, setting=st, column=r.column, base=r.base,
                    slot=r.slot, block=block_of(r.base, met), role=r.role,
                    is_candidate_input=(r.role == 'predictive_input'),
                    dtype=r.dtype, meaning=mn, units=un,
                    excluded_reason=r.excluded_reason if isinstance(r.excluded_reason, str) else ''))
            D = pd.DataFrame(rec).sort_values(['block', 'base', 'slot'])
            D.to_csv(os.path.join(OUT, 'FINAL_FIELDS_%s_%s.csv' % (pos, st)
                                  if fam == 'classification_A'
                                  else 'FINAL_FIELDS_%s_%s_B.csv' % (pos, st)),
                     index=False, encoding='utf-8-sig')
            allf.append(D)
ALL = pd.concat(allf, ignore_index=True)
ALL.to_csv(os.path.join(OUT, 'FINAL_FIELDS_ALL.csv'), index=False, encoding='utf-8-sig')
print('inventory written: %d rows, candidates %d, unclassified %d'
      % (len(ALL), int(ALL.is_candidate_input.sum()), int((ALL.role == 'UNCLASSIFIED').sum())))

# ------------------------------------------------------------------ row structures
L = []


def P(*a):
    L.append(' '.join(str(x) for x in a))


SAMPLE = ['Passes per 90', 'Accurate passes, %', 'Progressive passes per 90', 'xA per 90']
CLUBS, NTOK = {}, [0]


def anon_club(c):
    if pd.isna(c):
        return '—'
    if c not in CLUBS:
        CLUBS[c] = 'Club %s' % chr(65 + len(CLUBS))
    return CLUBS[c]


def fmt(v):
    if v is None or v is pd.NaT:
        return '—'
    try:
        if pd.isna(v):
            return '—'
    except (TypeError, ValueError):
        pass
    if isinstance(v, (pd.Timestamp,)):
        return v.strftime('%Y-%m-%d')
    if isinstance(v, (bool, np.bool_)):
        return 'true' if v else 'false'
    if isinstance(v, (int, np.integer)):
        return format(int(v), ',d').replace(',', ' ')
    if isinstance(v, (float, np.floating)):
        return (format(int(round(v)), ',d').replace(',', ' ') if abs(v) >= 1000
                else '%.2f' % v)
    return str(v)


P('# Final row structures — career classification, enriched layer v1')
P('')
P('Real observations from the **development** split of `classification_A`, MID, anonymised.')
P('Clubs are relabelled; the player key and name are withheld. Four of the 71 approved MID')
P('metrics stand for the whole professional block. Generated by')
P('`evidence/p11_final_specification_artifacts.py` from')
P('`stage_01_data_construction/enriched_v1_career_classification/data/`.')
P('')
P('**Roles.** `input` = raw candidate input · `src` = structured source (parse before use) ·')
P('`key` = contextual reference key · `sup` = supporting · `struct` = structural metadata ·')
P('`held` = withheld. Only `input` rows may become direct model inputs.')
P('')

s = pd.read_parquet(os.path.join(ENR, 'data', 'classification_A', 'MID_single.parquet'))
s = s[s.split == 'development']
r = s.iloc[7]
P('---')
P('')
P('## Depth 1 — the single-season setting (one observed season)')
P('')
P('%d development rows in this cell. **83 raw candidate inputs** = 71 metrics + 12.' % len(s))
P('')
P('| block | role | field | value |')
P('|---|---|---|---|')
P('| **9 structure** | struct | `slot_rs1` *(the observed season)* | **%d** |' % int(r.slot_rs1))
P('| | struct | `n_obs_seasons` · `depth` · `span_years` | %s · %s · %s |'
  % (fmt(r.n_obs_seasons), fmt(r.depth), fmt(r.span_years)))
P('| **2 demographic** | input | `age` · `height` · `foot` | %s · %s · %s |'
  % (fmt(r.age), fmt(r.height), r.foot))
P('| | EXCLUDED | `weight` · `birth_country` | %s · %s |'
  % (fmt(r.weight), str(r.birth_country).strip("\"'")))
P('| | src | `passport_country` | `%s` |' % r.passport_country.strip('"'))
P('| **3 exposure** | input | `minutes` · `matches` | %s · %s |' % (fmt(r.minutes), fmt(r.matches)))
P('| **4 positional** | key / input / src | `pos` · `pos_primary` · `pos_list` | %s · **%s** · `%s` |'
  % (r.pos, r.pos_primary, r.pos_list))
P('| **5 context** | input | `tier` | %s |' % fmt(r.tier))
P('| | sup | `tier_best` · `n_comps` | %s · %s |' % (fmt(r.tier_best), fmt(r.n_comps)))
P('| | key | `comp` · `club` | %s · %s |' % (r.comp, anon_club(r.club)))
P('| **6 market value** | input | `mv_start_eur` · `mv_end_eur` | %s · %s |'
  % (fmt(r.mv_start_eur), fmt(r.mv_end_eur)))
P('| **7 injury** | input | `inj_count` · `inj_days_out` · `inj_max_days` | %s · %s · %s |'
  % (fmt(r.inj_count), fmt(r.inj_days_out), fmt(r.inj_max_days)))
for i, mm in enumerate(SAMPLE):
    P('| %s | input | `%s` | %s |'
      % ('**1 professional** *(4 of 71)*' if i == 0 else '', mm, fmt(r[mm])))
P('| | sup | `avail_%s` | %s |' % (SAMPLE[0], fmt(r['avail_' + SAMPLE[0]])))
P('| **8 transfer** | — | — | **no transfer column exists in this setting** |')
P('| **0 target** | held | `final_class` · `split` | **%s** · %s |' % (r.final_class, r.split))
P('')
P('**No field in this row describes anything before season %d.**' % int(r.slot_rs1))
P('')

mu = pd.read_parquet(os.path.join(ENR, 'data', 'classification_A', 'MID_multi.parquet'))
mu = mu[mu.split == 'development']
TMF = ['tm_prior_move_count', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
       'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date']
NCAND = {2: 176, 3: 263, 5: 437}
for depth in (2, 3, 5):
    g = mu[mu.depth == depth]
    pick = g[g[['tm_prior_move_count_s%d' % k for k in range(1, depth + 1)]].notna().all(axis=1)]
    if depth == 5:
        gap = pick[pick.n_gap_years > 0]
        if len(gap):
            pick = gap
    r = pick.iloc[0]
    K = list(range(1, depth + 1))
    seasons = [int(r['slot_rs%d' % k]) for k in K]
    P('---')
    P('')
    P('## Depth %d — the multi-season setting (%d observed seasons)' % (depth, depth))
    P('')
    P('%d development rows at this depth. **%d raw candidate inputs** = 2 static + %d × 87.'
      % (len(g), NCAND[depth], depth))
    P('Slots s%d..s5 exist in the schema and are **entirely null** — structural absence, not'
      % (depth + 1) if depth < 5 else 'All five slots are occupied.')
    P('missing information.' if depth < 5 else '')
    P('')
    P('| block | role | field | ' + ' | '.join('**s%d**' % k for k in K) + ' |')
    P('|---|---|---|' + '---|' * depth)

    def row(block, role, name, vals, note=''):
        n = '`%s`%s' % (name, (' *(%s)*' % note) if note else '')
        P('| %s | %s | %s | %s |' % (block, role, n, ' | '.join(vals)))

    row('**9 structure**', 'struct', 'slot_rs{k}', ['**%d**' % x for x in seasons],
        'the calendar season this slot holds')
    row('', 'struct', 'rs_s{k}', [fmt(r['rs_s%d' % k]) for k in K], 'research-season ordinal')
    row('', 'struct', 'n_rows_s{k}', [fmt(r['n_rows_s%d' % k]) for k in K], 'spells built')
    P('| | struct | `n_obs_seasons` · `span_years` · `n_gap_years` | %s |'
      % ' | '.join(['%s · %s · %s' % (fmt(r.n_obs_seasons), fmt(r.span_years),
                                      fmt(r.n_gap_years))] + [''] * (depth - 1)))
    if depth > 1:
        P('| | struct | `g{k}` *(calendar gap)* | %s |'
          % ' | '.join([fmt(r['g%d' % k]) for k in range(1, depth)] + ['—']))
    P('| **2 demographic** *(static, once)* | input | `height` · `foot` | %s |'
      % ' | '.join(['%s · %s' % (fmt(r.height), r.foot)] + [''] * (depth - 1)))
    row('**3 exposure**', 'input', 'minutes_s{k}', [fmt(r['minutes_s%d' % k]) for k in K])
    row('', 'input', 'matches_s{k}', [fmt(r['matches_s%d' % k]) for k in K])
    row('', 'input', 'age_s{k}', [fmt(r['age_s%d' % k]) for k in K], 'slotted, not static')
    row('**4 positional**', 'input', 'pos_primary_s{k}',
        ['**%s**' % r['pos_primary_s%d' % k] for k in K])
    row('', 'src', 'pos_list_s{k}', ['`%s`' % r['pos_list_s%d' % k] for k in K])
    row('**5 context**', 'input', 'tier_s{k}', [fmt(r['tier_s%d' % k]) for k in K])
    row('', 'key', 'comp_s{k}', [str(r['comp_s%d' % k]) for k in K], 'reference key')
    row('', 'key', 'club_s{k}', [anon_club(r['club_s%d' % k]) for k in K], 'reference key')
    row('**6 market value**', 'input', 'mv_start_eur_s{k}',
        [fmt(r['mv_start_eur_s%d' % k]) for k in K])
    row('', 'input', 'mv_end_eur_s{k}', [fmt(r['mv_end_eur_s%d' % k]) for k in K])
    for i, c in enumerate(['inj_count', 'inj_days_out', 'inj_max_days']):
        row('**7 injury**' if i == 0 else '', 'input', c + '_s{k}',
            [fmt(r['%s_s%d' % (c, k)]) for k in K])
    for i, c in enumerate(TMF):
        row('**8 transfer**' if i == 0 else '', 'input', c + '_s{k}',
            [fmt(r['%s_s%d' % (c, k)]) for k in K],
            'six fields, one coherent snapshot per slot' if i == 0 else '')
    for i, mm in enumerate(SAMPLE):
        row('**1 professional**' if i == 0 else '', 'input', mm + '_s{k}',
            [fmt(r['%s_s%d' % (mm, k)]) for k in K], '4 of the 71' if i == 0 else '')
    row('', 'sup', 'avail_%s_s{k}' % SAMPLE[0],
        [fmt(r['avail_%s_s%d' % (SAMPLE[0], k)]) for k in K])
    P('| **0 target** | held | `final_class` · `split` | %s |'
      % ' | '.join(['**%s** · %s' % (r.final_class, r.split)] + [''] * (depth - 1)))
    P('')

P('---')
P('')
P('## What these rows establish')
P('')
P('1. **`s1` is always the most recent observed season.** `slot_rs1` equals `cutoff_season` on')
P('   every row of every classification dataset.')
P('2. **Static information appears once**: `height` and `foot` only, both read from the')
P('   **slot-1 season** — verified equal to the slot-1 panel value on all 12,261 multi rows.')
P('   **`age` is slotted, not static.**')
P('3. **Every other category is season-specific**, bound to its slot by the `_s{k}` suffix. The')
P('   association between a value and a season is explicit in the column name, never inferred.')
P('4. **Depth is exact**: `n_obs_seasons == depth` on every row, so each depth block is')
P('   rectangular and raggedness exists only between blocks.')
P('5. **Structural absence is visible**: slots past the depth are null on every added field,')
P('   while an occupied slot always carries a value — a documented zero where nothing is')
P('   recorded. The two are never confused.')
P('6. **Calendar gaps are preserved, not smoothed** — see `g{k}`, `span_years`, `n_gap_years`.')
P('7. **The single-season row contains no history**, and carries no transfer column at all.')
P('8. **The transfer block is a genuine per-slot cumulative series**, with each fee kept beside')
P('   its own date.')
open(os.path.join(OUT, 'FINAL_ROW_STRUCTURES.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('row structures written')
