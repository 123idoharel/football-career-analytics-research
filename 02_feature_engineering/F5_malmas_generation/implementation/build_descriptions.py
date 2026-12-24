# -*- coding: utf-8 -*-
"""Author one professional description per candidate feature.

Section 10.1 adaptation: the original LLM-Select passes bare feature NAMES. Our
names are vendor metric labels and agent-authored identifiers, so each candidate
is given a short description instead.

Sources, in order of preference, none of them invented here:
  * originals, performance metrics -- the authored metric dictionary built from
    research/academic_research/METRIC_UNIVERSE_INVENTORY.md (x09, 81 entries)
  * originals, contextual columns  -- CONTEXT below, from the shared raw input
    specification and the club-tier methodology
  * generated -- the agent's own `interpretation` and `formula`, as recorded in
    the run provenance

SECTION 10.2: `gain` is NEVER included. The selector is data-free; a gain value
is target-conditioned information and would turn LLM-Score into a wrapper.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from export_for_selection import OUT                       # noqa: E402

DICT = json.load(open(HERE.parent / 'inspection' / 'out' /
                      'x09_metric_dictionary.json', encoding='utf-8'))
DATA = OUT / 'selection' / 'llm_select' / 'data'
SLOT = re.compile(r'^(.*)_s([1-5])$')

CONTEXT = {
 'age': 'The player\'s age in years during the season.',
 'height': 'The player\'s height in centimetres.',
 'foot': 'The player\'s dominant foot (categorical).',
 'minutes': 'Total league minutes played in the season.',
 'matches': 'Number of league appearances in the season.',
 'tier': 'League tier of the competition played in, 1 (strongest) to 8.',
 'club_tier': 'Strength tier of the player\'s club, 1 (strongest) to 4, from '
              'the club-tier resource.',
 'pos_primary': 'The player\'s primary playing position (categorical).',
 'mv_start_eur': 'Transfermarkt market value at the start of the season, in euros.',
 'mv_end_eur': 'Transfermarkt market value at the end of the season, in euros.',
 'mv_season_start_eur': 'Transfermarkt market value at the start of the season, '
                        'in euros.',
 'mv_season_end_eur': 'Transfermarkt market value at the end of the season, in euros.',
 'inj_count': 'Number of distinct injury spells recorded during the season.',
 'inj_days_out': 'Total days unavailable through injury during the season.',
 'inj_max_days': 'Length in days of the longest single injury spell in the season.',
 'tm_prior_move_count': 'Cumulative number of club moves completed before the '
                        'prediction cutoff.',
 'tm_prior_paid_transfer_count': 'Cumulative number of prior club moves that '
                                 'involved a transfer fee, before the cutoff.',
 'tm_prior_max_fee_eur': 'Highest transfer fee ever paid for the player before '
                         'the cutoff, in euros.',
 'tm_prior_max_fee_date': 'Date of the highest transfer fee paid for the player '
                          'before the cutoff.',
 'tm_prior_last_paid_fee_eur': 'Fee of the most recent paid transfer before the '
                               'cutoff, in euros.',
 'tm_prior_last_paid_date': 'Date of the most recent paid transfer before the cutoff.',
 # --- destination_performance only (shared layer v3.1) -----------------------
 # These three are the only inputs stage 2 adds. `tier_d` and `club_tier_d`
 # describe the environment the player is MOVING INTO, both fixed and known on
 # the day of the move; `mv_pre_transfer_eur` is the cutoff-side economic value
 # for this objective. The club-tier retrospective limitation is stated in the
 # description itself so the selector judges the feature as it really is.
 'tier_d': 'League tier of the competition the player is transferring INTO, '
           '1 (strongest) to 8. Known on the day of the move.',
 'club_tier_d': 'Strength tier of the DESTINATION club the player is '
                'transferring into, 1 (strongest) to 4, from the club-tier '
                'resource. Known at the move, but the tier window is centred '
                'on the destination season, so it is a retrospective measure '
                'of that club over a period that includes the season being '
                'predicted.',
 'mv_pre_transfer_eur': 'Transfermarkt market value recorded immediately '
                        'before the transfer, in euros.',
}


def trim(text: str, limit: int) -> str:
    text = ' '.join(str(text).split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    stop = max(cut.rfind('. '), cut.rfind('; '))
    return (cut[:stop + 1] if stop > limit * 0.5 else cut.rstrip()) + '...'


def describe_original(col: str, setting: str) -> str:
    m = SLOT.match(col)
    base, slot = (m.group(1), m.group(2)) if m else (col, None)
    if base in DICT:
        d = DICT[base]
        s = '%s: %s.' % (base, d['meaning'].rstrip('.'))
        if d.get('category'):
            s += ' Category: %s.' % d['category']
    else:
        s = '%s: %s' % (base, CONTEXT.get(base, 'contextual input column.'))
    if slot == '1':
        s += ' Measured in the cutoff season.'
    return ' '.join(s.split())


def describe_generated(row) -> str:
    s = trim(row.get('interpretation') or '', 420)
    f = trim(row.get('formula') or '', 190)
    if f and f.lower() not in ('nan', 'none'):
        s = (s + ' Computed as: ' + f).strip()
    return ' '.join(s.split()) or str(row['feature'])


def main() -> int:
    import argparse
    from export_for_selection import OBJ_CODE, SET_CODE
    import selection_scope as SCOPE
    ap = argparse.ArgumentParser()
    SCOPE.add_scope_argument(ap)
    a = ap.parse_args()
    SCOPE.banner(a.scope)
    print()
    reg = pd.read_csv(OUT / 'REGISTRY.csv')
    reg = reg[reg['cell'].isin(SCOPE.cells(a.scope))]
    if not len(reg):
        print('  nothing exported for this scope yet; nothing described.')
        return 0
    allrows = []
    for _, r in reg.iterrows():
        o, p, st = r['cell'].split('/')
        d = DATA / OBJ_CODE[o] / (p + '_' + SET_CODE[st])
        cl = pd.read_csv(d / 'candidates.csv')
        prov = pd.read_csv(OUT / 'malmas' / OBJ_CODE[o] /
                           (p + '_' + SET_CODE[st]) / 'provenance.csv')
        pv = {x['feature']: x for _, x in prov.iterrows()}
        out = []
        for _, c in cl.iterrows():
            f = c['feature']
            if c['group'] == 'orig':
                desc, src = describe_original(f, st), 'metric_dictionary' \
                    if SLOT.sub(r'\1', f) in DICT else 'authored_context'
            else:
                desc, src = describe_generated(pv[f]), 'run_provenance'
            out.append({'feature': f, 'group': c['group'], 'description': desc,
                        'source': src, 'missing': c['missing']})
        od = pd.DataFrame(out)
        SCOPE.assert_writable(a.scope, d)
        od.to_csv(d / 'descriptions.csv', index=False, encoding='utf-8-sig')
        od2 = od.copy(); od2.insert(0, 'unit', r['cell'])
        allrows.append(od2)
    A = pd.concat(allrows, ignore_index=True)
    A.to_csv(OUT / 'selection' / 'llm_select' /
             ('FEATURE_DEFINITIONS%s.csv' % SCOPE.suffix(a.scope)),
             index=False, encoding='utf-8-sig')
    print('  descriptions written for %s candidates across %d units'
          % (format(len(A), ','), len(reg)))
    print()
    print('  by source:')
    print(A.groupby(['group', 'source']).size().to_string())
    ln = A['description'].str.len()
    print()
    print('  description length (chars): median %d, p90 %d, max %d'
          % (ln.median(), ln.quantile(.9), ln.max()))
    print('  empty or name-only descriptions: %d'
          % int((A['description'].str.len() < 15).sum()))
    print()
    print('  --- samples ---')
    for g in ('orig', 'gen'):
        for _, x in A[A.group == g].head(2).iterrows():
            print('   [%s] %s' % (g, x['feature']))
            print('        %s' % trim(x['description'], 200))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
