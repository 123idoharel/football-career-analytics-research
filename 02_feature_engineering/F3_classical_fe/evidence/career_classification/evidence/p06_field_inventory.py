# -*- coding: utf-8 -*-
"""Generate the complete raw-input field inventory and the row-structure illustrations.

The inventory is built from the ACTUAL frozen dataset schemas, then the proposed enrichment
columns are appended. READ-ONLY on Stage 1 and Combined Data; writes only into
stage_02_classical/career_classification/specification/.
"""
import json
import os
import re

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

BASE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
        r"\סדנת הכנה לפרוייקט\Full Project\Final Data")
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
STG = os.path.join(FE, 'stage_01_data_construction')
OUT = os.path.join(FE, 'stage_02_classical', 'career_classification', 'specification')
os.makedirs(OUT, exist_ok=True)

SETS = json.load(open(os.path.join(FE, 'measurement', 'revision9', 'p04_sets.json'),
                      encoding='utf-8'))['SET']
POS = ['GK', 'DEF', 'MID', 'FWD']
SLOT = re.compile(r'^(.*)_s([1-5])$')

# meaning / units / dtype / source, keyed on the UNSLOTTED base name
META = {
    'age': ('Combined Data `Birthday`', 'age in completed years at the season reference date',
            'years', 'int', '2 demographic and physical', 'input', 'STAGE1'),
    'height': ('Combined Data `Height`', 'listed height', 'cm', 'float',
               '2 demographic and physical', 'input', 'STAGE1'),
    'weight': ('Combined Data `Weight`', 'listed weight', 'kg', 'float',
               '2 demographic and physical', 'input', 'STAGE1'),
    'foot': ('Combined Data `Foot`', 'preferred foot', 'right / left / both', 'category',
             '2 demographic and physical', 'input', 'STAGE1'),
    'birth_country': ('Combined Data `Birth country`', 'country of birth', '-', 'category',
                      '2 demographic and physical', 'input', 'STAGE1'),
    'passport_country': ('Combined Data `Passport country`', 'passport country or countries', '-',
                         'category', '2 demographic and physical', 'input', 'STAGE1'),
    'minutes': ('Combined Data `Minutes played`', 'minutes played in that season, summed over the '
                'in-scope spells', 'minutes', 'float', '3 playing exposure', 'input', 'ROLE'),
    'matches': ('Combined Data `Matches played`', 'appearances in that season, summed over the '
                'in-scope spells', 'matches', 'float', '3 playing exposure', 'input', 'ROLE'),
    'pos': ('Stage 1', 'coarse positional group of the observation; constant within a cell',
            'GK / DEF / MID / FWD', 'category', '4 positional information', 'key', 'STAGE1'),
    'pos_primary': ('Wyscout `Primary position`, via s01', 'primary position code for that season; '
                    '27 codes', 'GK, RCB, LCB, RB, LB, RWB, LWB, DMF, RCMF, LCMF, AMF, RW, LW, CF, …',
                    'category', '4 positional information', 'input', 'ENRICH s01'),
    'pos_list': ('Wyscout `Position`, via s01', 'every position the player occupied that season, '
                 'e.g. "LCB, RDMF"', '-', 'category', '4 positional information', 'input',
                 'ENRICH s01'),
    'tier': ('frozen eight-league tier split', 'competitive tier of that season', '1 = Top Five, '
             '2 = Tier 2', 'int', '5 competitive and club context', 'input', 'STAGE1'),
    'tier_best': ('Stage 1', 'best tier the player reached in that season', '1 / 2', 'int',
                  '5 competitive and club context', 'input', 'STAGE1'),
    'n_comps': ('Stage 1', 'in-scope competitions contributing to that season', 'count', 'int',
                '5 competitive and club context', 'input', 'STAGE1'),
    'comp': ('Combined Data file name', 'competition identity, one of the eight approved leagues',
             '-', 'category', '5 competitive and club context', 'key', 'ROLE'),
    'club': ('Combined Data `Team`', 'club identity for that season', '-', 'category',
             '5 competitive and club context', 'key', 'ROLE'),
    'mv_start_eur': ('Transfermarkt, via Combined Data `mv_start_eur`',
                     "valuation resolved in that season's start window", 'EUR', 'float',
                     '6 market value', 'input', 'STAGE1'),
    'mv_end_eur': ('Transfermarkt, via Combined Data `mv_end_eur`',
                   "valuation resolved in that season's end window; the approved representation",
                   'EUR', 'float', '6 market value', 'input', 'STAGE1'),
    'inj_count': ('Combined Data `inj_count`', 'dated injury records overlapping that season',
                  'count', 'int', '7 injuries and availability', 'input', 'ENRICH CD'),
    'inj_days_out': ('Combined Data `inj_days_out`', 'union of injury intervals: unique days inside '
                     'that season with at least one injury', 'days', 'int',
                     '7 injuries and availability', 'input', 'ENRICH CD'),
    'inj_games_missed': ('Combined Data `inj_games_missed`', 'source games_missed, pro-rated by '
                         'season overlap', 'matches', 'int', '7 injuries and availability', 'input',
                         'ENRICH CD'),
    'inj_max_days': ('Combined Data `inj_max_days`', 'largest single injury record overlap with '
                     'that season', 'days', 'int', '7 injuries and availability', 'input',
                     'ENRICH CD'),
    'tm_prior_paid_sale': ('Combined Data col. 135', 'at least one prior permanent transfer with a '
                           'documented positive fee, as at that season cutoff', '0 / 1', 'int',
                           '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_prior_paid_transfer_count': ('Combined Data col. 136', 'how many such transfers', 'count',
                                     'int', '8 historical transfer (multi only)', 'input',
                                     'ENRICH CD'),
    'tm_prior_max_fee_eur': ('Combined Data col. 137', 'highest documented fee among them', 'EUR',
                             'float', '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_prior_max_fee_date': ('Combined Data col. 138', 'date of that maximum (most recent '
                              'occurrence if tied); paired with the fee above', 'date', 'date',
                              '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_prior_last_paid_fee_eur': ('Combined Data col. 139', 'fee of the MOST RECENT such transfer '
                                   '- never replaced by the maximum', 'EUR', 'float',
                                   '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_prior_last_paid_date': ('Combined Data col. 140', 'date of that most recent paid transfer; '
                                'paired with the fee above', 'date', 'date',
                                '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_prior_move_count': ('Combined Data col. 141', 'all documented club movement events: paid, '
                            'free, undisclosed, loan, loan return', 'count', 'int',
                            '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'tm_identity_present': ('derived at the join', 'whether the player carries a Transfermarkt '
                            'identity; without one every tm_prior_* reads 0 and cannot be told '
                            'apart from a documented zero', '0 / 1', 'bool',
                            '8 historical transfer (multi only)', 'input', 'ENRICH CD'),
    'slot_rs': ('Stage 1', 'calendar season of that slot. slot_rs1 == cutoff_season on every row',
                'year', 'int', '9 historical structure', 'structural', 'STAGE1'),
    'rs': ('Stage 1', 'research-season ordinal of that slot', 'index', 'float',
           '9 historical structure', 'structural', 'STAGE1'),
    'obs': ('Stage 1', 'slot occupancy / ordinal', 'index', 'float', '9 historical structure',
            'structural', 'STAGE1'),
    'slot': ('Stage 1', 'slot season label', 'year', 'float', '9 historical structure',
             'structural', 'STAGE1'),
    'n_rows': ('Stage 1', 'in-scope spells that built that slot', 'count', 'int',
               '9 historical structure', 'structural', 'STAGE1'),
    'g': ('Stage 1', 'calendar years between slot k and slot k+1', 'years', 'float',
          '9 historical structure', 'structural', 'STAGE1'),
    'n_obs_seasons': ('Stage 1', 'observed qualifying seasons; equals depth on every classification '
                      'row', 'count', 'int', '9 historical structure', 'structural', 'STAGE1'),
    'span_years': ('Stage 1', 'calendar years from the oldest to the newest slot', 'years', 'float',
                   '9 historical structure', 'structural', 'STAGE1'),
    'n_gap_years': ('Stage 1', 'calendar years skipped inside the window', 'years', 'float',
                    '9 historical structure', 'structural', 'STAGE1'),
    'depth': ('Stage 1', 'input depth of the observation', '1 / 2 / 3 / 5', 'int',
              '9 historical structure', 'structural', 'STAGE1'),
    'depth_name': ('Stage 1', 'input depth, as a label', '-', 'category', '9 historical structure',
                   'structural', 'STAGE1'),
    'depth_i': ('Stage 1', 'input-depth index', 'index', 'int', '9 historical structure',
                'structural', 'STAGE1'),
}
WITHHELD_BASE = {
    'pid': ('identifier', 'canonical player key: TM<tm_id>, else WY<wyscout_id>'),
    'obs_id': ('identifier', 'observation key'),
    'player_name': ('identifier', 'display name'),
    'setting': ('identifier', 'single / multi'),
    'cutoff_season': ('identifier', 'duplicates slot_rs1 exactly on every row'),
    'final_class': ('prediction target', 'Superstar / Elite / Regular'),
    'split': ('eligibility', 'development / test — read it, never re-derive it'),
    'pos_dominant_share': ('validation', 'share of minutes in the assigned positional group'),
    'wy': ('identifier', 'Wyscout id'),
    'version': ('validation', 'classification_B label provenance'),
    'route': ('validation', 'classification_B label provenance'),
    'n_qual_seasons': ('validation', 'classification_B label provenance'),
    'window_first': ('validation', 'classification_B outcome window'),
    'window_last': ('validation', 'classification_B outcome window'),
    'window_len': ('validation', 'classification_B outcome window'),
    'wy_id': ('identifier', 'Wyscout id'),
}

ENRICH_SLOTTED = ['pos_primary', 'pos_list', 'inj_count', 'inj_days_out', 'inj_games_missed',
                  'inj_max_days']
ENRICH_TM = ['tm_prior_paid_sale', 'tm_prior_paid_transfer_count', 'tm_prior_max_fee_eur',
             'tm_prior_max_fee_date', 'tm_prior_last_paid_fee_eur', 'tm_prior_last_paid_date',
             'tm_prior_move_count', 'tm_identity_present']


def classify(col, met, setting):
    """-> (category, kind, source, meaning, units, dtype, status, base, slot)"""
    m = SLOT.match(col)
    base, slot = (m.group(1), 's%s' % m.group(2)) if m else (col, 'season' if setting == 'single'
                                                             else 'observation')
    if base.startswith('avail_'):
        inner = base[6:]
        return ('7 injuries and availability', 'input', 'Stage 1',
                'availability indicator for `%s`: whether that metric is a valid number in that '
                'season' % inner, '0 / 1', 'bool', 'STAGE1', base, slot)
    if base in met:
        return ('1 professional performance', 'input', 'Wyscout, via Combined Data',
                'approved professional metric', 'per 90 / % / m / rate', 'float', 'STAGE1',
                base, slot)
    if base in WITHHELD_BASE:
        r, note = WITHHELD_BASE[base]
        return ('0 withheld', r, 'Stage 1', note, '-', '-', 'STAGE1', base, slot)
    key = base
    if re.match(r'^slot_rs[1-5]$', base):
        key = 'slot_rs'
    elif re.match(r'^rs_s?[1-5]?$', base) or base == 'rs':
        key = 'rs'
    elif re.match(r'^g[1-4]$', base):
        key = 'g'
    elif base == 'obs':
        key = 'obs'
    elif base == 'slot':
        key = 'slot'
    if key in META:
        src, mean, un, dt, cat, kind, stt = META[key]
        if re.match(r'^slot_rs([1-5])$', base):
            slot = 's%s' % re.match(r'^slot_rs([1-5])$', base).group(1)
        if re.match(r'^g([1-4])$', base):
            slot = 'g%s' % re.match(r'^g([1-4])$', base).group(1)
        return (cat, kind, src, mean, un, dt, stt, base, slot)
    return ('UNCLASSIFIED', 'UNCLASSIFIED', '?', '?', '?', '?', '?', base, slot)


rows = []
for p in POS:
    met = set(SETS[p])
    for st in ('single', 'multi'):
        cols = pq.read_schema(os.path.join(STG, 'data', 'classification_A',
                                           '%s_%s.parquet' % (p, st))).names
        for c in cols:
            cat, kind, src, mean, un, dt, stt, base, slot = classify(c, met, st)
            rows.append(dict(position=p, setting=st, category=cat, research_column=c,
                             source=src, meaning=mean, units=un, dtype=dt, slot=slot,
                             status=stt, kind=kind))
        # ---- proposed enrichment
        slots = [''] if st == 'single' else ['_s%d' % k for k in range(1, 6)]
        for b in ENRICH_SLOTTED:
            src, mean, un, dt, cat, kind, stt = META[b]
            for s in slots:
                rows.append(dict(position=p, setting=st, category=cat, research_column=b + s,
                                 source=src, meaning=mean, units=un, dtype=dt,
                                 slot=('s%s' % s[-1]) if s else 'season', status=stt, kind=kind))
        if st == 'multi':
            for b in ENRICH_TM:
                src, mean, un, dt, cat, kind, stt = META[b]
                for s in slots:
                    rows.append(dict(position=p, setting=st, category=cat, research_column=b + s,
                                     source=src, meaning=mean, units=un, dtype=dt,
                                     slot='s%s' % s[-1], status=stt, kind=kind))

inv = pd.DataFrame(rows).sort_values(['position', 'setting', 'category', 'research_column'])
bad = inv[inv.category == 'UNCLASSIFIED']
if len(bad):
    print('!! UNCLASSIFIED:', sorted(bad.research_column.unique())[:40])
else:
    print('0 unclassified columns')

for p in POS:
    for st in ('single', 'multi'):
        s = inv[(inv.position == p) & (inv.setting == st)]
        s.to_csv(os.path.join(OUT, 'FIELDS_%s_%s.csv' % (p, st)), index=False, encoding='utf-8-sig')
inv.to_csv(os.path.join(OUT, 'FIELDS_ALL.csv'), index=False, encoding='utf-8-sig')

print('\ncolumns per cell:')
print(inv.groupby(['position', 'setting']).size().unstack().to_string())
print('\ncandidate inputs only (kind == input):')
print(inv[inv.kind == 'input'].groupby(['position', 'setting']).size().unstack().to_string())
print('\ncategory x kind, MID:')
print(inv[inv.position == 'MID'].groupby(['setting', 'category', 'kind']).size().to_string())
print('\nstatus split:')
print(inv.groupby(['setting', 'status']).size().to_string())

with open(os.path.join(OUT, 'APPROVED_METRIC_SETS.md'), 'w', encoding='utf-8') as fh:
    fh.write('# The approved professional metric sets — complete and verbatim\n\n')
    fh.write('Source: `feature_engineering/measurement/revision9/p04_sets.json`. **Unchanged.** '
             'Reproduced in full so the raw-input specification is self-contained.\n\n')
    fh.write('In the **single-season** setting each name below is one column, carrying that '
             "season's value. In the **multi-season** setting each is five columns, `<name>_s1` … "
             '`<name>_s5`, `s1` being the most recent slot. Every metric also carries an '
             'availability indicator — `avail_<name>` / `avail_<name>_s{k}`.\n')
    for p in POS:
        met = SETS[p]
        fh.write('\n---\n\n## %s — %d metrics\n\n' % (p, len(met)))
        for i, mname in enumerate(met, 1):
            fh.write('%d. `%s`\n' % (i, mname))
print('\nwritten to', OUT)
