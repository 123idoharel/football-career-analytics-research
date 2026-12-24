# -*- coding: utf-8 -*-
"""Present the EXISTING destination-performance transfer-observation structure.

Read-only. Writes DESTINATION_TRANSFER_STRUCTURE.md next to the proposal.
Run from the repository root:  python -X utf8 -I <this file>
"""
import os
import re
import json
import pandas as pd
import numpy as np

BASE = os.path.abspath('.')
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
DAT = os.path.join(STG, 'data', 'destination_performance')
OUT = os.path.join(FE, 'DESTINATION_TRANSFER_STRUCTURE.md')
POS = ['GK', 'DEF', 'MID', 'FWD']

L = []
def P(s=''):
    L.append(s)

# ---------------------------------------------------------------- the four blocks
# Descriptor fields that exist with both an _s and a _d form.
DESCRIPTOR = ['season', 'club_key', 'minutes', 'matches', 'minutes_scope', 'matches_scope',
              'n_comps', 'any_in_scope', 'in_scope', 'tier_best', 'club', 'comp', 'tier',
              'fmt', 'season_start', 'season_end', 'src_file', 'pos_primary', 'age', 'wy',
              'club_family', 'club_level', 'win_start', 'win_end', 'win_start_imputed',
              'win_start_is_imputed', 'multi_club_season', 'tm_arrival_date', 'order_time',
              '_ord_source', '_ord_fallback', '_ord3', 'in_scope_repr', 'in_scope_true', 'level']

# Of the _d descriptor, what is KNOWN at the transfer cutoff versus what is an OUTCOME.
DST_KNOWN = ['season_d', 'club_d', 'club_key_d', 'club_family_d', 'club_level_d', 'comp_d',
             'tier_d', 'fmt_d', 'season_start_d', 'season_end_d', 'win_start_d', 'win_end_d',
             'tm_arrival_date_d', 'src_file_d', 'level_d', 'win_start_imputed_d',
             'win_start_is_imputed_d']
DST_OUTCOME = ['minutes_d', 'matches_d', 'minutes_scope_d', 'matches_scope_d', 'n_comps_d',
               'any_in_scope_d', 'in_scope_d', 'tier_best_d', 'pos_primary_d', 'age_d', 'wy_d',
               'multi_club_season_d', 'order_time_d', '_ord_source_d', '_ord_fallback_d',
               '_ord3_d', 'in_scope_repr_d', 'in_scope_true_d']

LINKAGE = ['pid', 'obs_id', 'k', 'gap', 'start_gap_days', 'same_period', 'cross_calendar',
           'arrival_dated', 'rule1_ok', 'within_season_datable', 'transfer_cutoff',
           'transfer_evidence', 'ev_pair', 'ev_in', 'ev_out', 'is_return', 'same_club_family',
           'internal_club_move', 'internal_club_alias_move', 'stratum', 'u3_class',
           'src_order_inferred', 'dst_order_inferred', 'src_order_source', 'dst_order_source',
           'ord_fallback_dependent', 'ord_continuity_contradicts', 'ord_continuity_corroborates',
           'ord_unsupported_or_contradicted', 'src_exposure_pre_cutoff',
           'src_exposure_clubs_counted', 'src_exposure_ok', 'src_season_eligible',
           'in_primary_dataset', 'setting', 'depth', 'depth_src', 'split', 'pos', 'pos_source']

ECON = ['mv_pre_transfer_eur', 'mv_pre_transfer_date', 'mv_pre_transfer_source',
        'mv_pre_transfer_lag_days', 'mv_source_season_end_eur', 'mv_source_season_end_date']

SLOTRE = re.compile(r'^(.*)_s([1-5])$')


def classify(c, st, metrics):
    """Return (block, role) for one column."""
    if c.startswith('avail_y_'):
        return 'TARGET', 'target_availability'
    if c.startswith('y_'):
        return 'TARGET', 'target'
    if c.startswith('ctx_'):
        return 'DERIVED DUPLICATE', 'derived_duplicate'
    if c == 'pos_destination_season':
        return 'OUTCOME', 'outcome_period'
    if c in ('dst_minutes', 'dst_matches'):
        return 'OUTCOME', 'outcome_period'
    if c in DST_OUTCOME:
        return 'OUTCOME', 'outcome_period'
    if c in DST_KNOWN:
        return 'DESTINATION ENVIRONMENT', 'destination_environment'
    if c in LINKAGE:
        return 'TRANSFER LINKAGE', 'transfer_linkage'
    if c in ECON:
        return 'SOURCE (pre-transfer)', 'economic_source'
    if c.endswith('_s') and c[:-2] in DESCRIPTOR:
        return 'SOURCE ENVIRONMENT', 'source_environment'
    m = SLOTRE.match(c)
    base = m.group(1) if m else c
    if base.startswith('avail_'):
        return 'SOURCE (pre-transfer)', 'supporting_availability'
    if base in metrics:
        return 'SOURCE (pre-transfer)', 'professional_metric'
    if base in ('height', 'foot'):
        return 'SOURCE (pre-transfer)', 'static_physical'
    if base in ('weight', 'birth_country'):
        return 'SOURCE (pre-transfer)', 'excluded'
    if base in ('passport_country', 'pos_list'):
        return 'SOURCE (pre-transfer)', 'structured_source'
    if base in ('minutes', 'matches', 'age', 'tier'):
        return 'SOURCE (pre-transfer)', 'non_professional'
    if base in ('mv_end_eur', 'mv_start_eur'):
        return 'SOURCE (pre-transfer)', 'economic_source'
    if base in ('comp', 'club'):
        return 'SOURCE (pre-transfer)', 'context_reference_key'
    if base in ('tier_best', 'n_comps', 'pos_primary'):
        return 'SOURCE (pre-transfer)', 'supporting_context'
    if base in ('player_name',):
        return 'SOURCE (pre-transfer)', 'withheld'
    if base in ('slot', 'obs', 'n_rows', 'n_obs_seasons', 'span_years', 'n_gap_years',
                'g1', 'g2', 'g3', 'g4'):
        return 'STRUCTURE', 'structural_metadata'
    return 'UNCLASSIFIED', 'UNCLASSIFIED'


P('# Destination Performance — the Existing Transfer-Observation Structure')
P('')
P('Generated by `shared_assessment/q01_destination_structure.py` from the **frozen** Stage 1')
P('datasets. Read-only: nothing was rebuilt, and no population, target, split or history setting')
P('was touched.')
P('')
P('---')
P('')

# ---------------------------------------------------------------- observation definition
P('## 1. What one row represents')
P('')
P('One row is **one observed club-to-club transfer** of one player: the pairing of a *source*')
P('player-season (the last season before the move) with a *destination* player-season (the first')
P('season after it), carrying the destination outcome as the prediction target.')
P('')
P('The prediction cutoff is **`transfer_cutoff`**. Everything dated at or before it may inform a')
P('prediction; everything after it is outcome.')
P('')

rows = []
for pos in POS:
    for st in ('single', 'multi'):
        d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)),
                            columns=['split', 'pid', 'obs_id'])
        dv = d[d.split == 'development']
        rows.append((pos, st, len(d), len(dv), int((d.split == 'test').sum()),
                     dv.pid.nunique(), d.obs_id.nunique() == len(d)))
P('| position | setting | rows | development | test | dev players | `obs_id` unique |')
P('|---|---|---:|---:|---:|---:|:--:|')
for r in rows:
    P('| %s | %s | %s | %s | %s | %s | %s |'
      % (r[0], r[1], format(r[2], ',d'), format(r[3], ',d'), format(r[4], ',d'),
         format(r[5], ',d'), 'yes' if r[6] else 'NO'))
P('')

# ---------------------------------------------------------------- the four blocks
P('## 2. The four information blocks that already exist')
P('')
P('Every column in the file falls into exactly one of these. The classification is complete —')
P('the generator asserts zero unclassified columns.')
P('')

MET = {}
for pos in POS:
    c = list(pd.read_parquet(os.path.join(DAT, '%s_single.parquet' % pos)).columns)
    av = set(x[6:] for x in c if x.startswith('avail_'))
    MET[pos] = set(x for x in av if not x.startswith('y_'))   # drop the avail_y_* target flags

summary = {}
for pos in POS:
    for st in ('single', 'multi'):
        cols = list(pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st))).columns)
        cnt = {}
        bad = []
        for c in cols:
            b, r = classify(c, st, MET[pos])
            if b == 'UNCLASSIFIED':
                bad.append(c)
            cnt[(b, r)] = cnt.get((b, r), 0) + 1
        assert not bad, (pos, st, bad[:20])
        summary[(pos, st)] = (cnt, len(cols))

P('### Block totals, MID (the other positions differ only in the metric count)')
P('')
P('| block | role | MID single | MID multi |')
P('|---|---|---:|---:|')
cs, ns = summary[('MID', 'single')]
cm, nm = summary[('MID', 'multi')]
keys = sorted(set(list(cs.keys()) + list(cm.keys())))
order = {'SOURCE (pre-transfer)': 0, 'SOURCE ENVIRONMENT': 1, 'DESTINATION ENVIRONMENT': 2,
         'TRANSFER LINKAGE': 3, 'STRUCTURE': 4, 'DERIVED DUPLICATE': 5, 'TARGET': 6,
         'OUTCOME': 7}
for k in sorted(keys, key=lambda x: (order[x[0]], x[1])):
    P('| %s | `%s` | %d | %d |' % (k[0], k[1], cs.get(k, 0), cm.get(k, 0)))
P('| **total** | | **%d** | **%d** |' % (ns, nm))
P('')

P('### What each block holds')
P('')
P('**SOURCE (pre-transfer)** — the approved raw player information, in exactly the classification')
P('shape. In `single` the professional metrics and the player-season fields are **unsuffixed**')
P('(`Goals per 90`, `minutes`, `age`, `tier`, `mv_end_eur`, `height`, `foot`). In `multi` the same')
P('block is slotted `_s1.._s5`, newest first, with `_s1` the source season.')
P('')
P('**SOURCE ENVIRONMENT** (`*_s`, %d columns) — the source season descriptor from the transfer')
P('pairing: `season_s`, `club_s`, `comp_s`, `tier_s`, `club_key_s`, `club_level_s`, `fmt_s`,')
P('`season_start_s`, `season_end_s`, `win_start_s`, `win_end_s`, `tm_arrival_date_s`.')
P('')
P('**DESTINATION ENVIRONMENT** (%d columns) — the destination league, club and tier, already')
P('present: `comp_d`, `club_d`, `club_key_d`, `club_family_d`, `club_level_d`, `tier_d`, `fmt_d`,')
P('`season_d`, `season_start_d`, `season_end_d`, `win_start_d`, `win_end_d`, `tm_arrival_date_d`.')
P('These mirror the source side field for field.')
P('')
P('**TRANSFER LINKAGE** (%d columns) — what links the two records and separates them in time:')
P('`transfer_cutoff`, `gap`, `start_gap_days`, `same_period`, `cross_calendar`, `arrival_dated`,')
P('`within_season_datable`, `is_return`, `same_club_family`, `internal_club_move`,')
P('`transfer_evidence`, `ev_in`, `ev_out`, `ev_pair`, plus the ordering provenance.')
P('')
P('**TARGET / OUTCOME** — the targets, and everything else describing the destination period.')
P('')
L[:] = [x.replace('(`*_s`, %d columns)' % 0, '') for x in L]  # no-op guard
P('')

# fill the counts in the prose
nsrcenv = cs.get(('SOURCE ENVIRONMENT', 'source_environment'), 0)
ndstenv = cs.get(('DESTINATION ENVIRONMENT', 'destination_environment'), 0)
nlink = cs.get(('TRANSFER LINKAGE', 'transfer_linkage'), 0)
for i, x in enumerate(L):
    L[i] = (x.replace('(`*_s`, %d columns)', '(`*_s`, %d columns)' % nsrcenv)
             .replace('DESTINATION ENVIRONMENT** (%d columns)',
                      'DESTINATION ENVIRONMENT** (%d columns)' % ndstenv)
             .replace('TRANSFER LINKAGE** (%d columns)',
                      'TRANSFER LINKAGE** (%d columns)' % nlink))

# ---------------------------------------------------------------- targets
P('## 3. The prediction targets — 6 for GK, 10 for each outfield group')
P('')
P('These already exist as `y_<metric>` columns. **MEASURED non-null coverage on development rows.**')
P('')
for pos in POS:
    d = pd.read_parquet(os.path.join(DAT, '%s_single.parquet' % pos))
    d = d[d.split == 'development']
    y = [c for c in d.columns if c.startswith('y_')]
    P('**%s — %d targets**' % (pos, len(y)))
    P('')
    P('| target | non-null | min | median | max |')
    P('|---|---:|---:|---:|---:|')
    for c in y:
        v = pd.to_numeric(d[c], errors='coerce')
        P('| `%s` | %.4f | %.2f | %.2f | %.2f |'
          % (c, v.notna().mean(), v.min(), v.median(), v.max()))
    P('')

P('The target is the **observed destination-season value of the metric**, on the same per-90 or')
P('percentage scale as the source-side metric of the same name.')
P('')

# ---------------------------------------------------------------- what exists / what is needed
P('## 4. What already exists, and what enrichment is genuinely necessary')
P('')
P('The `ctx_*` block is **defective**, not merely redundant. It restates raw columns that already')
P('exist, and where it disagrees it is WRONG. MEASURED agreement on MID single development rows:')
P('')
d = pd.read_parquet(os.path.join(DAT, 'MID_single.parquet'))
d = d[d.split == 'development']
pairs = [('ctx_dst_club', 'club_d'), ('ctx_dst_competition', 'comp_d'),
         ('ctx_dst_tier', 'tier_d'), ('ctx_dst_tier_best', 'tier_best_d'),
         ('ctx_dst_club_level', 'club_level_d'), ('ctx_dst_season_format', 'fmt_d'),
         ('ctx_src_competition', 'comp_s'), ('ctx_src_tier', 'tier_s'),
         ('ctx_cross_calendar', 'cross_calendar'), ('ctx_same_club_family', 'same_club_family'),
         ('ctx_is_return', 'is_return'), ('ctx_mv_pre_transfer_eur', 'mv_pre_transfer_eur'),
         ('ctx_age_at_transfer', 'age_s')]
P('| proposed context variable | the raw column it restates | agreement |')
P('|---|---|---:|')
for a, b in pairs:
    if a in d.columns and b in d.columns:
        bo = d[a].notna() & d[b].notna()
        P('| `%s` | `%s` | %.4f |' % (a, b, float((d[a][bo] == d[b][bo]).mean())))
P('| `ctx_tier_change` | `tier_d − tier_s` | %.4f |'
  % float((d.ctx_tier_change == (d.tier_d - d.tier_s)).mean()))
P('| `ctx_within_season` | `same_period` | %.4f |'
  % float((d.ctx_within_season == d.same_period).mean()))
P('')
P('**The disagreements are club-name collisions across countries.** `club_d` Arsenal with `comp_d`')
P('Premier League but `ctx_dst_competition` *Argentina LPF*; Barcelona / La Liga but *Ecuador Liga')
P('Pro*; Everton / Premier League but *Chilean Primera Division*. DECISIVE TEST -- for every')
P('disagreeing row, compared against the PLAYER OWN destination-season record in')
P('`s02_player_seasons` (a player-specific join, no name matching):')
P('')
P('| position | disagreeing | `comp_d` correct | `ctx_dst_competition` correct | `tier_d` correct | `ctx_dst_tier` correct |')
P('|---|---:|---:|---:|---:|---:|')
pan = pd.read_parquet(os.path.join(STG, 'data', '_core', 's02_player_seasons.parquet'),
                      columns=['pid', 'season', 'comp', 'tier'])
pan = pan.rename(columns={'comp': 'pcomp', 'tier': 'ptier'})
for pos in POS:
    dd = pd.read_parquet(os.path.join(DAT, '%s_single.parquet' % pos))
    dd = dd[dd.split == 'development']
    dis = dd[dd.ctx_dst_tier != dd.tier_d][['pid', 'season_d', 'comp_d', 'tier_d',
                                            'ctx_dst_competition', 'ctx_dst_tier']]
    if not len(dis):
        continue
    mm = dis.merge(pan, left_on=['pid', 'season_d'], right_on=['pid', 'season'], how='left')
    ok = mm.pcomp.notna()
    P('| %s | %d | **%.4f** | **%.4f** | **%.4f** | **%.4f** |'
      % (pos, len(dis), float((mm.comp_d[ok] == mm.pcomp[ok]).mean()),
         float((mm.ctx_dst_competition[ok] == mm.pcomp[ok]).mean()),
         float((mm.tier_d[ok] == mm.ptier[ok]).mean()),
         float((mm.ctx_dst_tier[ok] == mm.ptier[ok]).mean())))
P('')
P('`ctx_dst_competition` and `ctx_dst_tier` are wrong on **every** disagreeing row.')
P('')
P('**Conclusion: no destination-side enrichment is necessary, and the authoritative fields are the')
P('`_d` descriptors.** The destination league, club and tier, the source-side equivalents and the')
P('transfer-linkage information are already present as raw columns, and `comp_d` / `tier_d` /')
P('`club_d` are the accurate ones. They are classified as RAW INFORMATION available for feature')
P('engineering -- not excluded for ending in `_d`. The 18 `ctx_*` columns are excluded as')
P('defective. Tier change, contextual relationships and every other derived quantity are left to')
P('destination-specific feature engineering, as instructed.')
P('')
P('The enrichment that **is** genuinely necessary is the same player-side enrichment the other')
P('objectives need, on the source side only:')
P('')
P('| field | present today | needed |')
P('|---|---|---|')
P('| `pos_primary` | **yes** — as `pos_primary_s` / `pos_primary_d` | — |')
P('| `pos_list` | no | add, source side |')
P('| `inj_count`, `inj_days_out`, `inj_max_days` | no | add, source side, both settings |')
P('| six `tm_prior_*` transfer fields | no | add per occupied slot, **multi only** |')
P('')

# ---------------------------------------------------------------- representative rows
YEARCOL = False

def fmt(v, year=False):
    if year and v is not None:
        try:
            return '—' if pd.isna(v) else str(int(v))
        except (TypeError, ValueError):
            return str(v)
    if v is None or v is pd.NaT:
        return '—'
    try:
        if pd.isna(v):
            return '—'
    except (TypeError, ValueError):
        pass
    if isinstance(v, (bool, np.bool_)):
        return str(bool(v))
    if isinstance(v, (int, np.integer)):
        return format(int(v), ',d')
    if isinstance(v, (float, np.floating)):
        f = float(v)
        if abs(f) >= 100000:
            return format(int(round(f)), ',d')
        return ('%.4f' % f).rstrip('0').rstrip('.')
    s = str(v)
    return s if len(s) <= 40 else s[:37] + '...'


def show(pos, st, nmet):
    d = pd.read_parquet(os.path.join(DAT, '%s_%s.parquet' % (pos, st)))
    d = d[d.split == 'development'].reset_index(drop=True)
    if st == 'multi':
        d = d[d.depth >= 3]
    r = d.iloc[len(d) // 3]
    P('### %s / %s — one real development row (player name withheld)' % (pos, st))
    P('')
    P('```')
    P('OBSERVATION   obs_id=%s   pos=%s   setting=%s   split=development'
      % (fmt(r.get('obs_id')), pos, st))
    if st == 'multi':
        P('              depth=%s   n_obs_seasons=%s   span_years=%s   n_gap_years=%s'
          % (fmt(r.get('depth')), fmt(r.get('n_obs_seasons')), fmt(r.get('span_years')),
             fmt(r.get('n_gap_years'))))
    P('')
    P('-- TRANSFER LINKAGE  (what joins the two records and separates them in time)')
    for c in ['transfer_cutoff', 'gap', 'start_gap_days', 'same_period', 'cross_calendar',
              'arrival_dated', 'within_season_datable', 'is_return', 'same_club_family',
              'internal_club_move', 'transfer_evidence', 'ev_in', 'ev_out', 'ev_pair',
              'stratum']:
        if c in d.columns:
            P('   %-26s %s' % (c, fmt(r.get(c))))
    P('')
    P('-- SOURCE ENVIRONMENT  (the season before the move)')
    for c in ['season_s', 'comp_s', 'club_s', 'tier_s', 'tier_best_s', 'club_level_s', 'fmt_s',
              'season_start_s', 'season_end_s', 'win_start_s', 'win_end_s', 'tm_arrival_date_s']:
        if c in d.columns:
            P('   %-26s %s' % (c, fmt(r.get(c), year=c.startswith('season_s') and c == 'season_s')))
    P('')
    P('-- DESTINATION ENVIRONMENT  (known at the cutoff: league, club, tier)')
    for c in ['season_d', 'comp_d', 'club_d', 'tier_d', 'club_level_d', 'club_family_d', 'fmt_d',
              'season_start_d', 'season_end_d', 'tm_arrival_date_d']:
        if c in d.columns:
            P('   %-26s %s' % (c, fmt(r.get(c), year=(c == 'season_d'))))
    P('')
    P('-- SOURCE PLAYER INFORMATION  (pre-transfer; the approved raw inputs)')
    if st == 'single':
        for c in ['age', 'height', 'foot', 'minutes', 'matches', 'tier', 'pos_primary_s',
                  'mv_pre_transfer_eur', 'mv_pre_transfer_date', 'mv_pre_transfer_lag_days',
                  'mv_start_eur', 'mv_end_eur', 'mv_source_season_end_eur']:
            if c in d.columns:
                P('   %-26s %s' % (c, fmt(r.get(c))))
        P('   %-26s (%d approved metrics, first four shown)'
          % ('professional metrics', nmet))
        mets = sorted(MET[pos])[:4]
        for c in mets:
            P('      %-23s %s   [avail=%s]' % (c, fmt(r.get(c)), fmt(r.get('avail_' + c))))
        P('   %-26s %s' % ('(enrichment to add)', 'pos_list, inj_count, inj_days_out, inj_max_days'))
    else:
        for c in ['height', 'foot', 'mv_pre_transfer_eur', 'mv_pre_transfer_lag_days']:
            if c in d.columns:
                P('   %-26s %s   [static / cutoff-side]' % (c, fmt(r.get(c))))
        P('')
        for k in range(1, 6):
            occ = pd.notna(r.get('slot_s%d' % k))
            tag = 'slot %d  season=%s' % (k, fmt(r.get('slot_s%d' % k), year=True))
            if not occ:
                P('   %-26s STRUCTURALLY ABSENT (depth=%s) -> every _s%d field is NULL'
                  % (tag, fmt(r.get('depth')), k))
                continue
            P('   %s' % tag)
            for c in ['minutes', 'matches', 'age', 'tier', 'mv_start_eur', 'mv_end_eur']:
                cc = '%s_s%d' % (c, k)
                if cc in d.columns:
                    P('      %-23s %s' % (cc, fmt(r.get(cc))))
            m0 = sorted(MET[pos])[0]
            P('      %-23s %s   [avail=%s]'
              % (m0 + '_s%d' % k, fmt(r.get(m0 + '_s%d' % k)),
                 fmt(r.get('avail_' + m0 + '_s%d' % k))))
            P('      %-23s (%d metrics in this slot)' % ('...', nmet))
            P('      %-23s %s' % ('(enrichment to add)',
                                  'pos_list, inj_*, 6 tm_prior_* for this slot'))
    P('')
    P('-- TARGETS  (the observed destination-season values -- OUTCOME, never an input)')
    for c in [x for x in d.columns if x.startswith('y_')]:
        P('   %-26s %s' % (c, fmt(r.get(c))))
    P('')
    P('-- OUTCOME-PERIOD INFORMATION  (WITHHELD -- must never reach a model)')
    for c in ['dst_minutes', 'dst_matches', 'minutes_d', 'matches_d', 'n_comps_d',
              'tier_best_d', 'pos_primary_d', 'pos_destination_season', 'multi_club_season_d']:
        if c in d.columns:
            P('   %-26s %s' % (c, fmt(r.get(c))))
    P('```')
    P('')


P('## 5. Representative real rows')
P('')
NMET = {p: len(MET[p]) for p in POS}
show('MID', 'single', NMET['MID'])
show('MID', 'multi', NMET['MID'])
show('GK', 'single', NMET['GK'])

# ---------------------------------------------------------------- temporal checks
P('## 6. Temporal correctness of each block, measured')
P('')
P('| check | GK | DEF | MID | FWD |')
P('|---|---:|---:|---:|---:|')
res = {}
for pos in POS:
    d = pd.read_parquet(os.path.join(DAT, '%s_single.parquet' % pos),
                        columns=['split', 'transfer_cutoff', 'season_end_s', 'season_start_s',
                                 'season_start_d', 'tm_arrival_date_d', 'mv_pre_transfer_eur',
                                 'mv_pre_transfer_lag_days', 'mv_source_season_end_eur'])
    d = d[d.split == 'development']
    tc = pd.to_datetime(d.transfer_cutoff)
    res[pos] = {
        'source season START at or before the cutoff':
            float((pd.to_datetime(d.season_start_s) <= tc).mean()),
        'source season END after the cutoff (the within-season transfers)':
            float((pd.to_datetime(d.season_end_s) > tc).mean()),
        'destination season START at or after the cutoff':
            float((pd.to_datetime(d.season_start_d) >= tc).mean()),
        '`mv_pre_transfer_eur` non-null':
            float(d.mv_pre_transfer_eur.notna().mean()),
        '`mv_pre_transfer_eur` dated at or before the cutoff':
            float((d.mv_pre_transfer_lag_days.dropna() >= 0).mean()),
        '`mv_source_season_end_eur` non-null':
            float(d.mv_source_season_end_eur.notna().mean()),
    }
for k in list(res['GK'].keys()):
    P('| %s | %.4f | %.4f | %.4f | %.4f |'
      % (k, res['GK'][k], res['DEF'][k], res['MID'][k], res['FWD'][k]))
P('')
P('**The one temporal defect.** On 5.7-6.8% of single rows the source season ends *after* the')
P('prediction cutoff. On those rows `mv_source_season_end_eur` and the unsuffixed `mv_end_eur` are')
P('valuations resolved after the move. `mv_pre_transfer_eur` carries no such defect: its lag is')
P('non-negative on every non-null row, so it is dated at or before the cutoff by construction.')
P('')

open(OUT, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print('written: %s  (%d lines)' % (OUT, len(L)))
