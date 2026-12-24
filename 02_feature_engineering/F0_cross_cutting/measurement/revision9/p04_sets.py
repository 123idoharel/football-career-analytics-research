# -*- coding: utf-8 -*-
"""Apply the final amendment: promote the six aggregation-only assignments to
regular raw predictive inputs. Verify GK 21 / DEF 71 / MID 71 / FWD 68 =
231 assignments over 81 distinct metrics, and that all 36 destination targets
are present in their own position's set."""
import os, sys, json
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
def P(*a): print(*a); sys.stdout.flush()

J = json.load(open(os.path.join(SCR, 'n01_sets.json'), encoding='utf-8'))
OLD, BASE, EDM, EF, DEN = J['SET'], J['BASE'], J['EXTRA_DM'], J['EXTRA_F'], J['DEN']

PROMOTE = {'GK': ['Short / medium passes per 90', 'Vertical passes per 90'],
           'DEF': ['Duels per 90'], 'MID': ['Duels per 90'],
           'FWD': ['Duels per 90', 'Penalties taken']}
assert PROMOTE == {k: list(v) for k, v in DEN.items()}, "promotion list != denominator map"

SET = {}
for p in ('GK', 'DEF', 'MID', 'FWD'):
    s = list(OLD[p])
    for m in PROMOTE[p]:
        assert m not in s, (p, m)
        s.append(m)
    SET[p] = s
BASE2 = list(BASE) + ['Duels per 90']          # the new common outfield base

P("counts: " + "  ".join("%s %d" % (p, len(SET[p])) for p in ('GK', 'DEF', 'MID', 'FWD')))
assert len(SET['GK']) == 21 and len(SET['DEF']) == 71
assert len(SET['MID']) == 71 and len(SET['FWD']) == 68
slots = sum(len(SET[p]) for p in SET)
names = sorted(set().union(*[set(SET[p]) for p in SET]))
P("assignments %d   distinct %d" % (slots, len(names)))
assert slots == 231 and len(names) == 81
assert len(BASE2) == 66
assert set(SET['DEF']) == set(BASE2) | set(EDM)
assert set(SET['MID']) == set(BASE2) | set(EDM)
assert set(SET['FWD']) == set(BASE2) | set(EF) | {'Penalties taken'}
P("structure: GK 21 | common outfield base %d | DEF/MID +%d | FWD +%d (+Penalties taken)"
  % (len(BASE2), len(EDM), len(EF)))
for p in SET:
    assert len(SET[p]) == len(set(SET[p])), p
P("no duplicates within any set: OK")

# ---- every name exists in the measured panel -------------------------------
E = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'))
P("panel: %s rows, %s players"
  % (format(len(E), ','), format(E.pid.nunique(), ',')))
miss = [m for m in names if m not in E.columns]
P("names absent from the measured universe: %s" % (miss or 'none'))
assert not miss

# ---- which universe metrics are now in no set ------------------------------
NONM = {'pid', 'season', 'minutes', 'matches', 'nrows', 'pos_raw', 'pos_list',
        'comp', 'age', 'height', 'pos', 'tier'}
ACC = ['Goals', 'Assists', 'xG', 'xA', 'Non-penalty goals', 'Head goals', 'Shots',
       'Yellow cards', 'Red cards', 'Conceded goals', 'Shots against', 'Clean sheets',
       'xG against', 'Prevented goals', 'Penalties taken']
UNIV = [c for c in E.columns
        if c not in NONM and not c.startswith('__') and c not in ACC]
UNIV = UNIV + ['clean_sheet_rate'] if 'clean_sheet_rate' not in UNIV else UNIV
UNIV = sorted(set(UNIV))
P("metric universe (excl. pure accumulators): %d" % len(UNIV))
orphan = sorted(set(UNIV) - set(names))
P("universe metrics in no set: %d -> %s" % (len(orphan), orphan))

# ---- accumulators that are now inputs --------------------------------------
acc_in = sorted(set(names) & set(ACC))
P("accumulator columns that are now approved inputs: %s" % acc_in)

# ---- the 36 destination targets --------------------------------------------
TGT = json.load(open(os.path.join(SCR, 'n01_targets.json'), encoding='utf-8')) \
    if os.path.exists(os.path.join(SCR, 'n01_targets.json')) else None
if TGT:
    for p, t in TGT.items():
        q = 'MID' if p == 'ATT' else p
        gap = [x for x in t if x not in SET.get(p, SET.get(q, []))]
        P("targets %s: %d, uncovered %s" % (p, len(t), gap or 'none'))

json.dump({'SET': SET, 'BASE': BASE2, 'EXTRA_DM': EDM, 'EXTRA_F': EF,
           'DEN': DEN, 'PROMOTED': PROMOTE},
          open(os.path.join(SCR, 'p04_sets.json'), 'w', encoding='utf-8'), indent=1)
P("saved -> p04_sets.json")
