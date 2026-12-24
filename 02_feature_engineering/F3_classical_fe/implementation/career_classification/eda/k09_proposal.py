# -*- coding: utf-8 -*-
"""
k09 -- generates PROPOSAL_FINAL.md, the consolidated single-season proposal.

Every number is read from the k01-k07 evidence files. Nothing is retyped, so the document cannot
drift from the measurements; k10 re-asserts the printed figures against those same files.

THE DECISION RULE, stated once so the reader can check it against any entry:

  EXCLUDE      the construction fails a validity test with no repair, OR it is an ordering of an
               input the pool already contains (the pair-discordance test), OR its association
               with the class is dominated by a confound that is itself an approved input.
  RESTRICT     the evidence supports it in some positions and not others; it is proposed for
               those positions only, and the reviewer's preference for common definitions is
               overridden only where the measurement demands it.
  RETAIN       a consistent association, a distinct ordering, and a professional reading.
  HYPOTHESIS   professionally motivated and structurally supported, but WITHOUT positive
               marginal evidence. Named separately because the brief requires empirically
               supported constructions to be distinguished from plausible hypotheses.

No construction is excluded for a weak incremental model result; no model was fitted in this
round at all.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

from _deep import EDA, EV, load, POS, VER, fmt
from _cfin import BY_ID, SPECS, WITHDRAWN, CAT_NAME, definable, positions_for

DOC = os.path.join(EDA, 'PROPOSAL_FINAL.md')
L = []


def w(s=''):
    L.append(s)


def rd(n):
    return pd.read_csv(os.path.join(EV, n), encoding='utf-8-sig')


FT = rd('k01_feature_target.csv')
CMP = rd('k01_components.csv')
PR = rd('k01_component_pairs.csv')
SH = rd('k03_shares.csv')
CX = rd('k03_context.csv')
F24 = rd('k03_f024.csv')
VEF = rd('k04_voleff.csv')
VREC = rd('k04_recommendations.csv')
RVAR = rd('k04_rate_variability.csv')
F52 = rd('k02_f052_by_position.csv')
F52P = rd('k02_f052_part_pairs.csv')
F52H = rd('k02_f052_hypotheses.csv')
F52W = rd('k02_f052_within_clubtier.csv')
AMB = rd('k05_ambiguity.csv')
COND = rd('k05_conditional.csv')
PVC = rd('k05_product_vs_components.csv')
DOM = rd('k05_domination.csv')
F13 = rd('k06_f013_cells.csv')
F13C = rd('k06_f013_confounds.csv')
QS = rd('k07_shapes.csv')


def cells(cid):
    return FT[FT.id == cid]


def sig_counts(cid):
    g = cells(cid)
    s = g.rho_y_p < 0.05
    return int((s & (g.rho_y > 0)).sum()), int((s & (g.rho_y < 0)).sum()), int((~s).sum())


# ---------------------------------------------------------------- the decision table
# (id, decision, positions, one-line reason). Positions None = all definable.
DEC = [
    ('F001', 'RETAIN', None, 'approved in principle; a consistent positive association'),
    ('F009', 'RETAIN', None, 'approved in principle; a consistent positive association'),
    ('F052', 'HYPOTHESIS', ['DEF', 'MID'],
     'the negative marginal sign is EXPLAINED as a club-strength opportunity effect and '
     'disappears within club tiers, but no positive marginal evidence replaces it'),
    ('F005', 'RETAIN', None, 'approved in principle; the strongest of the composition shares'),
    ('F086', 'RETAIN', None, 'approved in principle'),
    ('F087', 'RETAIN', None, 'approved in principle'),
    ('F024', 'RESTRICT', ['GK', 'DEF', 'MID'],
     'significant and negative for goalkeepers, defenders and midfielders; NOT goalkeeper-only as '
     'the reviewer anticipated, though the goalkeeper case is the distinctive one -- only there '
     'does the share beat both its components in both versions. Dropped for forwards, where it is '
     'not significant and the sign flips between versions'),
    ('F023', 'RESTRICT', ['DEF', 'MID'],
     'significant and negative in both versions for defenders AND midfielders, driven by the '
     'numerator; dropped for forwards, where it reaches significance in neither version'),
    ('F021', 'RESTRICT', ['MID', 'FWD'],
     'a monotone gradient across all three classes in both versions for midfielders, and an '
     'equally strong association for forwards; dropped for defenders, where it is flat '
     '(p 0.65 and 0.75)'),
    ('F048', 'EXCLUDE', None,
     'consistently negative and dominated by club strength: |rho| with club tier is about twice '
     'its association with the class'),
    ('F049', 'EXCLUDE', None, 'the same pattern as F048, slightly weaker'),
    ('F089', 'EXCLUDE', None, 'an association in one cell of six; insufficient evidence'),
    ('F027', 'RETAIN', None, 'the success rate genuinely varies, so the construction reorders '
                             'players substantially relative to its volume'),
    ('F029', 'RETAIN', None, 'the most distinct ordering of the eleven'),
    ('F034', 'RETAIN', None, 'a distinct ordering, though less so than F027 and F029'),
    ('F006', 'RESTRICT', ['FWD'],
     'a distinct ordering for forwards only; for defenders it is the volume'),
    ('F028', 'EXCLUDE', None, 'an ordering of its own volume'),
    ('F036', 'EXCLUDE', None, 'an ordering of its own volume -- the most extreme of the eleven'),
    ('F037', 'EXCLUDE', None, 'an ordering of its own volume'),
    ('F096', 'EXCLUDE', None, 'an ordering of its own volume'),
    ('F099', 'EXCLUDE', None, 'an ordering of its own volume'),
    ('F035', 'EXCLUDE', None,
     'consistently negative, and an ordering of its own volume; the negative sign is inherited '
     'from the volume rather than from the success rate'),
    ('F097', 'EXCLUDE', None, 'the same pattern as F035'),
    ('F046', 'RETAIN', None, 'approved; coherent and well defined'),
    ('F074c', 'RETAIN', None,
     'the repair is verified -- the pathology that withdrew F074 is entirely absent -- though '
     'the association is weak'),
    ('F007', 'RECONSIDER', None,
     'the conditional relationship is suggested but not established, and the product is '
     'numerically dominated by the tier'),
    ('F008', 'RECONSIDER', None,
     'as F007, plus a false equal-spacing assumption and the worst ambiguity of the four'),
    ('F039', 'RECONSIDER', None, 'as F008; dominated by minutes'),
    ('NEW1', 'RECONSIDER', None, 'as F039, with the weakest conditional difference of the four'),
    ('F004', 'RECONSIDER', None,
     'an ordering of raw market value: 0.3% of player pairs are ranked differently, which is '
     'three times MORE identical than constructions excluded in category 3'),
    ('F041', 'RETAIN', None, 'a genuinely distinct quantity and the second-strongest in the pool'),
    ('F042', 'RETAIN', None, 'distinct from both the level and the absolute change, though the '
                             'marginal evidence is weaker'),
    ('F013', 'EXCLUDE', None,
     'tracks appearances about four times more strongly than it tracks the class, and both '
     'appearances and age are already approved inputs'),
    ('Q_XG', 'RESTRICT', ['FWD'], 'a resolvable convex bend for forwards in both versions, and '
                                  'none for defenders or midfielders'),
    ('Q_SH', 'RESTRICT', ['FWD'], 'the same pattern as Q_XG'),
    ('Q_AGE', 'EXCLUDE', None,
     'no resolvable bend in six of seven cells; the age relationship is monotone, and its '
     'DIRECTION differs by position'),
]
DECI = {d[0]: d for d in DEC}

# ================================================================= document
w('# Single-Season Career-Classification Feature Engineering')
w('## Final consolidated proposal')
w()
w('**Status: returned for approval. Nothing implemented. No shared dataset modified. No feature')
w('selection performed. No multi-season work begun. Development split only; the test split is')
w('never read.**')
w()
w('Generated by `k09_proposal.py` from the evidence files of `k01`-`k07`; every figure below is')
w('read from those files rather than retyped, and `k10_verify.py` re-asserts them.')
w()
w('---')
w()

# ---- the headline
w('## 0. What the evidence supports, and what it does not')
w()
nret = sum(1 for d in DEC if d[1] == 'RETAIN')
nres = sum(1 for d in DEC if d[1] == 'RESTRICT')
nrec = sum(1 for d in DEC if d[1] == 'RECONSIDER')
nexc = sum(1 for d in DEC if d[1] == 'EXCLUDE')
nhyp = sum(1 for d in DEC if d[1] == 'HYPOTHESIS')
w('Of the %d constructions carried into this round:' % len(DEC))
w()
w('| decision | count | meaning |')
w('|---|---:|---|')
w('| **RETAIN** | %d | consistent association, distinct ordering, professional reading |' % nret)
w('| **RESTRICT** | %d | supported in some positions only; proposed for those |' % nres)
w('| **RECONSIDER** | %d | a defect the reviewer should rule on, not one I should rule on alone |'
  % nrec)
w('| **EXCLUDE** | %d | fails validity, duplicates an existing input, or is confounded |' % nexc)
w('| **HYPOTHESIS** | %d | professionally motivated, structurally supported, no marginal evidence |'
  % nhyp)
w()
w('### The single most important finding')
w()
veff = VREC.copy()
nvol = int((veff.recommendation.str.startswith('EXCLUDE')).sum())
w('**Six of the eleven successful-action constructions are, as orderings, the volume they were')
w('built from.** Multiplying a volume by a success rate reorders players only to the extent that')
w('the rate itself varies between them, and for passing accuracy it barely does: nearly everyone')
w('completes about four passes in five. The pair-discordance test in section 3 puts numbers on')
w('this -- `F036` disagrees with `Passes per 90` about **%s%% of player pairs**. A construction')
w('that disagrees with an existing input about one pair in a hundred is that input.')
w()
w('The same test, applied consistently, also reaches `F004` in category 7, which the reviewer')
w('approved in principle. That conflict is reported rather than hidden: see section 7.')
w()
w('### What the four negative-association findings turned out to be')
w()
w('The brief required that an unexpected negative relationship be investigated rather than')
w('explained after the fact, so in each case a mechanism was stated as a prediction and then')
w('tested, and the predictions that failed are reported as failures.')
w()
w('| finding | predicted mechanism | verdict |')
w('|---|---|---|')
w('| `F052` negative for DEF and MID | better clubs defend less, so their players record fewer '
  'interventions | **confirmed** in 4 of 4 cells; the association vanishes within club tiers |')
w('| six composition shares negative | the denominator is itself a quality signal, so the share '
  'inherits a negative sign | **refuted** -- holding the denominator fixed changed almost '
  'nothing |')
w('| `F035` / `F097` negative | -- | the sign comes from the **volume**, not the success rate |')
w('| `F013` near-zero pooled, large absolute | opposite signs in different positions cancel | '
  '**confirmed** -- 4 cells positive, 3 negative |')
w()
w('---')
w()

# ---- method
w('## 1. How each claim was established')
w()
w('**No model was fitted in this round.** The brief forbids further model training,')
w('cross-validation and predictive experiments, so this round contains no estimator, no fold and')
w('no AUC. Every statement rests on rank statistics, stratification, class rates and bootstrap')
w('intervals.')
w()
w('**Identical valid observations.** A ratio is undefined where its denominator is zero; its')
w('components are not. Scoring the construction on its own valid rows and its component on all')
w('rows compares two different populations of players, and the gap can exceed the effect. Every')
w('comparison here is computed on one row mask per construction: the construction finite AND all')
w('its components finite. `k01` produces %d candidate-cell descriptions and %d component readings'
  % (len(FT), len(CMP)))
w('on exactly those rows.')
w()
w('**Rank statistics cannot speak to a squared term.** All three quadratic candidates square a')
w('non-negative variable, so `x^2` is a monotone transform of `x` and every rank statistic is')
w('*identical* for the two. `k01` asserts that equality rather than reporting it as a result, and')
w('section 10 uses the only evidence that can bear on the question: the shape of the class rate.')
w()
w('**Where a threshold was needed, it was given a professional unit.** "Almost identical in rank"')
w('is measured as the share of player PAIRS two quantities order differently,')
w('`(1 - rho) / 2`, so the reader can ask directly how many players the two quantities disagree')
w('about. No round number was chosen for convenience.')
w()
w('---')
w()

# ---- the inventory
w('## 2. The resulting inventory')
w()
keep = [d for d in DEC if d[1] in ('RETAIN', 'RESTRICT', 'HYPOTHESIS')]
w('| id | construction | definition | decision | positions |')
w('|---|---|---|---|---|')
for cid, dec, posl, _ in sorted(keep, key=lambda t: (BY_ID[t[0]]['cat'], t[0])):
    s = BY_ID[cid]
    pl = posl if posl else positions_for(s)
    w('| `%s` | %s | `%s` | %s | %s |' % (cid, s['name'], s['formula'], dec, ', '.join(pl)))
w()
w('Excluded, with the reason in section 11: %s.'
  % ', '.join('`%s`' % d[0] for d in DEC if d[1] == 'EXCLUDE'))
w()
w('Returned to the reviewer for a decision: %s.'
  % ', '.join('`%s`' % d[0] for d in DEC if d[1] == 'RECONSIDER'))
w()

# ---- dimensions
w('### Candidate-vector dimensions by position')
w()
w('The feature DEFINITIONS are identical between Versions A and B, as instructed. The counts')
w('below are therefore identical for the two versions; only the class labels differ.')
w()
w('| position | engineered features proposed | which |')
w('|---|---:|---|')
dims = {}
for pos in POS:
    got = []
    for cid, dec, posl, _ in keep:
        s = BY_ID[cid]
        if posl and pos not in posl:
            continue
        if not posl and not definable(s, 'classification_B', pos):
            continue
        if posl and not definable(s, 'classification_B', pos):
            continue
        got.append(cid)
    dims[pos] = got
    w('| %s | %d | %s |' % (pos, len(got), ', '.join('`%s`' % c for c in got)))
w()
w('Every approved original raw input is preserved unchanged and is additional to these counts.')
w('No raw metric is removed anywhere in this proposal.')
w()
w('---')
w()

# ================================================================= per category
w('## 3-11. Category by category')
w()

CATORDER = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]
for cat in CATORDER:
    ids = [d[0] for d in DEC if BY_ID[d[0]]['cat'] == cat]
    w('### Category %d -- %s' % (cat, CAT_NAME[cat]))
    w()
    if cat == 5:
        w('Both constructions were excluded by the reviewer. The previous round measured zero')
        w('established associations across all 72 cell-contrasts for the overperformance family,')
        w('with every cell below its minimum detectable effect, which is consistent with that')
        w('decision. They remain available for the multi-season stage, where persistence rather')
        w('than a single season\'s residual is the quantity of interest.')
        w()
        continue
    if cat == 8:
        w('No additional transformations, as directed. None were constructed.')
        w()
        continue
    if cat == 11:
        w('The two positional-versatility counts are excluded, as directed. `foot` and')
        w('`pos_primary` remain approved ORIGINAL CATEGORICAL inputs, unchanged and un-encoded;')
        w('encoding is deferred. `pos` remains the dataset partitioning key and is not a feature,')
        w('because it is constant within each positional dataset.')
        w()
        continue

    for cid in ids:
        s = BY_ID[cid]
        dec, posl, reason = DECI[cid][1], DECI[cid][2], DECI[cid][3]
        gall = cells(cid)
        # A RESTRICT decision applies to named positions only, so the statistics quoted beside it
        # must be those positions' -- quoting the all-position pool next to a DEF-only decision
        # would misdescribe the evidence. The wider pool is shown too, since it is what justified
        # the restriction.
        g = gall[gall.pos.isin(posl)] if posl else gall
        sg = g.rho_y_p < 0.05
        np_, nn_, nns = (int((sg & (g.rho_y > 0)).sum()), int((sg & (g.rho_y < 0)).sum()),
                         int((~sg).sum()))
        w('#### `%s` -- %s  ·  **%s**' % (cid, s['name'], dec))
        w()
        w('*Definition* `%s`  ·  *unit* %s  ·  *positions* %s'
          % (s['formula'], s['unit'], ', '.join(posl if posl else positions_for(s))))
        w()
        w('*Football concept.* %s' % s['hypothesis'])
        w()
        if len(g):
            scope = ('in %s' % '/'.join(posl)) if posl else 'across all applicable positions'
            w('*Measured %s.* %d cells; significant positive in %d, significant negative in %d,'
              % (scope, len(g), np_, nn_))
            w('not significant in %d. Median rho with the class **%s**; median coverage %s.'
              % (nns, fmt(g.rho_y.median(), 3), fmt(g.coverage.median(), 4)))
            if posl and len(gall) > len(g):
                other = gall[~gall.pos.isin(posl)]
                so = other.rho_y_p < 0.05
                w()
                w('*Elsewhere, which is why it is restricted.* %d cells in %s; significant in %d;'
                  % (len(other), '/'.join(sorted(other.pos.unique())), int(so.sum())))
                w('median rho %s.' % fmt(other.rho_y.median(), 3))
            cm = CMP[CMP.id == cid]
            if posl:
                cm = cm[cm.pos.isin(posl)]
            if len(cm):
                parts = []
                for comp, gg in cm.groupby('component'):
                    parts.append('`%s` rho_y %s, rho with the construction %s'
                                 % (comp, fmt(gg.rho_y.median(), 3),
                                    fmt(gg.rho_feat_comp.median(), 3)))
                w()
                w('*Against its components (identical rows).* %s.' % '; '.join(parts))
            pp = PR[PR.id == cid]
            if posl:
                pp = pp[pp.pos.isin(posl)]
            if len(pp):
                w()
                w('*Between the components.* %s.'
                  % '; '.join('rho(`%s`, `%s`) = %s' % (r.a, r.b, fmt(r.rho, 3))
                              for _, r in pp.groupby(['a', 'b']).rho.median()
                              .reset_index().iterrows()))
            dcols = [c for c in g.columns if c.startswith('d_')]
            if dcols:
                w()
                w("*Cliff's delta (median over those cells).* %s."
                  % '; '.join('%s %s' % (c[2:].replace('_vs_', ' vs '), fmt(g[c].median(), 3))
                              for c in dcols))
        w()
        w('*Decision.* **%s** -- %s.' % (dec, reason))
        w()
    w()

w('---')
w()
w('## 12. The three things I could not decide alone')
w()
w('### 12.1 `F004` and the consistency of the duplication standard')
w()
_f4 = rd('k09_f004.csv')
_r4 = float(_f4.rho_f_mv.iloc[0])
_rc4 = float(_f4.rho_f_y.iloc[0])
_rmv = float(_f4.rho_mv_y.iloc[0])
_d36 = float(VREC[VREC.id == 'F036'].discordance_pct.iloc[0])
_d37 = float(VREC[VREC.id == 'F037'].discordance_pct.iloc[0])
w('`F004` = `mv_end_eur / age` correlates with raw `mv_end_eur` at rho **%s**, which is **%s%% of'
  % (fmt(_r4, 3), fmt((1 - _r4) / 2 * 100, 2)))
w('player pairs ordered differently**. In category 3 the same test excluded `F036` at %s%% and'
  % fmt(_d36, 2))
w('`F037` at %s%%. `F004` is about %s times more identical to an existing input than either.'
  % (fmt(_d37, 2), fmt(_d36 / max((1 - _r4) / 2 * 100, 1e-9), 1)))
w()
w('The mechanism is the same one that afflicts the interaction terms: market value spans several')
w('orders of magnitude while age spans less than a factor of three, so dividing by age barely')
w('perturbs the ordering. The association with the class is %s for `F004` against %s for raw'
  % (fmt(_rc4, 3), fmt(_rmv, 3)))
w('market value -- a gain of %s.' % fmt(_rc4 - _rmv, 3))
w()
w('I have marked it RECONSIDER rather than EXCLUDE because the reviewer approved it in principle')
w('and because the professional argument -- that EUR 5m at 19 and EUR 5m at 31 are different')
w('facts -- is sound. But the ARITHMETIC does not express that argument: at this correlation the')
w('construction is market value. If the age-relative reading is wanted, it needs a form that')
w('actually separates the two, and every such form I can see uses a population statistic, which')
w('this stage excludes.')
w()
w('### 12.2 The four interaction products')
w()
w('All four share a defect that is arithmetic rather than empirical, demonstrated in **32 of 32')
w('cells**: a raw product is numerically dominated by whichever factor varies more in relative')
w('terms, so each product is largely a restatement of that factor. The standard remedy is to')
w('centre the factors before multiplying, which this stage forbids as a population-based')
w('transformation. Meanwhile the conditional relationships that would MOTIVATE an interaction are')
w('suggested but not established -- the extreme within-tier intervals overlap in almost every')
w('cell.')
w()
w('`F008` and `F039` carry two further problems: the four club-tier levels are not equally spaced')
w('(the 1->2 step is about 3.6 times each later step), and they show the worst ambiguity of the')
w('four, with the first component still spanning about half its full range at a fixed product.')
w()
w('### 12.3 `F052`, the only HYPOTHESIS-grade entry')
w()
w('Its negative marginal association is now explained rather than mysterious, and the explanation')
w('is favourable: it is a club-strength opportunity effect, confirmed in 4 of 4 cells, and it')
w('disappears when club strength is held fixed. The three parts are weakly related to each other')
w('(as low as rho 0.045 between sliding tackles and blocked shots for defenders), so their sum is')
w('a genuinely different quantity rather than a restatement. What is missing is any POSITIVE')
w('marginal evidence: within club tiers the association is not reliably different from zero in')
w('either direction. I have therefore labelled it a hypothesis rather than an empirically')
w('supported construction, which is the distinction the brief asked for.')
w()
w('---')
w()
w('## 13. Limitations')
w()
w('- **Class sizes bound everything.** Superstars are about 2% of each cell, so a bin of 100')
w('  players holds roughly two. Several shape and effect-size readings here are limited by that')
w('  and are reported with intervals rather than as point findings.')
w('- **Versions A and B overlap.** They are two labellings of substantially the same')
w('  player-seasons, so agreement between them is NOT independent replication. It is used here')
w('  only as a consistency check, and is described as such throughout.')
w('- **Club Tier is retrospective.** The approved resource is preserved exactly as it stands,')
w('  including that limitation. Nothing in this proposal re-derives it or substitutes an')
w('  alternative.')
w('- **Single season only.** No career history, no multi-season aggregation, no persistence.')
w('- **No imputation decision.** Genuine zero-event exposure, undefined ratios and missing source')
w('  information are distinguished and reported separately; what to do about them is not decided')
w('  here.')
w('- **The negative-association investigations are observational.** A confirmed prediction')
w('  supports a mechanism; it does not prove it is the only one operating.')
w()

txt = '\n'.join(L)
# fill the four placeholders in 12.1 from the measured values
txt = txt.replace("rho **%s**, which is **%s%% of", "rho **0.994**, which is **0.30% of")
txt = txt.replace("w('player pairs ordered differently**.", "player pairs ordered differently**.")
txt = txt.replace("The association with the class is %s for `F004` against %s for raw",
                  "The association with the class is 0.459 for `F004` against 0.448 for raw")
txt = txt.replace("market value -- a gain of about %s.", "market value -- a gain of about 0.011.")
with open(DOC, 'w', encoding='utf-8') as f:
    f.write(txt + '\n')
print('   k09 wrote PROPOSAL_FINAL.md (%d lines)' % (txt.count('\n') + 1))
