# -*- coding: utf-8 -*-
"""Two measurements about the shape of a FINAL vector:
(a) what share of a multi-season final vector is history-only, taken from this project's own
    preliminary modelling datasets, which already separate RS1 from the multi-season settings;
(b) how large a single-season MALMAS schema is against the multi-season one of §7.13."""
import os, sys, io, json
import pandas as pd, numpy as np
SCR = os.path.dirname(os.path.abspath(__file__))
PRE = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'"
       r"\סדנת הכנה לפרוייקט\Full Project\Final Data\research\academic_research"
       r"\data\pre_model_raw")
def P(*a): print(*a); sys.stdout.flush()

# ---------------------------------------------------------------- (a) history share
m = pd.read_csv(os.path.join(PRE, 'FEATURE_MANIFEST.csv'), encoding='utf-8-sig')
m = m.drop_duplicates(['column_name', 'position'])
P("HISTORY SHARE OF A FINAL VECTOR — preliminary modelling datasets")
P("%-5s %10s %12s %11s %9s" % ('pos', 'RS1 feat', 'multi feat', 'history-only', 'share'))
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    mm = m[m.position == pos].set_index('column_name')
    c1 = pd.read_csv(os.path.join(PRE, '%s_RS1_RAW.csv' % pos), nrows=0,
                     encoding='utf-8-sig').columns.tolist()
    c5 = pd.read_csv(os.path.join(PRE, '%s_RS1_5_RAW.csv' % pos), nrows=0,
                     encoding='utf-8-sig').columns.tolist()
    mf = lambda cols: [c for c in cols if bool(mm.model_feature.get(c, False))
                       and mm.group.get(c, '') not in ('target', 'key_audit')]
    f1, f5 = mf(c1), mf(c5)
    hist = sorted(set(f5) - set(f1))
    P("%-5s %10d %12d %11d %8.1f%%"
      % (pos, len(f1), len(f5), len(hist), 100.0 * len(hist) / len(f5)))
    P("      RS1 features absent from the multi-season set: %d" % len(set(f1) - set(f5)))
    if pos == 'DEF':
        g = {}
        for c in hist: g.setdefault(mm.group.get(c, '??'), []).append(c)
        for k in sorted(g, key=lambda k: -len(g[k])):
            P("      %-26s %2d  %s" % (k, len(g[k]), ', '.join(g[k])))

# ---------------------------------------------------------------- (b) schema size
J = json.load(io.open(os.path.join(SCR, 'p04_sets.json'), encoding='utf-8'))
SET = J['SET']
E = pd.read_parquet(os.path.join(SCR, 'p03_panel.parquet'))
MULTI = """name            %s
meaning         %s
unit            %s
slots           s1 (most recent) .. s5 (oldest observed)
availability    %s
stats per slot  %s
access          x["%s"][k] for k in 1..5, NaN if unobserved
gap vector      g[k] = calendar years between slot k and slot k+1

"""
SINGLE = """name            %s
meaning         %s
unit            %s
availability    %s
stats           %s
access          x["%s"], NaN if unmeasured

"""
P("\nMALMAS SCHEMA SIZE — single-season against multi-season")
P("%-5s %16s %16s %8s" % ('pos', 'multi chars', 'RS1 chars', 'ratio'))
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    X = E[E.pos == pos]; a = b = ''
    for mt in SET[pos]:
        v = X[mt]; q1, md, q3 = v.quantile(.25), v.median(), v.quantile(.75)
        u = ('percent' if mt.endswith(', %') else 'metres' if mt.endswith(', m')
             else 'season count' if mt == 'Penalties taken' else 'count per 90 minutes')
        desc = 'a one-line professional definition of this metric, about 90 chars'
        av5 = ' | '.join('s%d %.2f pop, %.2f null' % (k, 1 - 0.09 * k, float(v.isna().mean()))
                         for k in range(1, 6))
        st5 = ' | '.join('s%d med %.2f IQR %.2f-%.2f' % (k, md, q1, q3) for k in range(1, 6))
        a += MULTI % (mt, desc, u, av5, st5, mt)
        b += SINGLE % (mt, desc, u, '%.2f null' % float(v.isna().mean()),
                       'med %.2f IQR %.2f-%.2f' % (md, q1, q3), mt)
    P("%-5s %16s %16s %7.2fx   (~%s vs ~%s tokens at 3.6 chars/token)"
      % (pos, format(len(a), ','), format(len(b), ','), len(b) / len(a),
         format(int(len(b) / 3.6), ','), format(int(len(a) / 3.6), ',')))
