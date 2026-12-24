# -*- coding: utf-8 -*-
"""A definition-based taxonomy for the hybrid candidate pools.

`gtax.pro_category` matches METRIC NAMES with regexes. That works for the classical pool,
whose members are named after dictionary metrics, but it cannot read a MALMAS-generated
feature, whose name is a construction name. Applying it to the hybrid pool put two
completely different things in one `unmatched` bucket: features that are genuinely not
professional performance (age, height, contract, market value, injury), and professional
features the regex simply could not recognise.

This module separates them from DEFINITIONS rather than names, in this order of evidence:

  1 dictionary_category      an original whose dictionary entry states its own `Category:`.
  2 authored_definition      one of the 34 authored-context originals, read and assigned by
                             hand to a contextual class (CONTEXTUAL below).
  3 definition_metric_name   the feature's definition - its prose and its `Computed as:`
                             clause - names a dictionary metric. Firmer than any keyword.
  4 source_inheritance       the MALMAS provenance `source_columns`.
  5 definition_concept       concepts matched against the definition text, mapped onto the
                             dictionary's own category vocabulary.
  6 unmatched                kept deliberately: the honest answer where the definition does
                             not settle the question.

Why 3 outranks 4: provenance `source_columns` is not always right. `log1p_short_pass_failure`
records `age`, while its own definition computes it from "Accurate short / medium passes, %".
Where the two disagree the definition is believed.

NATURE vs CATEGORY. A feature is `professional` if any of its evidence is professional
football performance; `contextual` only if ALL of it is. A professional feature that also
draws on a contextual input - an xA z-score taken within league tier, a passing rate weighted
by minutes - is professional in subject matter, with the contextual part acting as a
normaliser; those carry `contextual_component = True` rather than being demoted.
"""
from __future__ import annotations

import glob
import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hprep
from hprep import ROOT

OUT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'))
SLOT = re.compile(r'_s[1-5]$')

#: the 34 authored-context originals, assigned from their stated definitions.
CONTEXTUAL = {
    'height': 'physical and anthropometric', 'foot': 'physical and anthropometric',
    'age': 'age and career stage',
    'minutes': 'playing time and availability', 'matches': 'playing time and availability',
    'tier': 'competition and club context', 'club_tier': 'competition and club context',
    'mv_start_eur': 'market valuation', 'mv_end_eur': 'market valuation',
    'mv_season_start_eur': 'market valuation', 'mv_season_end_eur': 'market valuation',
    'inj_count': 'injury and availability', 'inj_days_out': 'injury and availability',
    'inj_max_days': 'injury and availability',
    'pos_primary': 'position and identity',
    'tm_prior_move_count': 'transfer history',
    'tm_prior_paid_transfer_count': 'transfer history',
    'tm_prior_max_fee_eur': 'transfer history', 'tm_prior_max_fee_date': 'transfer history',
    'tm_prior_last_paid_fee_eur': 'transfer history',
    'tm_prior_last_paid_date': 'transfer history',
}
CONTEXT_TOKENS = [
    (r'^age$|^age_', 'age and career stage'),
    (r'^height$|^weight$|^foot$', 'physical and anthropometric'),
    (r'^minutes|^matches', 'playing time and availability'),
    (r'^tier$|^club_tier', 'competition and club context'),
    (r'^mv_|market value|valuation', 'market valuation'),
    (r'^inj_', 'injury and availability'),
    (r'^pos_primary', 'position and identity'),
    (r'^tm_prior', 'transfer history'),
]
#: concepts mapped onto the dictionary's OWN category vocabulary, matched against
#: DEFINITION TEXT only, never against a feature name.
CONCEPTS = [
    (r'goalkeep|save rate|shot-?stopping|clean sheet|conceded|goals prevented|sweeper',
     'Goalkeeping'),
    (r'aerial', 'Aerial play'),
    (r'foul|yellow card|red card|booking|discipline', 'Discipline and fouls'),
    (r'dribbl', 'Dribbling'),
    (r'cross(es|ing|ed)?\b|flank delivery|wide delivery', 'Crossing'),
    (r'key pass|chance creat|assist|expected assist|xa\b|through ball|through pass|'
     r'pass(es)? into the (penalty )?(box|area)|passes to penalty area|smart pass|'
     r'deep complet', 'Chance creation'),
    (r'progressi|carr(y|ies|ying)|accelerat|forward run|advanc\w* the ball', 'Progression'),
    (r'interception|tackl|defensive action|defensive duel|ball recover|shots blocked|'
     r'clearance', 'Defensive actions'),
    (r'\bduel', 'Duels'),
    (r'shot|goal|finish|conversion|penalt|xg\b|expected goal', 'Finishing and shot volume'),
    (r'pass|distribution', 'Passing volume, accuracy and range'),
]
CONTEXT_CONCEPTS = [
    (r'market valuation|market value|valuation|euro|fee\b', 'market valuation'),
    (r'injur|days out|unavailab', 'injury and availability'),
    (r'\bage\b|career stage|birth', 'age and career stage'),
    (r'minutes|appearance|playing time|workload', 'playing time and availability'),
    (r'league tier|club tier|tier|competition strength', 'competition and club context'),
    (r'transfer|prior move', 'transfer history'),
    (r'height|stature|weight|dominant foot', 'physical and anthropometric'),
]


def base(name):
    return SLOT.sub('', str(name)).strip()


def _context_of(col):
    c = base(col).lower()
    for pat, lab in CONTEXT_TOKENS:
        if re.search(pat, c):
            return lab
    return None


def _load(scope='completed'):
    B = os.path.join(ROOT, 'stage_03_advanced', 'outputs', 'selection', 'llm_select', 'data')
    files = [f for f in glob.glob(os.path.join(B, '*', '*', 'descriptions.csv'))
             if (os.sep + 'dp' + os.sep in f) == (scope == 'dp')]
    D = pd.concat([pd.read_csv(f).assign(
        sub=f.replace(os.sep, '/').split('/data/')[1].rsplit('/', 1)[0]) for f in files],
        ignore_index=True)
    D['dict_category'] = D['description'].str.extract(
        r'Category:\s*([^.]+)\.', expand=False).str.strip()
    dmap = {}
    for _, r in D[D['dict_category'].notna()].iterrows():
        dmap.setdefault(base(r['feature']).lower(), r['dict_category'])
    prov = {}
    for f in glob.glob(os.path.join(ROOT, 'stage_03_advanced', 'outputs', 'malmas',
                                    '*', '*', 'provenance.csv')):
        if (os.sep + 'dp' + os.sep in f) != (scope == 'dp'):
            continue
        for _, r in pd.read_csv(f).iterrows():
            if pd.notna(r.get('source_columns')) and r['feature'] not in prov:
                prov[r['feature']] = str(r['source_columns'])
    return D, dmap, prov


def build(scope='completed'):
    D, dmap, prov = _load(scope)
    metric_keys = sorted((k for k in dmap if len(k) >= 10), key=len, reverse=True)

    def from_sources(feat):
        src = prov.get(feat) or prov.get(base(feat))
        pro, ctx = [], []
        if not src:
            return pro, ctx
        for s in str(src).split(';'):
            s = s.strip()
            if not s or s == '%':
                continue
            k = base(s).lower().rstrip(', ')
            hit = dmap.get(k)
            if hit is None and len(k) > 6:
                for dk, dv in dmap.items():
                    if dk.startswith(k):
                        hit = dv
                        break
            if hit:
                pro.append(hit)
            else:
                c = _context_of(s)
                if c:
                    ctx.append(c)
        return pro, ctx

    rows = []
    for _, r in D.drop_duplicates(['feature', 'sub']).iterrows():
        f, grp = r['feature'], r['group']
        txt = str(r['description']).lower()
        pro, ctx, basis = [], [], None

        if pd.notna(r['dict_category']):
            pro, basis = [r['dict_category']], 'dictionary_category'
        elif grp == 'orig' and (CONTEXTUAL.get(base(f)) or _context_of(f)):
            ctx = [CONTEXTUAL.get(base(f)) or _context_of(f)]
            basis = 'authored_definition'
        else:
            mh = sorted({dmap[k] for k in metric_keys if k in txt})
            sp, sc = from_sources(f)
            if mh:
                pro, ctx, basis = mh, sorted(set(sc)), 'definition_metric_name'
            elif sp:
                pro, ctx, basis = sorted(set(sp)), sorted(set(sc)), 'source_inheritance'
            else:
                cp = sorted({l for p, l in CONCEPTS if re.search(p, txt)})
                cc = sorted({l for p, l in CONTEXT_CONCEPTS if re.search(p, txt)})
                if cp:
                    pro, ctx, basis = cp, cc, 'definition_concept'
                elif sc:
                    ctx, basis = sorted(set(sc)), 'source_inheritance'
                elif cc:
                    ctx, basis = cc, 'definition_concept'

        if pro:
            nature = 'professional'
            category = pro[0] if len(pro) == 1 else 'professional (composite)'
        elif ctx:
            nature = 'contextual'
            category = ctx[0] if len(ctx) == 1 else 'contextual (composite)'
        else:
            nature, category, basis = 'unmatched', 'unmatched', 'none'
        rows.append(dict(
            sub=r['sub'], feature=f, origin=grp, nature=nature, category=category,
            contextual_component=bool(pro and ctx), basis=basis,
            professional_evidence=';'.join(pro), contextual_evidence=';'.join(ctx),
            description=str(r['description'])[:300]))
    return pd.DataFrame(rows)


if __name__ == '__main__':
    T = build()
    T.to_csv(os.path.join(OUT, 'TAXONOMY_v2_assignments.csv'), index=False,
             encoding='utf-8-sig')
    print('rows (unit x feature):', len(T), '| distinct features:', T['feature'].nunique())
    print()
    print('=== nature x origin ===')
    print(pd.crosstab(T['nature'], T['origin'], margins=True).to_string())
    print()
    print('=== basis of assignment ===')
    print(T['basis'].value_counts().to_string())
    print()
    print('professional features with a contextual component (normaliser or weight):',
          int(T['contextual_component'].sum()))
    u = T[T['nature'] == 'unmatched'].drop_duplicates('feature')
    print('distinct features still unmatched:', len(u))
    for _, r in u.head(20).iterrows():
        print('   %-52s %s' % (r['feature'][:52], r['description'][:70].replace(chr(10), ' ')))
