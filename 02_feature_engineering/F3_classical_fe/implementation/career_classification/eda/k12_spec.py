# -*- coding: utf-8 -*-
"""
k12 -- writes SPEC_SINGLE_SEASON.md, the authoritative closing specification.

The reviewer's agreed inventory is 15 engineered definitions: 2 common to all positions, 1 for
goalkeepers, 9 common to all outfield positions, 3 for forwards. That inventory is taken as GIVEN
and is NOT revised here; this file preserves it with the research-ready material behind each entry.

IT ALSO CARRIES A CORRECTION I OWE THE REVIEWER.
I reported `(1 - rho) / 2` as the proportion of differently ordered player pairs. That identity
belongs to KENDALL'S TAU, not to Spearman's rho: Spearman is Pearson's correlation computed on
ranks and does not decompose into pair concordance at all. The Spearman measurements themselves
are unaffected and are preserved; what was wrong was the sentence attached to them. The correct
discordance has now been measured directly with Kendall's tau (`k11_kendall.csv`) and is
2.5 to 3 times larger than the figure I quoted. Section 1.3 reports what that does and does not
change.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from _deep import EDA, EV, POS, VER, fmt
from _cfin import BY_ID, definable

DOC = os.path.join(EDA, 'SPEC_SINGLE_SEASON.md')
L = []


def w(s=''):
    L.append(s)


def rd(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


FT = rd('k01_feature_target.csv')
CMP = rd('k01_components.csv')
PR = rd('k01_component_pairs.csv')
CS = rd('k01_class_summary.csv')
VEF = rd('k04_voleff.csv')
VREC = rd('k04_recommendations.csv')
KEN = rd('k11_kendall.csv')
KBP = rd('k11_kendall_bypos.csv')
QS = rd('k07_shapes.csv')
QB = rd('k07_bins.csv')
F24 = rd('k03_f024.csv')

ALL_POS = ['GK', 'DEF', 'MID', 'FWD']
OUT = ['DEF', 'MID', 'FWD']
# the agreed inventory, exactly as the reviewer stated it
INV = [
    ('F041', ALL_POS), ('F042', ALL_POS),
    ('F024', ['GK']),
    ('F001', OUT), ('F009', OUT), ('F005', OUT), ('F086', OUT), ('F087', OUT),
    ('F027', OUT), ('F029', OUT), ('F034', OUT), ('F046', OUT),
    ('F006', ['FWD']), ('Q_XG', ['FWD']), ('Q_SH', ['FWD']),
]
SCOPE = dict(INV)

# research-ready prose: the professional motivation and why the formula expresses it
MOT = {
    'F041': ('The market re-rates a player continuously, and the size of that re-rating over a '
             'single season is a direct statement of how the transfer market changed its mind '
             'about him. Expressed in money it is dominated by players who were already valuable, '
             'which is the point: a rise of EUR 10m is a different event from a rise of EUR 0.2m.',
             'A difference, not a ratio, because the question is the absolute size of the '
             're-rating. The shared level cancels, which is why it is not a restatement of the '
             'valuation itself.'),
    'F042': ('The same re-rating read multiplicatively, so that a rise from EUR 1m to EUR 2m '
             'counts as the same event as EUR 10m to EUR 20m. This is the form in which scouts '
             'and analysts discuss emerging players, for whom the proportional move is the story '
             'and the absolute move is small.',
             'A quotient, so that the unit is a growth factor and the comparison is scale-free. '
             'It is undefined where the starting valuation is zero or absent, which is a genuine '
             'absence of prior pricing rather than a zero.'),
    'F024': ('For a goalkeeper, what share of distribution goes forward separates a keeper who '
             'builds from one who clears. The modern game asks top keepers to play short and '
             'retain possession; a high forward share is characteristic of a keeper whose team '
             'cannot play out, or who is not trusted to.',
             'A share rather than a count, so that it describes HOW a keeper distributes '
             'independently of how often he touches the ball. The measured direction is NEGATIVE, '
             'which is consistent with that reading rather than with a sweeper-keeper story.'),
    'F001': ('Total expected goal contribution. A player who creates chances for himself and one '
             'who creates them for others are doing the same professional job by different means, '
             'and neither component alone ranks them together: a pure finisher and a pure creator '
             'both appear ordinary on the other\'s metric.',
             'A sum, because the two quantities are in the same unit (expected goals) and are '
             'professionally additive -- a chance created for a team-mate and a chance taken '
             'oneself contribute equally to the scoreline.'),
    'F009': ('The realised counterpart of F001: the player\'s direct share in goals scored. Where '
             'F001 measures the quality of the positions and passes, this measures what actually '
             'happened.',
             'A sum, for the same additivity reason, and retained alongside F001 rather than '
             'instead of it because the gap between them is itself professionally meaningful.'),
    'F005': ('What proportion of a player\'s duelling is done going forward. This is a style '
             'statement that is independent of how much duelling he does: a forward who contests '
             'ten duels a game, eight of them attacking, is a different player from a midfielder '
             'who contests ten, three of them attacking.',
             'A share of a genuine parent total -- offensive duels are a subset of duels, '
             'verified with zero excesses across 40,182 player-seasons.'),
    'F086': ('The proportion of a player\'s distribution that attempts to break lines. Smart '
             'passes are the creative risk a player chooses to take; expressed as a share, the '
             'quantity is how much of his passing is spent trying rather than how much he passes.',
             'A share of a verified parent total.'),
    'F087': ('The proportion of distribution that attempts to play a team-mate in behind -- the '
             'most direct form of chance creation by pass, and a choice rather than an outcome.',
             'A share of a verified parent total.'),
    'F027': ('Shots that actually test the goalkeeper, per 90. A shot count rewards a player for '
             'shooting from anywhere; this quantity rewards him only for the attempts that force '
             'a save or find the net.',
             'Volume times success rate, which recovers the count of successful events from the '
             'two quantities the source provides. It is retained BECAUSE the success rate '
             'genuinely varies between players -- see section 1.3.'),
    'F029': ('Through balls that actually find a team-mate, per 90. A through ball is a '
             'high-value, high-risk pass, and the difference between attempting and completing '
             'one is the difference between ambition and execution.',
             'Volume times success rate. This is the most distinct of the eleven constructions '
             'considered, because through-pass accuracy varies more between players than any '
             'other rate in the vocabulary.'),
    'F034': ('Line-breaking passes that actually come off, per 90 -- the executed form of the '
             'ambition F086 measures as a share.',
             'Volume times success rate, distinct for the same reason as F029.'),
    'F046': ('Expected goals per shot: the quality of the positions a player gets into, as '
             'against how often he shoots. It separates a striker who works the ball into the six-'
             'yard box from one who strikes from 25 yards, two players who may have identical '
             'shot counts and identical xG totals for different reasons.',
             'A per-event quality ratio, bounded above by the maximum single-shot xG, and '
             'coherent: zero excesses were found.'),
    'F006': ('How often a forward actually comes away with the ball going forward, per 90. This '
             'is neither how often he tries nor what fraction he wins, and for a forward it is '
             'close to a direct count of successful hold-up and running-in-behind actions.',
             'Volume times success rate. It is a forwards-only construction because for defenders '
             'the same arithmetic reproduces the volume almost exactly, while for forwards it '
             'reorders players substantially.'),
    'Q_XG': ('Whether the relationship between chance volume and career class ACCELERATES rather '
             'than rising evenly. For forwards the measured class rate is flat across most of the '
             'range and then rises sharply at the top: reaching an elite career is not a matter '
             'of being somewhat above average on chance volume, it is a matter of being far above '
             'it.',
             'A squared term carried ALONGSIDE the raw metric, never instead of it, so that a '
             'linear model can bend the fitted relationship. It is NOT an optimum: no turning '
             'point was found anywhere.'),
    'Q_SH': ('The same question for shot volume, with the same measured answer for forwards.',
             'As Q_XG: the square accompanies the raw metric and expresses acceleration, not an '
             'optimum.'),
}

w('# Single-Season Career-Classification Feature Engineering')
w('## Authoritative specification -- CLOSED')
w()
w('**This is the agreed candidate feature representation, before feature selection. It is not the')
w('final model-input vector.** Nothing here is implemented; no shared dataset is modified; no')
w('selection is performed. Development split only; the test split is never read.')
w()
w('The inventory below is the reviewer\'s agreed inventory and is reproduced, not re-derived.')
w('Generated by `k12_spec.py` from the `k01`-`k11` evidence files.')
w()
w('---')
w()
w('## 1. The specification')
w()
w('### 1.1 The agreed inventory: 15 engineered definitions')
w()
w('| scope | count | features |')
w('|---|---:|---|')
w('| all positions | 2 | `F041`, `F042` |')
w('| goalkeepers only | 1 | `F024` |')
w('| all outfield positions | 9 | `F001`, `F009`, `F005`, `F086`, `F087`, `F027`, `F029`, '
  '`F034`, `F046` |')
w('| forwards only | 3 | `F006`, `Q_XG`, `Q_SH` |')
w()
w('| position | engineered features | count |')
w('|---|---|---:|')
for p in ALL_POS:
    got = [c for c, sc in INV if p in sc]
    w('| %s | %s | **%d** |' % (p, ', '.join('`%s`' % c for c in got), len(got)))
w()
w('**All approved original raw inputs are preserved alongside these constructions.** No raw')
w('metric is removed. `foot` and `pos_primary` remain original categorical inputs, un-encoded;')
w('`pos` remains the partitioning key and is not a feature.')
w()
w('Feature definitions are identical between classification Versions A and B.')
w()

# ---------------------------------------------------------------- the correction
w('### 1.2 Definitions and source fields')
w()
w('| id | feature | definition | source fields | unit |')
w('|---|---|---|---|---|')
for cid, sc in INV:
    s = BY_ID[cid]
    w('| `%s` | %s | `%s` | %s | %s |'
      % (cid, s['name'], s['formula'], ', '.join('`%s`' % c for c in s['comps']), s['unit']))
w()

w('### 1.3 A correction to the duplication measure')
w()
w('In the previous round I described `(1 - rho) / 2` as "the share of player pairs the two')
w('quantities order differently". **That is wrong.** The identity between a correlation')
w('coefficient and the proportion of discordant pairs belongs to **Kendall\'s tau**; Spearman\'s')
w('rho is Pearson\'s correlation computed on ranks and does not decompose into pair concordance.')
w('The Spearman measurements are themselves unaffected and are preserved throughout; what was')
w('wrong was the interpretation attached to them.')
w()
w('The discordance has now been measured properly, with Kendall\'s tau:')
w()
w('| id | feature | rho with its volume | tau | what I said | correct discordance |')
w('|---|---|---:|---:|---:|---:|')
for _, r in KEN.sort_values('tau').iterrows():
    mark = ' **(retained)**' if r['id'] in SCOPE else ''
    w('| `%s`%s | %s | %s | %s | %s%% | **%s%%** |'
      % (r['id'], mark, r['name'], fmt(r.rho, 4), fmt(r.tau, 4), fmt(r.pseudo, 2),
         fmt(r.disc, 2)))
w()
_k = KEN.set_index('id')
# WHICH constructions were actually excluded ON THIS TEST. F035 and F097 were excluded for the
# DIRECTION of their association, not for duplication, so they do not belong in a boundary
# comparison about duplication; including them would manufacture an overlap that is not there.
_dup_exc = ['F036', 'F037', 'F028', 'F099', 'F096']
_dup_ret = ['F027', 'F029', 'F034', 'F006']
_bp = KBP.set_index(['id', 'pos'])
w('**What changes.** The true discordance is %s to %s times the figure I quoted. The verbal claim'
  % (fmt((_k.disc / _k.pseudo).min(), 1), fmt((_k.disc / _k.pseudo).max(), 1)))
w('that the excluded constructions "are" their own volume was therefore overstated: `F036`')
w('disagrees with `Passes per 90` about **%s%% of pairs**, not the %s%% I reported -- roughly one'
  % (fmt(float(_k.loc['F036'].disc), 2), fmt(float(_k.loc['F036'].pseudo), 2)))
w('pair in sixteen rather than one in a hundred. That is a materially weaker statement and the')
w('corrected form is the one that belongs in the paper.')
w()
w('**What does not change: the inventory.** The two measures rank the eleven constructions almost')
w('identically (rank agreement **%s**), and under the correct measure the two groups remain'
  % fmt(float(pd.Series(KEN.rho).corr(pd.Series(KEN.tau), method='spearman')), 3))
w('separated, with the boundary between the same constructions as before:')
w()
w('| retained on this test | correct discordance | excluded on this test | correct discordance |')
w('|---|---:|---|---:|')
_rl = [(c, float(_bp.loc[(c, 'FWD')].disc) if c == 'F006'
        else float(KBP[KBP.id == c].disc.min())) for c in _dup_ret]
_el = [(c, float(_k.loc[c].disc)) for c in _dup_exc]
for i in range(max(len(_rl), len(_el))):
    a = ('`%s`%s | %s' % (_rl[i][0], ' (forwards)' if _rl[i][0] == 'F006' else ' (worst position)',
                          fmt(_rl[i][1], 2) + '%')) if i < len(_rl) else ' | '
    b = ('`%s` | %s' % (_el[i][0], fmt(_el[i][1], 2) + '%')) if i < len(_el) else ' | '
    w('| %s | %s |' % (a, b))
w()
w('Every construction retained on the duplication test is above **%s%%** at its weakest position;'
  % fmt(min(x[1] for x in _rl), 2))
w('every construction excluded on it is below **%s%%**. **No recommendation would have changed**,'
  % fmt(max(x[1] for x in _el), 2))
w('so the agreed inventory stands unaltered and nothing is revised unilaterally.')
w()
w('Two clarifications the corrected table makes necessary. First, `F035` and `F097` are absent')
w('from both columns because they were excluded for the DIRECTION of their association, not for')
w('duplication; their discordance (%s%% and %s%%) is irrelevant to this test and quoting it'
  % (fmt(float(_k.loc['F035'].disc), 2), fmt(float(_k.loc['F097'].disc), 2)))
w('beside the others would manufacture an overlap that does not exist. Second, `F006` is listed')
w('at its FORWARDS figure, **%s%%**, because that is the scope in which it was retained; its'
  % fmt(float(_bp.loc[('F006', 'FWD')].disc), 2))
w('pooled median across positions is %s%% and its defender figure only %s%%, which is precisely'
  % (fmt(float(_k.loc['F006'].disc), 2), fmt(float(_bp.loc[('F006', 'DEF')].disc), 2)))
w('why it is a forwards-only construction. Under the corrected measure that restriction is better')
w('supported than it was under the incorrect one.')
w()
w('The same correction applies to the `F004` figure reported last round (rho 0.994 with raw')
w('market value). `F004` is not in the agreed inventory, so the point is now moot, but for the')
w('record its correct discordance is larger than the 0.30% I quoted.')
w()
w('---')
w()

# ---------------------------------------------------------------- per feature
w('## 2. The features')
w()
w('Each entry carries the professional motivation, the definition, the measured relationships,')
w('and the limitations. The narrative emphasises the professional reading; the per-cell detail')
w('lives in the evidence files named at the end.')
w()

GROUPS = [('All positions', [c for c, s in INV if s == ALL_POS]),
          ('Goalkeepers', [c for c, s in INV if s == ['GK']]),
          ('All outfield positions', [c for c, s in INV if s == OUT]),
          ('Forwards', [c for c, s in INV if s == ['FWD']])]

for gname, gids in GROUPS:
    w('### %s' % gname)
    w()
    for cid in gids:
        s = BY_ID[cid]
        sc = SCOPE[cid]
        g = FT[(FT.id == cid) & (FT.pos.isin(sc))]
        w('#### `%s` — %s' % (cid, s['name']))
        w()
        w('`%s`  ·  %s  ·  %s' % (s['formula'], s['unit'], ', '.join(sc)))
        w()
        mot = MOT[cid]
        w('**Professional motivation.** %s' % mot[0])
        w()
        w('**Why this formula expresses it.** %s' % mot[1])
        w()
        if len(g):
            # relationship with the target
            w('**Measured relationship with the classification target.** Median Spearman rho')
            w('**%s** over %d cells; coverage %s.'
              % (fmt(g.rho_y.median(), 3), len(g), fmt(g.coverage.median(), 4)))
            dcols = [c for c in g.columns if c.startswith('d_')]
            if dcols:
                w("Cliff's delta: %s."
                  % '; '.join('%s **%s**' % (c[2:].replace('_vs_', ' vs '), fmt(g[c].median(), 3))
                              for c in dcols))
            w()
            # class distribution
            cq = CS[(CS.id == cid) & (CS.pos.isin(sc))]
            if len(cq):
                parts = []
                for cl in ['Regular', 'Elite', 'Superstar']:
                    gg = cq[cq.cls == cl]
                    if len(gg):
                        parts.append('%s %s' % (cl, fmt(float((gg['median'] * gg.n).sum()
                                                              / gg.n.sum()), 3)))
                w('**Class distribution** (n-weighted median): %s.' % '; '.join(parts))
                w()
            # components
            cm = CMP[(CMP.id == cid) & (CMP.pos.isin(sc))]
            if len(cm):
                w('**Relationship with the original components**, on identical valid rows:')
                w()
                w('| component | rho with the target | rho with the construction |')
                w('|---|---:|---:|')
                for comp, gg in cm.groupby('component'):
                    w('| `%s` | %s | %s |' % (comp, fmt(gg.rho_y.median(), 3),
                                              fmt(gg.rho_feat_comp.median(), 3)))
                w()
            pp = PR[(PR.id == cid) & (PR.pos.isin(sc))]
            if len(pp):
                w('**Relationship between the original variables.** %s.'
                  % '; '.join('rho(`%s`, `%s`) = %s' % (r.a, r.b, fmt(r.rho, 3))
                              for _, r in pp.groupby(['a', 'b']).rho.median()
                              .reset_index().iterrows()))
                w()
        # feature-specific evidence and limits
        if cid in list(KEN['id']):
            kr = _k.loc[cid]
            w('**Distinctness from its volume component.** Kendall tau %s, so the two orderings')
            L[-1] = L[-1] % fmt(kr.tau, 3)
            w('disagree about **%s%%** of player pairs. This is the measure that justified'
              % fmt(kr.disc, 2))
            w('retaining it where six sibling constructions were excluded.')
            w()
        if cid in ('Q_XG', 'Q_SH'):
            qq = QS[(QS.id == cid) & (QS.pos == 'FWD')]
            w('**Evidence for the non-linear form.** Rank statistics cannot bear on this: squaring')
            w('a non-negative variable preserves rank, so rho and Cliff\'s delta are identical for')
            w('`x` and `x^2` by construction. The admissible evidence is the shape of the class')
            w('rate across equal-count bins, measured as convexity against the curve\'s own chord')
            w('with a bootstrap interval. For forwards the interval excludes zero in **both**')
            w('versions (convexity %s and %s), and for defenders and midfielders it does not in'
              % (fmt(qq.convexity.iloc[0], 3), fmt(qq.convexity.iloc[1], 3)))
            w('any cell. **No turning point was found in any cell**, so the construction encodes')
            w('acceleration, not an optimum.')
            w()
            bb = QB[(QB.id == cid) & (QB.pos == 'FWD') & (QB.ver == 'classification_B')]
            if len(bb):
                w('Superstar rate by bin of `%s` (version B, forwards): %s.'
                  % (BY_ID[cid]['comps'][0],
                     ' → '.join(fmt(v, 3) for v in bb.rate)))
                w()
        if cid == 'F024':
            gk = F24[F24.pos == 'GK']
            w('**Why goalkeepers only.** The share separates classes better than BOTH its')
            w('components for goalkeepers in both versions, and for no other position. Outside')
            w('goalkeeping the components are the more informative quantities, so the share earns')
            w('no place there.')
            w()
        # limitations
        lim = []
        if BY_ID[cid].get('den'):
            cov = float(g.coverage.min()) if len(g) else float('nan')
            if np.isfinite(cov) and cov < 0.999:
                lim.append('Undefined where the denominator is zero (minimum coverage %s across '
                           'its cells). Those are GENUINE ZERO-EVENT EXPOSURES, not missing '
                           'source data, and no imputation is prescribed here.' % fmt(cov, 4))
        if cid in ('F041', 'F042'):
            lim.append('Depends on market-value observations at both ends of the season; where '
                       'a valuation is absent the construction is absent, which is a source gap '
                       'rather than a zero.')
        if cid in ('Q_XG', 'Q_SH'):
            lim.append('The shape reading rests on roughly 2% Superstars, so a bin of 100 players '
                       'holds about two; the convexity is reported with a bootstrap interval for '
                       'that reason.')
        if g is not None and len(g) and (g.rho_y_p >= 0.05).any():
            lim.append('Not significant in %d of %d cells in scope.'
                       % (int((g.rho_y_p >= 0.05).sum()), len(g)))
        if lim:
            w('**Limitations.** %s' % ' '.join(lim))
            w()
    w()

w('---')
w()
w('## 3. Limitations carried for the paper')
w()
w('- **Class sizes bound every shape and effect-size reading.** Superstars are about 2% of each')
w('  positional dataset.')
w('- **Versions A and B are not independent replication.** They are two labellings of')
w('  substantially the same player-seasons; agreement between them is a consistency check only.')
w('- **Club Tier is retrospective**, and that limitation is preserved unchanged.')
w('- **Single season only.** No career history is used in this specification.')
w('- **No imputation, normalisation or other preprocessing is prescribed.** Genuine zero-event')
w('  exposure, undefined ratios and missing source information are distinguished and reported')
w('  separately.')
w('- **The duplication measure was corrected** (section 1.3); the Spearman measurements stand and')
w('  the inventory is unaffected.')
w()
w('## 4. Evidence files')
w()
w('`k01_feature_target.csv`, `k01_components.csv`, `k01_component_pairs.csv`,')
w('`k01_class_summary.csv`, `k02_*` (F052), `k03_*` (composition), `k04_*` (successful volume),')
w('`k05_*` (interactions), `k06_*` (exposure), `k07_*` (quadratic shapes), `k11_kendall.csv`')
w('(the corrected discordance). Verifier: `k10_verify.py`.')
w()

with open(DOC, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L) + '\n')
print('   k12 wrote SPEC_SINGLE_SEASON.md (%d lines)' % len(L))
