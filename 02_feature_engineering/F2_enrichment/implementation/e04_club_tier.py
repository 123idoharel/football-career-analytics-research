# -*- coding: utf-8 -*-
"""
E04 -- ATTACH CLUB TIER TO THE 32 SHARED DATASETS.

WHAT THIS DOES
  Adds exactly one Club Tier per OBSERVED SEASON, plus one additional destination Club Tier on
  transfer observations. Nothing else is written: no minutes-weighted variant, no club count, no
  percentile, no audit column, no alternative tier feature.

  The naming and placement mirror the existing League Tier exactly, which is the precedent in this
  layer:

      League Tier                      Club Tier (added here)
      -------------------------------  ----------------------------------
      tier          (single)           club_tier          predictive_input
      tier_s1..s5   (multi)            club_tier_s1..s5   predictive_input
      tier_d        (destination)      club_tier_d        destination_environment

  destination_performance keeps `tier_s` as a source-environment copy of `tier`; no equivalent
  `club_tier_s` is added, because that would be a duplicate of `club_tier` (they are the same
  season) and the brief forbids extra columns.

OBSERVED-SEASON KEYS -- established by measurement, not assumption (see c02_validate.txt):
      classification_A single   (club,   cutoff_season, comp)
      classification_B single   (club,   slot_rs1,      comp)       <- NOT window_last
      market_value     single   (club,   season,        comp)
      destination      single   (club_s, season_s,      comp_s)  + (club_d, season_d, comp_d)
      A / market_value multi    (club_sN, slot_sN,  comp_sN)
      classification_B multi    (club_sN, slot_rsN, comp_sN)
      destination      multi    slot 1 = (club_s, season_s, comp_s); slots 2-5 = (club_sN, ...)
                                because club_s1 does not exist in that family
  Verified in this layer: slot_s1 == season_s and comp_s1 == comp_s on destination (1.0000), and
  season == slot_s1 == club_s1 == comp_s1 on market_value (1.0000).

SAFETY
  Unavailable Club Tiers are left MISSING (nullable Int8), never imputed. Every file is checked
  before and after the write: row count, the full list and order of pre-existing columns, a hash of
  all pre-existing column VALUES, the split distribution and the target distribution. Any mismatch
  aborts before the next file.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

BASE = os.path.abspath('.')
ENR = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering',
                   'stage_01_data_construction', 'enriched')
DOUT = os.path.join(ENR, 'data')
CTP = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering',
                   'club_tier', 'data', 'club_tier.parquet')
LOG = []
REBUILT = []
POS = ['GK', 'DEF', 'MID', 'FWD']
FAM = ['classification_A', 'classification_B', 'market_value', 'destination_performance']


def P(s=''):
    print(s)
    LOG.append(s)


def head(s):
    P()
    P('=' * 104)
    P(s)
    P('=' * 104)


head('E04 -- ATTACHING CLUB TIER TO THE 32 SHARED DATASETS')

# ---------------------------------------------------------------- the resource
CT = pd.read_parquet(CTP, columns=['club', 'season', 'comp', 'club_tier'])
assert not CT.duplicated(['club', 'season', 'comp']).any(), 'resource key is not unique'
KEY = CT.dropna(subset=['club_tier']).set_index(['club', 'season', 'comp']).club_tier.astype('int8')
assert KEY.index.is_unique, 'lookup index is not unique'
P('   resource: club_tier.parquet -- %s cells, %s carrying a tier'
  % (format(len(CT), ',d'), format(len(KEY), ',d')))
P('   missing Club Tiers are LEFT MISSING (nullable Int8); nothing is imputed.')


def lookup(df, ck, sk, pk):
    """Club Tier for one club reference. A .reindex on a unique index -- never a merge, so a row
    can neither be duplicated nor dropped."""
    idx = pd.MultiIndex.from_arrays([df[ck].astype('object'),
                                     pd.to_numeric(df[sk], errors='coerce').astype('Int64'),
                                     df[pk].astype('object')])
    out = pd.Series(KEY.reindex(idx).to_numpy(), index=df.index, dtype='Float64')
    return out.astype('Int8')


def plan(fam, st, cols):
    """(new column, club col, season col, comp col) for each Club Tier this cell receives."""
    if st == 'single':
        if fam == 'classification_A':
            return [('club_tier', 'club', 'cutoff_season', 'comp')]
        if fam == 'classification_B':
            return [('club_tier', 'club', 'slot_rs1', 'comp')]
        if fam == 'market_value':
            return [('club_tier', 'club', 'season', 'comp')]
        return [('club_tier', 'club_s', 'season_s', 'comp_s'),
                ('club_tier_d', 'club_d', 'season_d', 'comp_d')]
    sk = 'slot_rs%d' if fam == 'classification_B' else 'slot_s%d'
    out = []
    for n in range(1, 6):
        if fam == 'destination_performance' and n == 1:
            out.append(('club_tier_s1', 'club_s', 'season_s', 'comp_s'))
        else:
            out.append(('club_tier_s%d' % n, 'club_s%d' % n, sk % n, 'comp_s%d' % n))
    if fam == 'destination_performance':
        out.append(('club_tier_d', 'club_d', 'season_d', 'comp_d'))
    return out


# ---------------------------------------------------------------- attach
head('ATTACHING, WITH A FULL BEFORE/AFTER INTEGRITY CHECK ON EVERY FILE')
P('   %-26s %-4s %-7s %7s %6s %9s   %s'
  % ('objective', 'pos', 'setting', 'rows', 'added', 'filled', 'integrity'))
P('-' * 104)
SUM = []
for fam in FAM:
    for pos in POS:
        for st in ('single', 'multi'):
            path = os.path.join(DOUT, fam, '%s_%s.parquet' % (pos, st))
            df = pd.read_parquet(path)

            # idempotent: a re-run rebuilds the Club Tier columns from scratch, so the
            # integrity check below always compares the pre-Club-Tier state
            prior = [c for c in df.columns if c.startswith('club_tier')]
            if prior:
                df = df.drop(columns=prior)
                REBUILT.append('%s/%s/%s' % (fam, pos, st))

            before_cols = list(df.columns)
            n_before = len(df)
            # the full value-hash of every pre-existing column, in order
            h_before = int(pd.util.hash_pandas_object(df[before_cols], index=False).sum())
            split_before = df.split.value_counts().sort_index().to_dict() \
                if 'split' in df.columns else {}
            tgt = [c for c in df.columns
                   if c == 'final_class' or (c.startswith('y_') and not c.startswith('avail_y_'))]
            tgt_before = {c: (int(df[c].notna().sum()), float(pd.to_numeric(df[c], errors='coerce')
                                                              .sum(skipna=True))
                              if df[c].dtype.kind in 'ifu' else int(df[c].notna().sum()))
                          for c in tgt}

            spec = plan(fam, st, before_cols)
            for newc, ck, sk, pk in spec:
                assert newc not in df.columns, (fam, pos, st, newc, 'already exists')
                for c in (ck, sk, pk):
                    assert c in df.columns, (fam, pos, st, newc, 'key column absent', c)
                df[newc] = lookup(df, ck, sk, pk)

            assert len(df) == n_before, (fam, pos, st, 'ROW COUNT CHANGED')
            assert list(df.columns)[:len(before_cols)] == before_cols, \
                (fam, pos, st, 'pre-existing columns were reordered')

            tmp = path + '.tmp'
            df.to_parquet(tmp, index=False)
            os.replace(tmp, path)

            # re-read from disk and prove nothing else moved
            chk = pd.read_parquet(path)
            assert len(chk) == n_before, (fam, pos, st, 'row count changed on disk')
            assert list(chk.columns)[:len(before_cols)] == before_cols, \
                (fam, pos, st, 'columns changed on disk')
            h_after = int(pd.util.hash_pandas_object(chk[before_cols], index=False).sum())
            assert h_after == h_before, (fam, pos, st, 'PRE-EXISTING VALUES CHANGED')
            split_after = chk.split.value_counts().sort_index().to_dict() \
                if 'split' in chk.columns else {}
            assert split_after == split_before, (fam, pos, st, 'split distribution changed')
            tgt_after = {c: (int(chk[c].notna().sum()), float(pd.to_numeric(chk[c], errors='coerce')
                                                             .sum(skipna=True))
                             if chk[c].dtype.kind in 'ifu' else int(chk[c].notna().sum()))
                         for c in tgt}
            assert tgt_after == tgt_before, (fam, pos, st, 'target distribution changed')
            newcols = [c for c, _, _, _ in spec]
            assert all(c in chk.columns for c in newcols), (fam, pos, st, 'new column missing')
            assert all(str(chk[c].dtype) == 'Int8' for c in newcols), (fam, pos, st, 'dtype')
            bad = [c for c in newcols
                   if not chk[c].dropna().isin([1, 2, 3, 4]).all()]
            assert not bad, (fam, pos, st, 'club tier outside {1,2,3,4}', bad)

            filled = int(sum(chk[c].notna().sum() for c in newcols))
            total = int(sum(chk[c].shape[0] for c in newcols))
            P('   %-26s %-4s %-7s %7s %6d %9s   rows+cols+values+split+targets OK'
              % (fam, pos, st, format(n_before, ',d'), len(newcols), format(filled, ',d')))
            SUM.append(dict(objective=fam, pos=pos, setting=st, rows=n_before,
                            new_columns=len(newcols), slots=total, filled=filled))
            del df, chk

S = pd.DataFrame(SUM)
P('-' * 104)
P('   %-26s %-4s %-7s %7s %6d %9s'
  % ('ALL 32 DATASETS', '', '', format(int(S.rows.sum()), ',d'), int(S.new_columns.sum()),
     format(int(S.filled.sum()), ',d')))
S.to_csv(os.path.join(ENR, 'manifests', 'club_tier_attachment.csv'), index=False,
         encoding='utf-8-sig')

head('WHAT WAS ADDED')
P('   new columns in total                     : %d across 32 datasets' % int(S.new_columns.sum()))
P('   club-tier slots they occupy              : %s' % format(int(S.slots.sum()), ',d'))
P('   slots that are an OCCUPIED club reference: see e02 validation (unoccupied slots are null by')
P('                                              construction, not a coverage failure)')
P('   slots carrying a Club Tier               : %s' % format(int(S.filled.sum()), ',d'))
P()
P('   per objective:')
for fam, g in S.groupby('objective'):
    P('      %-26s %2d new columns, %9s filled'
      % (fam, int(g.new_columns.sum()), format(int(g.filled.sum()), ',d')))

if REBUILT:
    P()
    P('   (re-run: Club Tier columns were rebuilt from scratch on %d files)' % len(REBUILT))

# ---------------------------------------------------------------- manifest
head('UPDATING THE MANIFEST')
import hashlib
import json
MP = os.path.join(ENR, 'manifests', 'MANIFEST.json')
M = json.load(open(MP, encoding='utf-8'))
M['version'] = 'v3.1'
M['built'] = pd.Timestamp.today().strftime('%Y-%m-%d')
M['classification_source'] = ('enriched_v1_career_classification (v1 content unchanged; the Club '
                              'Tier columns are added on top, so the file sha256 differs from the '
                              'v1 manifest while every v1 column holds its v1 values -- asserted '
                              'by e02 check group V1)')
M['club_tier'] = {
    'source': 'feature_engineering/club_tier/data/club_tier.parquet',
    'methodology': 'feature_engineering/club_tier/CLUB_TIER_METHODOLOGY.md',
    'columns_added': int(S.new_columns.sum()),
    'fields': {'club_tier': 'observed season, predictive_input',
               'club_tier_s1..s5': 'each occupied historical season, predictive_input',
               'club_tier_d': 'destination club on transfer observations; v3.1 registers it as a '
                              'direct raw candidate input for destination_performance in both '
                              'settings, beside tier_d, treated equivalently to the source-side '
                              'tier and club_tier. Selection is a feature-engineering decision.'},
    'destination_known_environment_v3_1': {
        'fields': ['tier_d', 'club_tier_d'],
        'role': 'predictive_input in all 8 destination_performance cells, both settings, '
                'at every depth',
        'rationale': 'fixed at the transfer cutoff, unlike the destination OUTCOME columns '
                     '(minutes_d, matches_d, n_comps_d, tier_best_d, pos_primary_d, age_d, '
                     'multi_club_season_d, pos_destination_season, dst_*, y_*), which remain '
                     'prohibited',
        'identity_unchanged': 'comp_d, club_d, club_key_d and club_family_d remain reference '
                              'information only, as do their source-side and historical-slot '
                              'counterparts',
        'caveat': 'club_tier_d carries the retrospective limitation of Club Tier, and on the '
                  'DESTINATION season it is the more acute case: that season is inside the '
                  'averaging window. See CLUB_TIER_METHODOLOGY.md section 8.'},
    'dtype': 'nullable Int8, values in {1,2,3,4}',
    'occupied_club_references': 1242142,
    'references_carrying_a_tier': int(S.filled.sum()),
    'reference_coverage': round(float(S.filled.sum()) / 1242142, 6),
    'missing_policy': 'left missing, never imputed',
    'retrospective': ('built from a window centred on the season, including the subsequent '
                      'season; describes competitive standing, not a point-in-time forecast')}
for d in M['datasets']:
    p = os.path.join(DOUT, d['objective'], '%s_%s.parquet' % (d['position'], d['setting']))
    d['sha256'] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    row = S[(S.objective == d['objective']) & (S.pos == d['position'])
            & (S.setting == d['setting'])].iloc[0]
    d['club_tier_columns'] = int(row.new_columns)
    if d.get('origin') == 'relocated_unchanged_from_v1':
        d['origin'] = 'relocated_unchanged_from_v1 + club_tier (v3)'
json.dump(M, open(MP, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
P('   manifests/MANIFEST.json -> version v3, 32 sha256 refreshed, club_tier block added')

P()
P('=' * 104)
P('E04 COMPLETE -- Club Tier attached. Existing data, populations, targets and splits preserved')
P('and verified on every one of the 32 files.')
P('=' * 104)
with open(os.path.join(ENR, 'logs', 'e04_club_tier.log'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(LOG) + '\n')
