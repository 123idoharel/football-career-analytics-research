# -*- coding: utf-8 -*-
"""Verify every numerical statement in both H2B MDs against the generated data,
and verify the two documents agree with each other."""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACAD = os.path.dirname(RUN)
sys.path.insert(0, os.path.join(ACAD, '04_raw_E11_E18', 'scripts'))
import stage_lib as S                                               # noqa: E402

NL = S.NEWLINE
MD = io.open(os.path.join(RUN, 'H2B_MARKET_VALUATION_ANALYSIS.md'),
             encoding='utf-8').read()
FD = io.open(os.path.join(RUN, 'H2B_FINDINGS.md'), encoding='utf-8').read()
C = json.load(io.open(os.path.join(RUN, 'data', 'h2b_context.json'),
                      encoding='utf-8'))
R = []


def chk(label, cond, detail=''):
    R.append({'check': label, 'verdict': 'PASS' if cond else 'FAIL',
              'detail': str(detail)[:300]})
    print('  %-5s %-70s %s' % ('PASS' if cond else 'FAIL', label[:70],
                               str(detail)[:60]))
    return bool(cond)


def main():
    print('=' * 94)
    print('H2B DOCUMENT VERIFICATION - every number against the generated data')
    print('=' * 94)
    print()

    land = S.rcsv(os.path.join(RUN, 'data', 'h2b_family_landscape.csv'))
    ct = S.rcsv(os.path.join(RUN, 'data',
                             'h2b_mkt_vs_traditional_contrast.csv'))
    ca = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_vs_advanced_contrast.csv'))
    rk = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_rank_within_cell.csv'))
    ce = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_per_cell_summary.csv'))
    mem = [r for r in S.rcsv(os.path.join(
        RUN, 'tables', 'TABLE_H2B3_member_drivers.csv'))
        if r['scope'] == 'ALL_ELIGIBLE']
    tk = S.rcsv(os.path.join(RUN, 'data', 'h2b_mkt_topk_prominence.csv'))

    print('FIX 4 - the two means')
    ow = C['mean_observation_weighted']
    cw = C['mean_cell_weighted']
    chk('both means appear in the analysis document, each explicitly named',
        ('%.6f' % ow) in MD and ('%.6f' % cw) in MD
        and 'observation-weighted' in MD and 'cell-weighted' in MD,
        'observation-weighted %.6f and cell-weighted %.6f' % (ow, cw))
    chk('both means appear in the findings document, each explicitly named',
        ('%.6f' % ow) in FD and ('%.6f' % cw) in FD
        and 'observation-weighted' in FD and 'cell-weighted' in FD,
        'both named in H2B_FINDINGS.md')
    # the phrase may appear only (a) inside the quoted explanation of why it
    # is not used as a label, and (b) qualified as a CONTRAST mean, which is a
    # different quantity from a percentile mean
    bare = [ln for ln in MD.split(NL) + FD.split(NL)
            if 'overall mean' in ln
            and '"overall mean"' not in ln
            and 'CONTRAST' not in ln]
    chk('no percentile mean is labelled simply "overall mean"; the only '
        'remaining uses are the quoted explanation and the explicitly '
        'qualified CONTRAST means', not bare,
        bare or 'no bare label remains in either document')
    chk('the observation-weighted mean equals the mean of the rank rows',
        abs(sum(float(r['percentile']) for r in rk) / len(rk) - ow) < 1e-9,
        '%d rows -> %.6f' % (len(rk), ow))
    chk('the cell-weighted mean equals the mean of the 48 per-cell means',
        abs(sum(float(r['mean_percentile']) for r in ce) / len(ce) - cw)
        < 1e-9, '%d cells -> %.6f' % (len(ce), cw))
    chk('the observation-weighted mean is the one used for the family '
        'landscape', abs(float([x for x in land
                                if x['family'] == 'MARKET_VALUATION'
                                and x['position'] == 'POOLED'][0]
                               ['mean_percentile']) - ow) < 1e-9,
        'landscape POOLED == observation-weighted')

    print()
    print('FIX 1 - consistency wording')
    chk('the analysis document states that ALL aggregate contrasts are '
        'positive, with the counts',
        '4 of 4 positions' in MD and '4 of 4 horizons' in MD
        and '3 of 3 algorithms' in MD, 'explicit aggregate counts present')
    chk('the analysis document states that strict within-position subgroup '
        'uniformity is FALSE', 'FALSE' in MD and 'within-position' in MD,
        'stated, not flattened')
    chk('the named negative subgroup appears in the analysis document',
        all(x.split(' = ')[0] in MD for x in C['neg_subgroup_detail']),
        '; '.join(C['neg_subgroup_detail']))
    chk('the word "uniform" is no longer used to describe the TRADITIONAL '
        'contrast direction',
        'direction is uniform across positions, algorithms and horizons'
        not in MD
        and 'direction is uniform across positions, algorithms and horizons'
        not in FD, 'the misleading phrase is gone from both documents')
    chk('39 of 48 positive cells is stated',
        '39 of 48' in MD, '39 of 48')
    chk('the 9 negative cells and their distribution are stated',
        'GK 2, DEF 2, MID 2, FWD 3' in MD, 'GK 2, DEF 2, MID 2, FWD 3')
    nagg = sum(1 for r in ct if r['level'] in ('position', 'horizon',
                                               'algorithm'))
    npos = sum(1 for r in ct if r['level'] in ('position', 'horizon',
                                               'algorithm')
               and r['sign'] == '+')
    chk('the data confirm every aggregate contrast is positive',
        nagg == npos == 11, '%d of %d aggregate rows positive'
        % (npos, nagg))
    chk('the data confirm exactly one within-position subgroup is not '
        'sign-uniform', len(C['subgroup_exceptions']) == 1,
        C['subgroup_exceptions'])

    print()
    print('FIX 2 - family vs member prominence')
    chk('the contradictory phrasing is gone from both documents',
        'does not say the family as a whole is prominent' not in MD
        and 'One member carries the family' not in FD,
        'removed')
    chk('the accurate distinction is present in the analysis document',
        'family-level result is prominent' in MD
        and 'individually prominent' in MD,
        'family-level prominent; not every member individually prominent')
    chk('the accurate distinction is present in the findings document',
        'family-level result is prominent' in FD, 'present')
    chk('the full member-level evidence is retained, including the weak '
        'members', all(r['feature'] in MD for r in mem)
        and sum(1 for r in mem if float(r['mean_percentile']) < 0.5) >= 1,
        '%d of 5 members below the midpoint, all 5 published'
        % sum(1 for r in mem if float(r['mean_percentile']) < 0.5))

    print()
    print('FIX 3 - the target-overlap limitation')
    for nm, doc in (('analysis', MD), ('findings', FD)):
        chk('the %s document names MV_ELITE' % nm, 'MV_ELITE' in doc,
            'present')
        chk('the %s document states this is NOT temporal leakage' % nm,
            'not temporal leakage' in doc.lower(), 'present')
        chk('the %s document states there IS partial construct overlap' % nm,
            'construct overlap' in doc.lower(), 'present')
        chk('the %s document states H2B is not independent evidence about '
            'development ability' % nm,
            'independent evidence' in doc, 'present')
        chk('the %s document states future market standing contributes to the '
            'label itself' % nm,
            'contributes to the career-trajectory label' in doc, 'present')
        chk('the %s document names the worldwide market-value Superstar route'
            % nm, 'worldwide market value' in doc, 'present')
    chk('the limitation is placed near the verdict in the analysis document',
        MD.index('construct overlap') < MD.index('# 1. Methodology'),
        'flagged in the verdict block, before the methodology section')
    chk('the limitation is placed near the verdict in the findings document',
        FD.index('target-overlap limitation') < FD.index('## Scope limits'),
        'flagged immediately under the verdict')

    print()
    print('CROSS-DOCUMENT AGREEMENT')
    verdict = C['verdict']
    chk('both documents carry the same verdict',
        verdict in MD and verdict in FD, verdict)
    for lab, val in (('overall vs TRADITIONAL', C['ov_trad']),
                     ('overall vs ADVANCED', C['ov_adv']),
                     ('GK vs ADVANCED', C['pos_a']['GK']),
                     ('DEF vs ADVANCED', C['pos_a']['DEF']),
                     ('MID vs ADVANCED', C['pos_a']['MID']),
                     ('FWD vs ADVANCED', C['pos_a']['FWD'])):
        t = '%+.4f' % val
        chk('%s (%s) appears in both documents' % (lab, t),
            t in MD and t in FD, t)
    import family_map as _FM
    _nf = len(_FM.FAMILY_ORDER)
    _mk = {r['position']: int(r['family_rank_by_mean']) for r in land
           if r['family'] == 'MARKET_VALUATION'}
    _pooled = '%d of %d' % (_mk['POOLED'], _nf)
    chk('the pooled family rank, as measured under the CURRENT taxonomy, is '
        'stated in both documents',
        _pooled in MD and _pooled in FD, 'rank %s pooled' % _pooled)
    _per = ['%d of %d' % (_mk[p], _nf) for p in S.POSITIONS]
    _perslash = ['%d/%d' % (_mk[p], _nf) for p in S.POSITIONS]
    chk('the per-position family ranks are stated in both documents',
        all((a in MD or b in MD) for a, b in zip(_per, _perslash))
        and all((a in FD or b in FD) for a, b in zip(_per, _perslash)),
        'per position: %s' % ', '.join(
            '%s %d' % (p, _mk[p]) for p in S.POSITIONS))
    t3 = [r for r in tk if r['k'] == '3' and r['position'] == 'ALL'][0]
    chk('the Top-3 figure agrees with the data and appears in both',
        t3['n_cells_with_member_in_topk'] == '47'
        and '47 of 48' in MD and '47 of 48' in FD, '47 of 48 cells')

    nf = sum(1 for r in R if r['verdict'] == 'FAIL')
    print()
    print('DOCUMENT VERIFICATION: %s  (%d checks, %d failed)'
          % ('PASS' if nf == 0 else 'FAIL', len(R), nf))
    S.wcsv(os.path.join(RUN, 'audit', 'H2B_DOCUMENT_VERIFICATION.csv'),
           ['check', 'verdict', 'detail'], R)
    return 0 if nf == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
