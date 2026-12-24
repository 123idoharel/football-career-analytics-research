# -*- coding: utf-8 -*-
"""
m31 -- appends the round-four addendum to `SELECTION_METHODOLOGY.md`.

The review asked four specific questions about the selection framework, and this section answers
each of them from measurement rather than from argument:

  1.  can a regression F-test fill the role ANOVA filled in classification?
  2.  can some other established variance-based association measure?
  3.  do the proposed measures genuinely carry complementary information, or are they the same
      relationship on different scales?
  4.  all of that WITHOUT inventing target categories.

Everything here is read from `evidence/m28_*.csv`, written by `m28_variance_measures.py`.  No
model is fitted, no threshold is applied to any dataset, nothing is selected, and the test split
is never read.

    python -X utf8 -W ignore -I <this file>
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

E = lambda n: pd.read_csv(os.path.join(M.EVID, n))

MEAS = E('m28_measures.csv')
FP = E('m28_f_is_pearson.csv')
SW = E('m28_bin_sweep.csv')
AG = E('m28_agreement_matrix.csv')
RM = E('m28_rate_matched.csv')
AD = E('m28_eta_additions.csv')
XD = E('m28_xi_dcor.csv')

DOC = os.path.join(M.MV, 'SELECTION_METHODOLOGY.md')
text = io.open(DOC, encoding='utf-8').read()

L = []
A = L.append


def tbl(frame, fmt='%.4f'):
    out = ['| ' + ' | '.join(str(c) for c in frame.columns) + ' |',
           '|' + '|'.join(['---'] * len(frame.columns)) + '|']
    for _, r in frame.iterrows():
        cells = []
        for c in frame.columns:
            v = r[c]
            if isinstance(v, (float, np.floating)):
                if not np.isfinite(v):
                    cells.append('')
                elif float(v).is_integer() and abs(v) >= 1:
                    cells.append('%d' % int(v))      # counts print as counts
                else:
                    cells.append(fmt % v)
            else:
                cells.append(str(v))
        out.append('| ' + ' | '.join(cells) + ' |')
    return out


g = lambda m, c: float(AG.loc[AG.measure == m, c].iloc[0])
rm = lambda m, c: float(RM.loc[RM.measure == m, c].iloc[0])
sw = lambda q, c: float(SW.loc[SW.q == q, c].iloc[0])
ad = lambda t, c: float(AD.loc[np.isclose(AD.threshold, t), c].iloc[0])

A('')
A('---')
A('')
A('## 13. Round four — can the ANOVA slot be filled? Measured')
A('')
A('**Status: PRELIMINARY, for review, and deliberately incomplete.** The review asked for '
  'preliminary recommendations only while the historical representation is still under review, '
  'and for threshold calibration and sensitivity analysis to wait until the complete historical '
  'candidate set is approved. This section answers the four questions the review put and stops '
  'there. No threshold proposed here is calibrated, no sensitivity analysis is run, and nothing '
  'is selected.')
A('')
A('The review\'s preference is to preserve the classification framework\'s methodological '
  'structure where that is scientifically appropriate: an ANOVA-related measure or a suitable '
  'continuous-target counterpart, correlation-based relevance, an additional complementary '
  'measure if justified, and Pearson-based redundancy removal. §1 of this document established '
  'that η² and Cliff\'s δ cannot transfer. This section asks what, if anything, can take the '
  'first of those places.')
A('')
A('Five candidates were measured over **%d (position × horizon × input) cells** spanning '
  '%d inputs: the regression F-test, the correlation ratio η over quantile bins of the FEATURE, '
  'the same statistic on ranked targets (ε), Chatterjee\'s rank correlation ξ, and distance '
  'correlation. Evidence in `eda/evidence/m28_*.csv`, measured by '
  '`eda/scripts/m28_variance_measures.py`.'
  % (len(MEAS), MEAS.column.nunique()))
A('')
A('**No target categories were created anywhere in this section.** The review asked specifically '
  'that the classification methodology not be reproduced by inventing groups, and it is not. '
  'Where binning appears it is applied to the FEATURE and the TARGET\'s variance is decomposed '
  'across those bins — which is the direction a continuous-target analogue of ANOVA has to run, '
  'and the opposite of cutting the target into classes.')
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.1 The regression F-test is the correlation criterion already in the framework')
A('')
A('The regression F-test for a single predictor is')
A('')
A('> F = r² (n − 2) / (1 − r²)')
A('')
A('which is **strictly increasing in |r| whenever n is held fixed**. It is therefore not an '
  'independent criterion: a threshold on F, a threshold on its p-value and a threshold on |r| '
  'select the same features in the same order. The only way F can disagree with |r| across a set '
  'of features is through n — features with different coverage have different sample sizes — and '
  'the size of that disagreement is the only thing F could contribute. That is measured rather '
  'than argued:')
A('')
A('\n'.join(tbl(FP[['pos', 'horizon', 'cells', 'rank_agreement_all', 'cells_at_modal_n',
                    'rank_agreement_at_fixed_n', 'n_min', 'n_max']], fmt='%.6f')))
A('')
A('Pooled over all %d cells, F ranks features with a Spearman agreement of **%.6f** against '
  '|Pearson r|. Restricted to the features in a cell that share the same n, the agreement is '
  '**1.000000 in every one of the twelve cells.**'
  % (len(MEAS), g('F_reg', 'abs_pearson')))
A('')
A('**The disagreement F does produce is a coverage artefact, not information.** F prefers a '
  'feature measured on more rows at the same |r|. That is a statement about how confident one '
  'can be in the estimate, not about how strongly the feature relates to the target, and this '
  'framework already handles confidence separately through the permutation gate. Rate-matched '
  'against |Spearman ρ| at a threshold passing the same %d of %d cells, F moves **%.2f%%** of '
  'decisions — and every one of those moves is in the direction of higher coverage.'
  % (int(rm('abs_rho', 'passes')), len(MEAS), 100 * rm('F_reg', 'share')))
A('')
A('> **Finding 1. The regression F-test cannot fill the ANOVA slot, because it is not a second '
  'criterion. It is the correlation criterion the framework already has, on a different scale.** '
  'Adopting it would give the appearance of preserving the classification structure while '
  'actually screening on one criterion twice.')
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.2 What a continuous-target ANOVA analogue actually is')
A('')
A('ANOVA in the classification framework decomposes the FEATURE\'s variance between classes of '
  'the target. With no classes, the construction that preserves the *statistical content* rather '
  'than the *formula* is the **correlation ratio η**, computed with the roles exchanged: bin the '
  'FEATURE into quantile bins and decompose the TARGET\'s variance between those bins.')
A('')
A('η = √(SS_between / SS_total), where the groups are quantile bins of the feature.')
A('')
A('This is an established measure — Pearson\'s correlation ratio, which predates the correlation '
  'coefficient — and it has the property the slot requires: **it is not a monotone transform of '
  'r.** It is free to detect a relationship that rises and then falls, which is exactly the '
  'failure mode a correlation criterion cannot see and the one η² was carried for in '
  'classification.')
A('')
A('It costs a bin count, and η² is inflated by that count by construction: more bins means more '
  'between-group degrees of freedom and a larger η² at the same underlying relationship. Both '
  'the cost and the inflation are measured:')
A('')
A('\n'.join(tbl(SW, fmt='%.6f')))
A('')
A('Median η rises from %.4f at five bins to %.4f at twenty, on the same data and the same '
  'relationships. **A threshold must therefore be set on the bias-corrected ω², not on η²**, and '
  'the bin count must be fixed in advance rather than chosen. The sweep supports q = 10 as the '
  'operating point: it is where every cell forms its full complement of bins (%d of %d cells at '
  'q = 5 fail to, because of tie mass in the feature) without the degrees-of-freedom inflation '
  'that q = 20 carries.'
  % (sw(5, 'median_eta'), sw(20, 'median_eta'),
     len(MEAS) - int(sw(5, 'cells')), len(MEAS)))
A('')
A('The same statistic computed on **ranked** targets (ε) was measured alongside, to check whether '
  'the heavy tails of the log-change target drive η. It does not: ε and η agree at **%.4f**, so '
  'the choice between them changes nothing and the untransformed version is reported.'
  % g('eta', 'eps'))
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.3 Are the measures complementary, or the same relationship rescaled?')
A('')
A('The review asked this directly, and it has a precise answer. **Two measures are the same '
  'relationship on a different scale exactly when one is a monotone function of the other, cell '
  'for cell** — in which case their rank agreement is 1.000 and every threshold on one has an '
  'equivalent threshold on the other. Anything below 1.000 is information one carries and the '
  'other does not. The full matrix, over all %d cells:' % len(MEAS))
A('')
A('\n'.join(tbl(AG, fmt='%+.4f')))
A('')
A('Read across the first row and down the last column. Three groups fall out.')
A('')
A('1. **|Pearson r| and F_reg are the correlation criterion.** F agrees with Pearson at %.4f and '
  'with Spearman at %.4f. Neither is complementary to a rank-correlation criterion; they are '
  'alternative parameterisations of it.' % (g('F_reg', 'abs_pearson'), g('F_reg', 'abs_rho')))
A('2. **η, ε and distance correlation form a second group that overlaps the first heavily.** η '
  'agrees with |ρ| at %.4f, with |r| at %.4f and with dCor at %.4f. They are not the same '
  'statistic, but on this data they largely rank features alike.'
  % (g('eta', 'abs_rho'), g('eta', 'abs_pearson'), g('eta', 'dcor')))
A('3. **The partial Spearman is the only genuinely orthogonal measure in the set.** It agrees '
  'with |ρ| at %.4f, with |r| at %.4f, with η at %.4f, with dCor at %.4f and with ξ at %.4f. '
  'Every other pair in the matrix agrees far more with each other than any of them agrees with '
  'the partial.'
  % (g('abs_partial', 'abs_rho'), g('abs_partial', 'abs_pearson'), g('abs_partial', 'eta'),
     g('abs_partial', 'dcor'), g('abs_partial', 'xi')))
A('')
A('Rank agreement is informative but it is not a decision. What matters is how much of the '
  'disagreement survives into a retained/not-retained call, so each measure was given the '
  'threshold that passes **exactly as many cells** as the proposed |ρ| ≥ 0.085 does, making the '
  'comparison one of *which* cells rather than how many:')
A('')
A('\n'.join(tbl(RM[['measure', 'threshold', 'passes', 'disagreements', 'share', 'adds',
                    'drops']], fmt='%.4f')))
A('')
A('> **Finding 2. Of the candidates for a complementary criterion, only the partial Spearman '
  'moves a material share of decisions for a reason other than coverage.** It moves **%.2f%%**, '
  'against %.2f%% for η, %.2f%% for distance correlation and %.2f%% for Pearson — and the '
  'Pearson and F moves are the coverage artefact of §13.1. ξ moves the most of all (%.2f%%), for '
  'the opposite reason, below.'
  % (100 * rm('abs_partial', 'share'), 100 * rm('eta', 'share'), 100 * rm('dcor', 'share'),
     100 * rm('abs_pearson', 'share'), 100 * rm('xi', 'share')))
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.4 What filling the slot with η would actually add')
A('')
A('Suppose the framework keeps a three-criterion shape — a variance-based measure, a correlation '
  'measure and one complementary measure — with η in the first slot, |ρ| in the second and the '
  'partial in the third, joined by union. The question is what η contributes **on top of the '
  'union of the other two**, which is the only contribution that matters:')
A('')
A('\n'.join(tbl(AD, fmt='%.4f')))
A('')
A('At the proposed 0.085, the marginal∪partial union retains **%d of %d cells** and η adds '
  '**%d** more, a **%.1f%%** increase, of which **%d** are professional. Those added cells have '
  'a median |ρ| of %.4f and a median partial of %.4f — they sit just below both existing '
  'thresholds rather than anywhere unusual — and their median non-linearity excess (η² − r²) is '
  '**%.4f**.'
  % (int(ad(0.085, 'union')), len(MEAS), int(ad(0.085, 'eta_adds')),
     100 * ad(0.085, 'eta_adds_share'), int(ad(0.085, 'added_professional')),
     ad(0.085, 'added_median_rho'), ad(0.085, 'added_median_partial'),
     ad(0.085, 'added_median_excess')))
A('')
A('The twenty cells η would add at 0.085 are listed in `evidence/m28_eta_additions.csv`. They '
  'are a coherent set professionally — goalkeeper shot-stopping at +2y and +3y, defender passing '
  'range, midfield accelerations and duel volume, and the two midfield exposure columns — which '
  'is an argument in η\'s favour, not against it.')
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.5 But how much non-monotone structure is there to find?')
A('')
A('η earns its place only if relationships exist that a rank correlation cannot see. The excess '
  'η² − r² measures exactly that, and it is small:')
A('')
exc = MEAS.nonlinear_excess.dropna()
A('Over %d cells the excess has a median of **%.6f**, a 99th percentile of **%.6f** and a '
  'maximum of **%.6f**. It exceeds 0.005 in **%d cells (%.2f%%)**.'
  % (len(exc), exc.median(), exc.quantile(0.99), exc.max(),
     int((exc > 0.005).sum()), 100 * float((exc > 0.005).mean())))
A('')
A('And the cells where it is largest are not a surprise — they are **the economic inputs, in '
  'every position and at every horizon**:')
A('')
big = MEAS.nlargest(8, 'nonlinear_excess')[['pos', 'horizon', 'column', 'category', 'n',
                                            'abs_rho', 'abs_pearson', 'eta',
                                            'nonlinear_excess']]
A('\n'.join(tbl(big, fmt='%.4f')))
A('')
A('`mv_season_start_eur` and `mv_season_end_eur` carry |ρ| of 0.21-0.28 against a |Pearson r| of '
  '0.03-0.11. **That gap is monotone curvature, not a non-monotone relationship** — the '
  'valuation enters the target in logs and the raw euro scale is heavy-tailed — and Spearman '
  'already captures all of it. η is therefore largely rediscovering, through binning, the '
  'monotone structure the rank correlation was adopted to capture.')
A('')
A('> **Finding 3. A continuous-target ANOVA analogue exists, is established, and is implementable '
  'without inventing target categories — but on this data it is substantially redundant with the '
  'rank correlation, and the non-monotone structure it exists to find is scarce (%.2f%% of cells '
  'above a 0.005 excess) and concentrated where Spearman already sees it.**'
  % (100 * float((exc > 0.005).mean())))
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.6 The other two candidates, and why neither is proposed')
A('')
A('**Chatterjee\'s ξ** (JASA 2021) is a rank correlation that converges to a non-trivial limit '
  'under dependence of any form and is zero only under independence, so it is the most natural '
  'modern candidate for "sees what a correlation cannot". On this data it fails for a different '
  'reason: its values are tiny. Over all cells its median is %.4f and its maximum %.4f, against a '
  'median |ρ| of %.4f. At a rate-matched threshold it moves **%.2f%%** of decisions — the most of '
  'any measure — and the cells it adds have a median |ρ| of %.4f, which is to say it is promoting '
  'the weakest cells in the study. At this signal level ξ is dominated by its own sampling '
  'variability, and its agreement with every other measure (%.4f with |ρ|) reflects noise rather '
  'than a different view of the same relationships.'
  % (MEAS.xi.median(), MEAS.xi.max(), MEAS.abs_rho.median(), 100 * rm('xi', 'share'),
     float(XD.loc[XD.measure == 'xi', 'added_median_rho'].iloc[0]), g('xi', 'abs_rho')))
A('')
A('**Distance correlation** was already measured in round one and is re-measured here. It is a '
  'well-founded dependence measure, but it agrees with |ρ| at %.4f and moves only %.2f%% of '
  'rate-matched decisions, adding %d cells to the union at 0.085 with a median |ρ| of %.4f. It '
  'carries the same information as η at a much higher computational cost (O(n²) in memory, '
  'requiring subsampling at this sample size, which introduces a seed dependence the rest of the '
  'framework does not have).'
  % (g('dcor', 'abs_rho'), 100 * rm('dcor', 'share'),
     int(XD.loc[XD.measure == 'dcor', 'adds'].iloc[0]),
     float(XD.loc[XD.measure == 'dcor', 'added_median_rho'].iloc[0])))
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.7 Preliminary recommendation')
A('')
A('Stated as a preliminary recommendation because the review asked for one, and because the '
  'historical candidate representation is not yet approved — the measurements above are on the '
  'single-season population, and §13.8 records why they cannot simply be carried over.')
A('')
A('| slot | classification | recommended here | basis |')
A('|---|---|---|---|')
A('| variance-based | η² between target classes | **η over q = 10 quantile bins of the feature, '
  'thresholded on bias-corrected ω²** — proposed as an OPTIONAL third criterion, with its '
  'marginal contribution (§13.4) on the record | Findings 2 and 3 |')
A('| correlation | \\|Spearman ρ\\| | **\\|Spearman ρ\\|, unchanged** | §1 |')
A('| complementary | max\\|Cliff δ\\| | **\\|partial Spearman ρ\\| on (age, log MV)** | Finding 2 '
  '— the only orthogonal measure in the set |')
A('| redundancy | \\|Pearson r\\| ≥ 0.90 | **max(\\|Pearson r\\|, \\|Spearman ρ\\|) ≥ 0.90** | §7 |')
A('| rejected | — | regression F-test; artificial target categories; ξ; distance correlation | '
  'Findings 1 and 3, §13.6 |')
A('')
A('**On whether to adopt η at all, the honest reading of the measurement is that it is a '
  'judgement call and not a statistical necessity**, and it is put to the review as one:')
A('')
A('- *For*: it restores the structural parallel with the approved classification framework; it '
  'is an established statistic; it is the only candidate that can see a non-monotone '
  'relationship; and the %d cells it adds at 0.085 are professionally coherent.'
  % int(ad(0.085, 'eta_adds')))
A('- *Against*: it agrees with |ρ| at %.4f; the structure it exists to find is present in %.2f%% '
  'of cells and is mostly monotone curvature Spearman already captures; it introduces a bin '
  'count and a bias correction that the rest of the framework does not need; and a third '
  'criterion joined by union widens chance exposure, which §3.2 measured for two criteria and '
  'would have to be re-measured for three.'
  % (g('eta', 'abs_rho'), 100 * float((exc > 0.005).mean())))
A('')
A('**A third criterion is not proposed as a requirement, and under no reading should it become a '
  '2-of-3 rule.** §1 established that 2-of-3 cannot be preserved when only one of the three '
  'criteria exists; adding η would make three criteria exist again, but the measured agreement '
  'structure (§13.3) means a 2-of-3 rule over {η, |ρ|, partial} would reduce in practice to '
  '"η and |ρ|", because those two agree at %.4f while the partial agrees with both at under '
  '%.2f. That would silently discard the one criterion carrying independent information.'
  % (g('eta', 'abs_rho'), max(g('abs_partial', 'abs_rho'), g('abs_partial', 'eta')) + 0.005))
A('')

#  -------------------------------------------------------------------------------------------
A('### 13.8 What is deliberately left open until the historical representation is approved')
A('')
A('The review asked for the full statistical methodology, threshold calibration and sensitivity '
  'analysis to wait. Four specific things are therefore NOT settled here, and each has a measured '
  'reason for waiting rather than a procedural one.')
A('')
A('1. **The threshold on ω².** Its median over these cells is %.6f at q = 10, three orders of '
  'magnitude below the 0.010 benchmark the classification framework used for its categoricals — '
  'because that benchmark measures a different quantity once the roles of feature and target '
  'swap, which §8 already established. Calibrating it needs the full candidate set.'
  % sw(10, 'median_omega2'))
A('2. **Whether 0.085 survives contact with the historical features at all.** The round-three '
  'work measured the multi-season restricted-permutation p95 at 0.058-0.077, close to 0.085 '
  'itself. The round-four historical measurement goes further: **the block-permutation floor in '
  'the multi-season setting is a property of the FEATURE, not of the cell**, spanning an '
  'elevenfold range inside a single cell, because the restricted permutation matches donor '
  'players on block size and therefore cannot break an association that runs through window '
  'depth. A single scalar threshold over a historical vector is not obviously defensible, and '
  'that is the central open question for the next round.')
A('3. **The redundancy structure among the historical features themselves.** The historical '
  'proposal measures each construction against the approved cutoff vocabulary; it does not '
  'measure the historical features against one another, because the set is not yet approved.')
A('4. **Sensitivity analysis.** Deferred in full, as asked.')
A('')
A('**No model has been fitted, no feature has been selected, no threshold has been applied to '
  'any dataset, and the test split has not been read.**')

add = '\n'.join(L).replace(' -- ', ' — ')
marker = '## 13. Round four'
if marker in text:
    text = text[:text.index('\n---\n\n' + marker)] if ('\n---\n\n' + marker) in text \
        else text[:text.index(marker)]
    text = text.rstrip() + '\n'
io.open(DOC, 'w', encoding='utf-8').write(text.rstrip() + '\n' + add + '\n')
print('appended section 13 to %s' % DOC)
print('%d lines total' % (io.open(DOC, encoding='utf-8').read().count('\n') + 1))
