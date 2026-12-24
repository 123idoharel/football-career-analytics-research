# -*- coding: utf-8 -*-
"""
J07 -- THE CONSOLIDATED PROPOSAL (the deliverable)

Writes PROPOSAL_44.md: all 44 candidates, each with the reviewer's four required elements, the
measured evidence, the applicable positions, coverage, limitations, and a recommendation with an
explicit reason. Also writes the candidate inventory and vector dimensions per positional group
and classification version, and the separate section for proposals that EMERGED from the
measurement rather than being on the approval list.

THE RECOMMENDATION RULE, STATED SO IT CAN BE CHECKED
  EXCLUDE     only for a VALIDITY failure with no repair inside the approved vocabulary.
  AMEND       a validity failure WITH a repair, or a definition whose stated form does not match
              what it measures.
  RECONSIDER  valid and professionally meaningful, but the empirical motivation does not hold up
              consistently -- typically it reverses or vanishes between versions or positions.
  RETAIN      valid, professionally meaningful, and empirically motivated.

  NO CANDIDATE IS EXCLUDED ON THE INCREMENTAL AUC TABLE. That is the reviewer's explicit
  instruction and the rule above does not contain a route by which it could happen. Where the
  incremental evidence is weak the candidate is RETAINED and the weakness is recorded, because
  redundancy reduction is the selection stage's job, not this one's.

Run from the repository root:  python -X utf8 -W ignore -I <this file>
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd
from _deep import EV, EDA, POS, VER, load, metrics, fmt, Out
from _c44 import (SPECS, BY_ID, CAT_NAME, NEW_IDS, SHARES, VOLEFF, RATIOS, SUMS, DIFFS,
                  INTERACT, SQUARES, definable, positions_for, build_cell)

PW = pd.read_csv(os.path.join(EV, 'j01_part_whole.csv'), encoding='utf-8-sig')
ZU = pd.read_csv(os.path.join(EV, 'j01_zero_undefined.csv'), encoding='utf-8-sig')
CCD = pd.read_csv(os.path.join(EV, 'j03_constituents.csv'), encoding='utf-8-sig')
ESD = pd.read_csv(os.path.join(EV, 'j03_effect_sizes.csv'), encoding='utf-8-sig')
GSD = pd.read_csv(os.path.join(EV, 'j03_group_summaries.csv'), encoding='utf-8-sig')
INC = pd.read_csv(os.path.join(EV, 'j02_incremental.csv'), encoding='utf-8-sig')
QD = pd.read_csv(os.path.join(EV, 'j05_quadratic.csv'), encoding='utf-8-sig')
SHP = pd.read_csv(os.path.join(EV, 'j05_shape.csv'), encoding='utf-8-sig')
FT = pd.read_csv(os.path.join(EV, 'j04_formal_test.csv'), encoding='utf-8-sig')
SPR = pd.read_csv(os.path.join(EV, 'j04_spread.csv'), encoding='utf-8-sig')
INC_C = INC[INC.scope == 'components']
INC_B = INC[INC.scope == 'broad_block']

# --------------------------------------------------------------------- the four elements
# element 1 (observed relationship) and element 3 (why this formula) are arguments, written here
# once per candidate and keyed by id. Every one of them names the measurement it rests on.
MOTIV = {
    'F001': ('xG and xA are weakly correlated with each other (rho %(rho)s), so a forward who '
             'creates chances for himself and one who creates them for others are not ranked '
             'together by either column alone.',
             'Both summands are already per 90 and both are measured in expected goals, so their '
             'sum is the total expected goal contribution the player generates -- the quantity a '
             'recruiter actually means by "involvement in scoring".'),
    'F009': ('Goals and assists are the realised counterparts of xG and xA and are similarly '
             'weakly related to each other.',
             'The same addition on realised events. Carried beside F001 it lets the pair express '
             'realised-versus-expected without either being a transformation of the other.'),
    'F052': ('Interceptions, sliding tackles and shots blocked are three ways of ending an '
             'opponent attack, and no single one of them is a complete record of a defender doing '
             'so; which one appears depends heavily on the role and the system.',
             'A sum of three per-90 counts of the same professional act -- a defensive '
             'intervention -- so the total is role-robust where each part is role-dependent. '
             'This is the one candidate that improved on its WHOLE raw block (delta +0.0221).'),
    'F046': ('xG and shot volume are only partly related: shot count does not determine chance '
             'quality.', 'xG divided by shots is expected goals PER ATTEMPT, a bounded quality '
             'measure that separates a player who takes many poor shots from one who waits. The '
             'bound holds -- 0 excesses in 4,429 player-seasons.'),
    'F075': ('Assists and xA diverge substantially in a single season.',
             'The ratio expresses realised assists as a multiple of expected, which is the '
             'standard professional reading of finishing luck on the creative side. Exceeding 1 '
             'is the signal, not a defect.'),
    'F077': ('Goals and xG diverge substantially in a single season; 1,431 player-seasons '
             'out-score their xG.',
             'Goals as a multiple of xG -- the canonical overperformance statement. Undefined '
             'where xG is exactly zero, which is a genuine zero exposure, not missing data.'),
    'F056': ('The same divergence as F075, on the scale of the events themselves.',
             'A difference, not a ratio, so it is defined for every player including those with '
             'zero xA, and it is in goals-per-90 units a reader can interpret directly. It is '
             'the complement the reviewer asked for, not a duplicate: ratio and difference rank '
             'players differently at low volume.'),
    'F057': ('The same for goals against xG.',
             'A per-90 difference: how many goals above expectation the player actually scored. '
             'Defined everywhere; the ratio F077 is not.'),
    'F004': ('Market value and age are both strongly associated with the outcome and with each '
             'other, so a valuation means something different at 19 than at 29.',
             'Dividing by age puts the valuation on a per-career-stage basis. The base it must '
             'improve on is already very strong (AUC 0.84), which is why its incremental number '
             'is small.'),
    'F041': ('Start and end valuations are highly correlated, so their LEVEL is nearly one '
             'quantity -- but their DIFFERENCE is not contained in either.',
             'A difference in EUR, expressing the season\'s re-rating by the market. Note that '
             'the end valuation is set after the season is played.'),
    'F042': ('The same observation on a multiplicative scale.',
             'A growth factor, which treats a rise from 1M to 2M as the same event as 10M to '
             '20M. Heavy-tailed -- the maximum observed is 120x -- and undefined where the start '
             'valuation is missing, which is a source gap, not a zero.'),
    'F013': ('Minutes and matches are strongly related but not identical: two players with the '
             'same minutes can have played very different numbers of matches.',
             'Minutes per match separates a regular starter from a frequent substitute at equal '
             'total exposure, which is a selection-status statement rather than a volume one.'),
    'F002': ('Measured in the preceding round and re-measured here: superstar FORWARDS are '
             'listed at fewer positions than other forwards, with intervals excluding zero in '
             'both versions. Null for defenders, midfielders and goalkeepers.',
             'A count of the distinct positions the player is recorded at -- the simplest '
             'expression of specialisation. Censored at 3, because `pos_list` holds at most '
             'three.'),
    'F003': ('The same relationship at a coarser grain; spanning two positional GROUPS is a '
             'different fact from two positions inside one group.',
             'A count of distinct positional groups. Constant for goalkeepers, so it carries no '
             'information there.'),
}

CONSEQ = {
    'F044': 'EXCLUDE',
    'F074': 'AMEND',
}

# The two defective ratios still require all four elements. Stating the motivation and then the
# defect is more useful to the reviewer than omitting the motivation because the verdict is
# negative: the professional question each was asked is a real one, and section 12 proposes a
# repair for the one that has one.
MOTIV['F044'] = (
    'Deep completions and passes to the final third are strongly related, and a player who '
    'delivers many final-third passes is not necessarily one whose passes ARRIVE near goal.',
    'The INTENT -- what share of the final-third delivery actually reaches the danger '
    'zone -- is a real professional question. The EXECUTION fails: the denominator does not '
    'contain the numerator, so the quotient is not that share. See the recommendation.')
MOTIV['F074'] = (
    'xA and key passes are strongly correlated (rho 0.80-0.85) but not interchangeable: a player '
    'can accumulate expected assists without registering a key pass.',
    'The INTENT -- the quality of each chance a player creates, as against how many he creates '
    '-- is sound and is exactly the creative counterpart of F046. The EXECUTION divides by the '
    'wrong event set. See the recommendation and proposal P1.')


def _rho(cid):
    g = CCD[CCD.id == cid]
    return fmt(g.rho.mean(), 3) if len(g) else 'n/a'


def inc_row(cid):
    g = INC_C[INC_C.id == cid]
    if not len(g):
        return None
    return dict(cells=len(g), base=g.auc_base.mean(), delta=g.delta.mean(),
                excess=g.excess.mean(), beats=int(g.beats_null.sum()),
                p95=int(g.beats_null_p95.sum()))


def broad_row(cid):
    g = INC_B[INC_B.id == cid]
    if not len(g):
        return None
    return dict(cells=len(g), block=int(g.n_components.mean()), base=g.auc_base.mean(),
                delta=g.delta.mean(), excess=g.excess.mean(), beats=int(g.beats_null.sum()))


def ev_row(cid):
    g = ESD[ESD.id == cid]
    rs = g[g.contrast == 'Reg|Sup']
    return dict(cells=g.id.count(), est=int(g.established.sum()),
                est_rs=int(rs.established.sum()), cells_rs=len(rs),
                delta_rs=rs.delta.mean() if len(rs) else np.nan,
                max_abs=float(g.delta.abs().max()),
                est_es=int(g[g.contrast == 'Eli|Sup'].established.sum()),
                powered=int(g.powered.sum()), coverage=g.coverage.mean())


def decide(cid):
    """Returns (verdict, reason). See the rule in the module docstring."""
    if cid in CONSEQ:
        if CONSEQ[cid] == 'EXCLUDE':
            return 'EXCLUDE', ('the denominator is not a parent total -- 62 player-seasons have '
                               'more deep completions than passes to the final third, and deep '
                               'completed crosses exceed deep completions in 504 of 1,154 '
                               'defender-seasons. The quotient is not the rate its definition '
                               'claims, and no repair exists inside the approved vocabulary')
        return 'AMEND', ('the denominator counts a narrower event set than the numerator accrues '
                         'over: 116 player-seasons have zero key passes but positive xA, so the '
                         'ratio is undefined exactly where the numerator is informative. '
                         '`Shot assists per 90` is the event set xA is accumulated over, is '
                         'already approved, and repairs the construction')
    e = ev_row(cid)
    q = QD[QD.id == cid]
    if len(q):
        # A POSITION IS SUPPORTED only if the curvature helps in BOTH versions and clears the
        # random-column null in at least one. A result that reverses sign between versions is
        # the signature of noise, not of a shape, and must not be read as half-support.
        sup, contra = [], []
        for pos, g in q.groupby('pos'):
            if (g.excess > 0).all() and bool(g.beats_p95.any()):
                sup.append(pos)
            elif (g.excess > 0).any() and (g.excess <= 0).any():
                contra.append(pos)
        notsup = [p for p in q.pos.unique() if p not in sup]
        if not sup:
            why = ('the sign of the effect REVERSES between versions (%s), which is the signature '
                   'of noise rather than of a shape' % ' and '.join(
                       '%s: %s' % (r.version[-1], fmt(r.excess, 4)) for r in q.itertuples())
                   if contra else
                   'no cell clears the random-column null at its 95th percentile')
            return 'RECONSIDER', why
        if notsup:
            return 'RETAIN', ('the curvature holds in both versions for %s and clears the null '
                              'in %d cell(s) there, but FAILS in both versions for %s -- '
                              'restrict it to the positions where it is measured'
                              % (', '.join(sup),
                                 int(q[q.pos.isin(sup)].beats_p95.sum()), ', '.join(notsup)))
        return 'RETAIN', ('the curvature holds in BOTH versions for %s, clears the random-column '
                          'null in %d of %d cells, and the binned class rate shows the same shape '
                          'before any model is fitted'
                          % (', '.join(sup), int(q.beats_p95.sum()), len(q)))
    if e['est'] == 0 and e['powered'] == 0:
        return 'RECONSIDER', ('no established association on any contrast, and every cell is '
                              'below its own minimum detectable effect -- an absent measurement '
                              'rather than a measured absence')
    return 'RETAIN', None


L = []


def w(s=''):
    L.append(s)


w('# Single-Season Career Classification')
w('## Consolidated feature-engineering proposal: the 44 approved candidates')
w()
w('**Status:** complete, returned for final approval. Nothing implemented; no shared dataset')
w('modified; no feature selection performed; no multi-season work begun.')
w('**Data:** development observations only, the test split is never read · v3.1 shared enriched')
w('layer · single-season Versions A and B · no career history · no population normalisation,')
w('no percentiles, no cohort-relative transformations.')
w('**Verifier:** `j08_verify_proposal.py`.')
w()
w('| | |')
w('|---|---|')
w('| candidates reviewed | **44** (42 from the approval list + **NEW1**, **NEW2**) |')
w('| definable candidate-cells (version x position x candidate) | **%d** |'
  % sum(1 for _ in [1 for s in SPECS for v in VER for p in POS if definable(s, v, p)]))
w('| effect sizes measured | %d, over three contrasts | ' % len(ESD))
w('| incremental comparisons | %d against the components, %d against the broader raw block |'
  % (len(INC_C), len(INC_B)))
w('| validity checks | part-whole, complementarity, semantics, units, duplication, '
  'zero-vs-undefined, temporal |')
w()

# ------------------------------------------------------------------ headline
nret = sum(1 for s in SPECS if decide(s['id'])[0] == 'RETAIN')
nam = sum(1 for s in SPECS if decide(s['id'])[0] == 'AMEND')
nrec = sum(1 for s in SPECS if decide(s['id'])[0] == 'RECONSIDER')
nex = sum(1 for s in SPECS if decide(s['id'])[0] == 'EXCLUDE')
w('## 0. What the investigation concluded')
w()
w('| recommendation | count | candidates |')
w('|---|---:|---|')
for vd in ['RETAIN', 'AMEND', 'RECONSIDER', 'EXCLUDE']:
    ids = [s['id'] for s in SPECS if decide(s['id'])[0] == vd]
    w('| **%s** | %d | %s |' % (vd, len(ids), ', '.join('`%s`' % i for i in ids) if ids else '—'))
w()
w('Two of the reviewer\'s four flagged concerns were confirmed by measurement and two were not:')
w()
w('| flagged concern | verdict |')
w('|---|---|')
w('| Are the duel shares exact arithmetic complements? | **No.** Offensive + defensive + aerial')
w('duels reach only %s of total duels on average and never exceed %s in any cell. Roughly 16%% of'
  % (fmt(pd.read_csv(os.path.join(EV, 'j01_duel_complementarity.csv'),
                     encoding='utf-8-sig').mean_oda.mean(), 3),
     fmt(pd.read_csv(os.path.join(EV, 'j01_duel_complementarity.csv'),
                     encoding='utf-8-sig').max_oda.max(), 3)))
w('a player\'s duels are in none of the three named subtypes. No duplicate representation to')
w('remove. |')
w('| Do the category-2 numerators genuinely belong to their denominators? | **Yes, all nine.** 0')
w('excesses in 40,182 player-seasons. |')
w('| Is F044 semantically compatible? | **No — recommend EXCLUDE.** |')
w('| Is F074 semantically compatible? | **No — recommend AMEND**, and the repair is already in')
w('the approved vocabulary. |')
w()
w('### The result that should temper every other number here')
w()
inc_pos = int((INC_C.delta > 0).sum())
w('Adding a candidate to a model that already contains its own components raises out-of-fold AUC')
w('in only **%d of %d cells**. The median candidate makes it slightly *worse*. What %d of %d'
  % (inc_pos, len(INC_C), int(INC_C.beats_null.sum()), len(INC_C)))
w('cells do achieve is being **less harmful than a random column** — real, but a weak statement:')
w('it says the column is not noise, not that it helps. Only **%d cells** clear the null\'s 95th'
  % int(INC_C.beats_null_p95.sum()))
w('percentile.')
w()
w('This is not a reason to exclude anything, and nothing below is excluded for it — redundancy')
w('reduction is the selection stage\'s job. It is a reason to expect that stage to cut hard, and')
w('a reason to read the per-candidate incremental figures as *weak* evidence rather than as')
w('vindication. The instrument is also weakest exactly where the professional argument is')
w('strongest: a penalised linear model sees an interaction or a quadratic only as a linear term')
w('beside its parts, so for categories 6 and 10 the evidence in sections 6 and 10 counts for more')
w('than the incremental table does.')
w()

# ------------------------------------------------------------------ per category
over = ['F075', 'F077', 'F056', 'F057']
ov = ESD[ESD.id.isin(over)]
w('### A family-level pattern, which four separate entries below would hide')
w()
w('**Every overperformance construction is unmeasurable here — in both its ratio and its')
w('difference form.** `F075`, `F077`, `F056` and `F057` have **0 established associations across')
w('all %d cell-contrasts**, and **not one cell** reaches its own minimum detectable effect. Their'
  % len(ov))
w('largest observed |delta| is %s against a median detectable effect of %s.'
  % (fmt(ov.delta.abs().max(), 3), fmt(ov.mde.median(), 3)))
w()
w('That is a coherent result rather than four coincidences: scoring above or below expectation')
w('in a *single season* is largely noise, so a construction built on that residual has little')
w('stable signal to carry. It does not make the constructions wrong — the professional question')
w('is real, the arithmetic is valid, and `F056`/`F057` are defined everywhere that `F075`/`F077`')
w('are not. It means **the evidence required to support them is not available at this sample')
w('size**, which is why all four are marked RECONSIDER rather than RETAIN or EXCLUDE: this is an')
w('absent measurement, not a measured absence. If overperformance is to earn a place it will be')
w('on multi-season persistence, which is explicitly out of scope here.')
w()
w('By contrast `F046` (xG per shot), which measures chance *quality* rather than the residual')
w('against expectation, is established in %d cells — the distinction is informative.'
  % int(ESD[(ESD.id == 'F046') & ESD.established].shape[0]))
w()
w('---')
w()
w('## 1–11. The candidates, by category')
w()
for cat in sorted({s['cat'] for s in SPECS}):
    members = [s for s in SPECS if s['cat'] == cat]
    w('### Category %d — %s  (%d)' % (cat, CAT_NAME[cat], len(members)))
    w()
    for s in members:
        cid = s['id']
        e = ev_row(cid)
        inc = inc_row(cid)
        br = broad_row(cid)
        vd, reason = decide(cid)
        new = '  **(NEW)**' if cid in NEW_IDS else ''
        w('#### `%s` — %s%s' % (cid, s['name'], new))
        w()
        w('- **Formula:** `%s`' % s['formula'])
        w('- **Constituent raw fields:** %s' % ', '.join('`%s`' % c for c in s['comps']))
        w('- **Applicable positions:** %s' % (', '.join(positions_for(s)) or 'none'))
        w('- **Unit:** %s · **mean coverage:** %s' % (s['unit'], fmt(e['coverage'], 4)))
        mt = MOTIV.get(cid)
        if mt:
            w('- **1 · Observed relationship that motivated it:** ' + (mt[0] % {'rho': _rho(cid)}))
            w('- **3 · Why this formula:** ' + mt[1])
        else:
            g = CCD[CCD.id == cid]
            if len(g):
                r_ = abs(g.rho.mean())
                if s['kind'] == 'difference' and r_ > 0.7:
                    # For a DIFFERENCE, a high constituent correlation is the MOTIVATION, not an
                    # objection: when two quantities share almost all of their level, what is left
                    # after subtracting one from the other is the part neither carries alone.
                    rd = ('the two constituents are strongly correlated (rho %s) -- which is '
                          'precisely why their DIFFERENCE is worth constructing: almost all of '
                          'the shared level cancels, leaving the residual that neither column '
                          'expresses on its own')
                elif r_ > 0.7:
                    rd = ('the two constituents are near-substitutes (rho %s), so this '
                          'combination is closer to a restatement of its numerator than to a new '
                          'quantity -- the weakest motivation in this category')
                elif r_ >= 0.3:
                    rd = ('the two constituents only partly overlap (rho %s): they move together '
                          'but neither determines the other, so the combination is neither a '
                          'restatement nor a pairing of unrelated things')
                else:
                    rd = ('the two constituents are largely independent (rho %s), so neither '
                          'alone describes what this combination describes -- the strongest form '
                          'of motivation available for a combination')
                w('- **1 · Observed relationship that motivated it:** ' + rd % fmt(g.rho.mean(), 3))
            if s['kind'] == 'share':
                w('- **3 · Why this formula:** the numerator is a measured constituent of the '
                  'denominator (0 excesses), so the quotient is a genuine share in [0, 1]: it '
                  'strips out how much the player does and leaves what KIND of thing he does.')
            elif s['kind'] == 'volume x efficiency':
                w('- **3 · Why this formula:** volume times success rate is the COUNT of '
                  'successful actions, in the same per-90 unit as the volume. Neither factor '
                  'alone is that count, and the two are nearly independent here.')
            elif s['kind'] == 'product':
                w('- **3 · Why this formula:** a product is the simplest term that can express '
                  '"the association of one factor depends on the level of the other" — see '
                  'section 6 for whether the data support that, and for the spacing caveat.')
            elif s['kind'] == 'square':
                w('- **3 · Why this formula:** carried ALONGSIDE the raw variable, a squared term '
                  'lets a linear model express curvature. See section 10 for the measured shape.')
        # element 4
        bits = []
        if e['cells_rs']:
            bits.append('mean Cliff\'s delta (Regular vs Superstar) **%s**' % fmt(e['delta_rs'], 3))
        bits.append('established on %d of %d cell-contrasts (%d of them Elite vs Superstar)'
                    % (e['est'], e['cells'], e['est_es']))
        if inc:
            bits.append('incremental over its components **%s** AUC against a null of **%s** '
                        '(excess %s; clears the null\'s 95th percentile in %d of %d cells)'
                        % (fmt(inc['delta'], 4), fmt(inc['delta'] - inc['excess'], 4),
                           fmt(inc['excess'], 4), inc['p95'], inc['cells']))
        else:
            bits.append('**no incremental test is possible** — its only input is a text column, '
                        'so there is no numeric base to nest against')
        if br:
            bits.append('against the whole %d-metric raw block: delta %s, excess %s'
                        % (br['block'], fmt(br['delta'], 4), fmt(br['excess'], 4)))
        w('- **4 · Evidence after construction:** ' + '; '.join(bits) + '.')
        # limitations
        lims = []
        zz = ZU[ZU.id == cid]
        if len(zz) and zz.zero_denominator.sum() > 0:
            lims.append('undefined in %d player-seasons through a ZERO DENOMINATOR, which is a '
                        'genuine zero exposure and fully observed'
                        % int(zz.zero_denominator.sum()))
        if len(zz) and zz.missing_source.sum() > 0:
            lims.append('undefined in %d through a MISSING SOURCE VALUE, which is a data gap'
                        % int(zz.missing_source.sum()))
        if cid in ('F008', 'F039'):
            lims.append('assumes `club_tier` is equally spaced, which section 6 shows is false — '
                        'the tier 1 to 2 step is about 3.6 times every later step')
        if cid in ('F004', 'F041', 'F042'):
            lims.append('uses the END-of-season valuation, which is set after the season is '
                        'played and so partly encodes its outcome')
        if cid in ('F008', 'F039'):
            lims.append('`club_tier` is RETROSPECTIVE by construction; the documented limitation '
                        'travels with this candidate unchanged')
        if cid in ('F002', 'F003'):
            lims.append('censored at three positions, so a player listed at four is '
                        'indistinguishable from one listed at three')
        if cid == 'F003':
            lims.append('constant for goalkeepers, carrying no information there')
        if e['est_es'] == 0:
            lims.append('nothing established on the Elite vs Superstar contrast, where the median '
                        'detectable effect is 0.371 — an underpowered null, not a measured zero')
        g = CCD[CCD.id == cid]
        if len(g) and abs(g.rho.mean()) > 0.7 and s['kind'] != 'difference':
            lims.append('its constituents are near-substitutes (rho %s), so the construction is '
                        'closer to a restatement than to a new quantity' % fmt(g.rho.mean(), 3))
        if inc and inc['p95'] == 0:
            lims.append('no cell clears the random-column null at its 95th percentile')
        w('- **Limitations:** ' + ('; '.join(lims) if lims else
                                   'none beyond those stated for the pool as a whole') + '.')
        w('- **RECOMMENDATION: %s.**%s' % (vd, (' ' + reason[0].upper() + reason[1:] + '.')
                                           if reason else
                                           ' Valid, professionally meaningful and empirically '
                                           'motivated; the redundancy question goes to the '
                                           'selection stage.'))
        w()
    w()

SPC = pd.read_csv(os.path.join(EV, 'j04_tier_spacing.csv'), encoding='utf-8-sig')
DUEL = pd.read_csv(os.path.join(EV, 'j01_duel_complementarity.csv'), encoding='utf-8-sig')

# ------------------------------------------------------------------ why multiplication
w('---')
w()
w('## 6. Why multiplication, and not merely addition?')
w()
w('A product is not justified by being an available operation. It encodes exactly one claim —')
w('**the association between A and the outcome is different at different levels of B** — and it')
w('is justified only if the data show that. So the measurement is not of the product: it is of')
w('the conditional association, stratum by stratum.')
w()
w('**What the stratification shows.** Within each level of the context field, the left factor\'s')
w('Cliff\'s delta does move, by 0.14 to 0.51 across levels. **But the intervals around those')
w('deltas overlap in %d of %d measurable cells**, and only %d of the 32 (candidate, version,'
  % (len(SPR) - int((SPR.disjoint_pairs > 0).sum()), len(SPR), len(SPR)))
w('position) cells produced two strata with enough Superstars to compare at all. Stratifying a')
w('few hundred players by a four-level field, when 2–5% of them are Superstars, mostly empties')
w('the cells — those are absent measurements, not null results.')
w()
w('**The formal test**, on identical folds against a random-column null:')
w()
w('| candidate | mean excess over null | positive in |')
w('|---|---:|---|')
for cid, g in FT.groupby('id'):
    w('| `%s` | %s | %d of %d cells |' % (cid, fmt(g.excess.mean(), 5),
                                          int((g.excess > 0).sum()), len(g)))
w()
w('**Verdict: the conditional-dependence claim is suggested, not established.** The point')
w('estimates move in the direction a product encodes, consistently and by amounts that would')
w('matter if real. That is a genuine empirical motivation for *constructing* the term — which is')
w('what this stage decides. It is not evidence that the term is real, and this proposal does not')
w('claim it is.')
w()
w('**The interaction terms are not standalone quality scores**, and both components remain in')
w('the vector beside every product, as the reviewer required. A hierarchical constraint at the')
w('selection stage — never admit the product unless both main effects are present — is the right')
w('mechanism and is noted for that stage.')
w()
w('### 6.1 The equal-spacing assumption in F008 and F039 is measurably false')
w()
w('| tier | 1 | 2 | 3 | 4 |')
w('|---|---:|---:|---:|---:|')
w('| mean Superstar rate | **%s** | %s | %s | %s |'
  % (fmt(SPC.r1.mean(), 3), fmt(SPC.r2.mean(), 3), fmt(SPC.r3.mean(), 3), fmt(SPC.r4.mean(), 3)))
s12 = SPC.step12.abs().mean()
s_rest = SPC[['step23', 'step34']].abs().values.ravel()
s_rest = float(np.nanmean(s_rest))
w()
w('The step from tier 1 to tier 2 averages **%s**; every later step averages **%s**, about **%.1f'
  % (fmt(s12, 4), fmt(s_rest, 4), s12 / max(s_rest, 1e-9)))
w('times smaller**, and in %d of 8 cells the tier 3→4 step changes sign. `club_tier` carries'
  % int((SPC.step34 > 0).sum()))
w('almost all of its information at **one boundary**: tier 1 versus everywhere else. Multiplying')
w('by the ordinal grade 1–4 spreads a step-shaped relationship evenly across four levels, which')
w('is the one shape it is least able to express.')
w()
w('**Three options, put to you rather than taken**, since each changes an approved definition:')
w()
w('| | option | consequence |')
w('|---|---|---|')
w('| (a) | retain F008/F039 exactly as approved | the limitation is recorded against both; the')
w('products still showed a positive excess over null in %d and %d of 8 cells |'
  % (int((FT[FT.id == 'F008'].excess > 0).sum()), int((FT[FT.id == 'F039'].excess > 0).sum())))
w('| (b) | amend the context factor to a **tier-1 indicator** | matches the measured shape and')
w('carries no spacing assumption. This is **not a new tier resource** — it is a different')
w('encoding of the approved one, and the Club Tier resource and its retrospective limitation are')
w('untouched either way |')
w('| (c) | retain both forms as separate candidates | lets the selection stage choose |')
w()
w('`F007` and `NEW1` carry no spacing assumption at all: `tier` is binary in this objective, so')
w('a product with a 0/1 indicator is exactly a subgroup slope.')
w()

# ------------------------------------------------------------------ quadratics
w('---')
w()
w('## 10. Is the relationship actually non-linear?')
w()
w('A squared term is not justified by a significant coefficient but by a **shape**. Each')
w('candidate is reported with the empirical class rate across bins — the shape before any model')
w('— and with the fitted vertex, plus **the share of players lying below that vertex**, which is')
w('the test that decides three of these four:')
w()
w('> A vertex can sit technically inside the data range and still have 96% of players on one')
w('> side of it. The curve is then monotone over essentially everybody, and the squared term is')
w('> encoding **curvature** — accelerating or saturating returns — not an optimum. Reporting')
w('> "vertex inside range" alone would have mis-sold three of these four candidates.')
w()
w('| id | cell | r linear | r with x² | excess over null | vertex | mass below | shape |')
w('|---|---|---:|---:|---:|---:|---:|---|')
for r in QD.itertuples():
    w('| `%s` | %s/%s | %s | %s | %s%s | %s | %s | %s |'
      % (r.id, r.version[-1], r.pos, fmt(r.r_linear, 3), fmt(r.r_pair, 3), fmt(r.excess, 4),
         ' **\\***' if r.beats_p95 else '', fmt(r.vertex, 2), fmt(r.mass_below_vertex, 2),
         r.curve_shape))
w()
w('**\\*** clears the 95th percentile of the random-column null.')
w()
gkN = QD[(QD.id == 'NEW2') & (QD.pos == 'GK')]
outN = QD[(QD.id == 'NEW2') & (QD.pos != 'GK') & (QD.version == 'classification_B')]
f18 = QD[QD.id == 'F018']
w('- **`F015` shot volume², `F017` chance volume² — forwards.** Both clear the null in **both')
w('  versions**. The binned Superstar rate is flat near zero up to roughly 2.5 shots per 90 and')
w('  then rises sharply to 0.185. With only %s of forwards below the fitted vertex, this is'
  % fmt(QD[(QD.id == 'F015')].mass_below_vertex.mean(), 3))
w('  **accelerating returns, not an interior optimum**: elite forwards are separated at the *top*')
w('  of the shot-volume distribution rather than along it. **Retain.**')
w('- **`F018` xG against² — goalkeepers.** The effect **reverses sign between versions**: excess')
w('  %s in Version A and %s in Version B, with the fitted shape changing from saturating to a'
  % (fmt(f18[f18.version == 'classification_A'].excess.iloc[0], 4),
     fmt(f18[f18.version == 'classification_B'].excess.iloc[0], 4)))
w('  turning point. On 110 and 211 observations that is the signature of noise, not of a shape.')
w('  **Reconsider.**')
w('- **`NEW2` age² — position-specific.** **Goalkeepers fail in both versions** (excess %s and'
  % fmt(gkN[gkN.version == 'classification_A'].excess.iloc[0], 4))
w('  %s). Defenders, midfielders and forwards have a positive excess in **both** versions and'
  % fmt(gkN[gkN.version == 'classification_B'].excess.iloc[0], 4))
w('  clear the null in Version B, with turning points at **%s–%s years**. For defenders and'
  % (fmt(outN.vertex.min(), 1), fmt(outN.vertex.max(), 1)))
w('  midfielders the professional reading is that the age penalty *decelerates*; for forwards the')
w('  curve genuinely turns up again by the late twenties. **Retain for DEF/MID/FWD; do not carry')
w('  it for GK.**')
w()
w('Note that Version A and Version B are not independent, so "holds in both versions" is a')
w('consistency check, not a replication. The genuine replication axis is position, which is why')
w('the `NEW2` recommendation is stated per position.')
w()

# ------------------------------------------------------------------ new proposals
w('---')
w()
w('## 12. Additional constructions that emerged from the measurement')
w()
w('Presented separately, as the brief requires, and **not** added to the pool unilaterally.')
w('Neither was invented by combining things mechanically: each is the direct repair of a defect')
w('this investigation found.')
w()
w('### P1 — `xA per 90 / Shot assists per 90` (the repair of F074)')
w()
w('- **1 · Observed relationship.** 116 player-seasons have zero key passes and positive xA, so')
w('  F074 is undefined exactly where its numerator is informative. `Shot assists per 90` counts')
w('  passes leading to a shot — the event set xA is actually accumulated over — and is a')
w('  distinct approved column (rho 0.72 with key passes; mean 0.88 against 0.32).')
w('- **2 · Professional interpretation.** The quality of the chances a player creates, as')
w('  opposed to how many he creates.')
w('- **3 · Mathematical definition.** Numerator and denominator now describe the same event set,')
w('  so the quotient is a genuine per-event quality measure.')
w('- **4 · Evidence.** Not yet measured — it is a new construction and this section proposes it')
w('  for approval, not for inclusion. If approved it enters the same four-part investigation.')
w()
w('### P2 — a tier-1 indicator as the context factor for F008 and F039')
w()
w('- **1 · Observed relationship.** Section 6.1: the Superstar rate falls from %s at tier 1 to'
  % fmt(SPC.r1.mean(), 3))
w('  %s at tier 2 and then barely moves. The information is at one boundary.' % fmt(SPC.r2.mean(), 3))
w('- **2 · Professional interpretation.** Playing for a top-tier club is a categorical fact')
w('  about a career, not a position on a four-point scale.')
w('- **3 · Mathematical definition.** `age x (club_tier == 1)` is a clean subgroup slope and')
w('  carries no equal-spacing assumption.')
w('- **4 · Evidence.** The spacing measurement in 6.1 motivates it; its own association is not')
w('  yet measured. **This introduces no new tier resource** — the approved Club Tier and its')
w('  documented retrospective limitation are preserved exactly.')
w()

# ------------------------------------------------------------------ dimensions
w('---')
w()
w('## 13. Candidate inventory and vector dimensions')
w()
w('Raw inputs are **preserved in full** — nothing is dropped for redundancy, per the standing')
w('instruction. `foot` and `pos_primary` are retained as **original categorical variables**; no')
w('one-hot or coarsened encoding is imposed at this stage, so they are counted as one column')
w('each and the encoding decision stays open. `pos` is the partitioning key and is **not** a')
w('feature: it is constant within each positional dataset.')
w()
w('| Ver | Pos | rows | approved metrics | non-metric numeric | `foot` | `pos_primary` |'
  ' **raw total** | **engineered** | **candidate vector** |')
w('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
DIMS = []
NMN = ['age', 'minutes', 'matches', 'tier', 'club_tier', 'height', 'mv_start_eur', 'mv_end_eur',
       'inj_count', 'inj_days_out', 'inj_max_days']
for ver in VER:
    for pos in POS:
        d = load(ver, pos)
        ms = metrics(ver, pos)
        nmn = len([c for c in NMN if c in d.columns])
        has_pp = 1 if (pos != 'GK' and 'pos_primary' in d.columns) else 0
        raw = len(ms) + nmn + 1 + has_pp
        eng = sum(1 for s in SPECS if definable(s, ver, pos) and decide(s['id'])[0] != 'EXCLUDE')
        DIMS.append(dict(version=ver, pos=pos, rows=len(d), metrics=len(ms), nonmetric=nmn,
                         foot=1, pos_primary=has_pp, raw_total=raw, engineered=eng,
                         total=raw + eng))
        w('| %s | %s | %d | %d | %d | 1 | %d | **%d** | **%d** | **%d** |'
          % (ver[-1], pos, len(d), len(ms), nmn, has_pp, raw, eng, raw + eng))
pd.DataFrame(DIMS).to_csv(os.path.join(EV, 'j07_dimensions.csv'), index=False,
                          encoding='utf-8-sig')
DF = pd.DataFrame(DIMS)
w()
w('Engineered counts exclude `F044` (recommended EXCLUDE) and differ between positions only')
w('because of definability — GK lacks `Duels per 90` and the xG/xA family; `F052` needs')
w('interceptions, sliding tackles and shots blocked, which are DEF/MID only; `F015`/`F017` are')
w('forwards-only and `F018` is goalkeepers-only by the reviewer\'s own restriction.')
w()
w('**Do any definitions differ between Version A and Version B? No.** Every formula, every')
w('constituent field and every applicable-position list is a property of the POSITION, not of')
w('the version. The versions differ only in which rows carry which class label. This is a change')
w('from the previous round, where three "leading metric" interaction templates resolved')
w('differently by version — **those templates are gone**, as the reviewer directed: "No')
w('dynamically defined leading-metric interactions."')
w()
smallest = DF.loc[DF.total.idxmax()]
gk = DF[(DF.version == 'classification_A') & (DF.pos == 'GK')].iloc[0]
nsup_gk = int((load('classification_A', 'GK').final_class == 'Superstar').sum())
w('**The binding constraint.** Version A goalkeepers carry **%d candidate columns against %d'
  % (gk.total, gk.rows))
w('observations, of which %d are Superstars** — %.1f columns per Superstar. The widest cell is'
  % (nsup_gk, gk.total / max(nsup_gk, 1)))
w('%s/%s at %d columns. These ratios are why the selection stage matters more than this one.'
  % (smallest.version[-1], smallest.pos, smallest.total))
w()

# ------------------------------------------------------------------ limitations + repro
w('---')
w()
w('## 14. Limitations')
w()
w('1. **The incremental evidence is weak across the board** (section 0). %d of %d cells raise'
  % (inc_pos, len(INC_C)))
w('   out-of-fold AUC; %d clear the random-column null\'s 95th percentile.'
  % int(INC_C.beats_null_p95.sum()))
w('2. **The diagnostic model cannot see non-linear terms properly.** It evaluates an interaction')
w('   or a quadratic as a linear column beside its parts, so a null result there is close to')
w('   uninformative for categories 6 and 10.')
w('3. **The Elite|Superstar contrast is underpowered**: %d of %d tests fall below their own'
  % (int(((~ESD[ESD.contrast == 'Eli|Sup'].powered)
          & (~ESD[ESD.contrast == 'Eli|Sup'].established)).sum()),
     len(ESD[ESD.contrast == 'Eli|Sup'])))
w('   minimum detectable effect (median 0.371). Absence of a result there is mostly a statement')
w('   about sample size.')
w('4. **Version A and Version B are not independent replications.** Version A is a subset of')
w('   Version B. The only genuine replication axis is **position**, and every position-specific')
w('   recommendation above rests on that.')
w('5. **`club_tier` is retrospective** — its window includes the season after the one being')
w('   classified. It describes standing, not a forecast. Affects `F008` and `F039`.')
w('6. **The end-of-season valuation partly encodes the season\'s outcome.** Legitimate for a')
w('   single-season classification, where the season is the observation window; not transferable')
w('   to a prospective exercise. Affects `F004`, `F041`, `F042`.')
w('7. **Multiplicity.** %d effect-size tests, screened with Benjamini–Hochberg FDR within each'
  % len(ESD))
w('   (version, position, contrast) family. "Established" is a **screening** device, not a')
w('   confirmatory test.')
w('8. **The stratified interaction evidence is thin** — only %d of 32 cells were measurable, and'
  % len(SPR))
w('   their intervals overlap almost everywhere.')
w('9. **`F042` is heavy-tailed**, with an observed maximum growth factor of 120x.')
w('10. **No imputation decision is taken.** Zero-denominator undefined values and missing source')
w('    values are counted separately throughout and must not be collapsed into one rule.')
w()
w('## 15. Reproduction')
w()
w('```bash')
w('# from the repository root, in order')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j01_validity.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j02_incremental.py   # ~20 min')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j03_evidence.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j04_interactions.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j05_quadratic.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j06_figures.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j07_proposal.py')
w('python -X utf8 -W ignore -I .../eda_single_season/scripts/j08_verify_proposal.py')
w('```')
w()
w('All 44 definitions live in **one** module, `scripts/_c44.py`, which every script above')
w('imports — so the validity audit, the incremental test, the evidence tables, the figures and')
w('this document all score identical arithmetic. Evidence tables are in `evidence/j0*.csv`;')
w('figures in `figures/j06_*.png`.')
w()
w('## 16. What is asked of you')
w()
w('1. **Confirm or overturn the four non-RETAIN recommendations**: `F044` (exclude), `F074`')
w('   (amend), and the two reconsiders.')
w('2. **Choose among options (a), (b), (c) in section 6.1** for the `club_tier` spacing problem.')
w('3. **Approve or decline the two additional proposals** `P1` and `P2` in section 12.')
w('4. **Confirm the position restrictions**: `NEW2` not carried for goalkeepers; `F052` DEF/MID')
w('   only; `F003` carries no information for goalkeepers.')
w('5. Confirm that `foot` and `pos_primary` stay as original categorical variables with the')
w('   encoding decision deferred, as directed.')

Out('j07_proposal.txt')  # touch the evidence dir
with open(os.path.join(EDA, 'PROPOSAL_44.md'), 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(L) + '\n')
print('   j07 wrote PROPOSAL_44.md (%d lines)' % len(L))
