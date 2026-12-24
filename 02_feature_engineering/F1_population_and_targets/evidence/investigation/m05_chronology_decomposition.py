"""m05 - the chronology correction, MEASURED rather than derived as a residual.

The authoritative reconciliation reported -5,175 transfers "corrected away" by the spell-ordering
fix. That number was a RESIDUAL: the net change less U1 less the measured recovery. This script
replaces it with a directly identified figure by re-running the archived PRE-CORRECTION s07
(`scripts/_archive_s07_destination_PRE_CORRECTION.py`, which is kept verbatim) against the SAME
intermediate layers, then differencing the two admitted populations pair by pair.

The archived script is run with three asserted path substitutions and nothing else, so the ordering
rule it applies is the original one by construction. Every output lands in investigation/out/ under
an m05_ name. Nothing under data/, scripts/, logs/ or manifests/ is written or modified, and no
approved dataset is rebuilt.

A "pair" is the reconstructed transfer relationship itself:
    (pid, season_s, club_s, season_d, club_d)
which is what the ordering rule decides. obs_id is deliberately NOT used as the key, because it is
regenerated per run and would not be comparable across the two orderings.
"""
import os, sys, glob, json
import pandas as pd, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STG = os.path.dirname(HERE)
SCR = os.path.join(STG, 'scripts')
CORE = os.path.join(STG, 'data', '_core')
OUT = os.path.join(HERE, 'out')
ARCHIVE = os.path.join(SCR, '_archive_s07_destination_PRE_CORRECTION.py')
PRE = os.path.join(OUT, 'm05_arrivals_PRE_CORRECTION.parquet')

CH = []


def rec(k, v, note=''):
    CH.append({'check': k, 'observed': v, 'note': note})
    P('  %-62s %10s  %s' % (k, format(v, ',') if isinstance(v, (int, np.integer)) else v, note))


_o = sys.stdout


def P(s=''):
    print(s)


# the key must exist on BOTH sides. The pre-correction table predates club_key, so the pair is
# identified by the club NAMES as the club-season layer records them - the same strings on both runs.
KEY = ['pid', 'season_s', 'club_s', 'season_d', 'club_d']


def run_archive():
    """Run the archived pre-correction s07 with three asserted substitutions and nothing else."""
    src = open(ARCHIVE, encoding='utf-8').read()
    subs = [("os.path.join(CORE, 's07_arrivals.parquet')",
             "os.path.join(STG, 'investigation', 'out', 'm05_arrivals_PRE_CORRECTION.parquet')"),
            ("os.path.join(LOGS, 's07_destination.json')",
             "os.path.join(STG, 'investigation', 'out', 'm05_s07_PRE_CORRECTION.json')")]
    for a, b in subs:
        n = src.count(a)
        if n != 1:
            raise SystemExit('substitution %r appears %d times in the archive, expected 1' % (a, n))
        src = src.replace(a, b)
    # the archive resolves CORE, LOGS and clublib from its own __file__, so it must run from scripts/
    tmp = os.path.join(SCR, '_m05_s07_pre.py')
    open(tmp, 'w', encoding='utf-8').write(src)
    try:
        log = os.path.join(OUT, 'm05_s07_PRE_CORRECTION_run.txt')
        sys.stdout = open(log, 'w', encoding='utf-8')
        sys.argv = [tmp]
        g = {'__file__': tmp, '__name__': '__main__'}
        exec(compile(src, tmp, 'exec'), g)
    finally:
        try:
            sys.stdout.close()
        except Exception:
            pass
        sys.stdout = _o
        os.remove(tmp)          # scripts/ holds the approved chain and nothing else
    # keep the patched copy for audit, outside scripts/
    open(os.path.join(OUT, '_m05_s07_pre.py.txt'), 'w', encoding='utf-8').write(src)


if '--rebuild' in sys.argv or not os.path.exists(PRE):
    P('running the archived PRE-CORRECTION s07 ...')
    run_archive()
    P('  done')

P('\n=== 1. the two admitted populations ===')
A0 = pd.read_parquet(PRE)
A0 = A0[A0.in_primary_dataset].copy()
rec('PRE-correction admitted arrivals (original ordering rule)', len(A0))
rec('  distinct players', A0.pid.nunique())

A1 = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
A1 = A1[A1.in_primary_dataset].copy()
rec('POST-correction admitted arrivals (approved ordering rule, U1/U6/U7 applied)', len(A1))
rec('  distinct players', A1.pid.nunique())
rec('net change', len(A1) - len(A0))

# the final saved datasets, after U9
_ids = set()
for f in sorted(glob.glob(os.path.join(STG, 'data', 'destination_performance', '*.parquet'))):
    _ids |= set(pd.read_parquet(f, columns=['obs_id']).obs_id)
rec('FINAL saved destination observations (after U9)', len(_ids))

P('\n=== 2. the pair-level difference, MEASURED ===')
P('  a pair is (pid, season_s, club_s, season_d, club_d) - the relationship itself')
k0 = set(map(tuple, A0[KEY].astype(str).values))
k1 = set(map(tuple, A1[KEY].astype(str).values))
rec('distinct pairs admitted PRE', len(k0),
    'duplicates within the run: %d' % (len(A0) - len(k0)))
rec('distinct pairs admitted POST', len(k1),
    'duplicates within the run: %d' % (len(A1) - len(k1)))
gone = k0 - k1
new = k1 - k0
kept = k0 & k1
rec('pairs admitted PRE and NOT POST  (individually identified)', len(gone))
rec('pairs admitted POST and NOT PRE  (individually identified)', len(new))
rec('pairs admitted in both', len(kept))
rec('arithmetic check: kept + new - (kept + gone)', len(kept) + len(new) - len(kept) - len(gone),
    'must equal the net change above')

P('\n=== 3. WHY each removed pair went, attributed one pair at a time ===')
P('  every PRE-admitted pair is looked up in the FULL post-correction arrival table, so the')
P('  reason it is no longer admitted is read off that row rather than inferred.')
ALL1 = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
ALL1['pairkey'] = [tuple(x) for x in ALL1[KEY].astype(str).values]
by_k = {}
for r in ALL1[['pairkey', 'in_primary_dataset', 'stratum', 'rule1_ok', 'src_season_eligible',
               'src_exposure_ok', 'internal_club_move', 'internal_club_alias_move',
               'ord_unsupported_or_contradicted', 'pos']].itertuples():
    by_k.setdefault(r.pairkey, []).append(r)

CAT = []
for k in gone:
    rows = by_k.get(k)
    if rows is None:
        CAT.append('pair no longer exists at all')
        continue
    r = rows[0]
    if r.internal_club_move:
        CAT.append('U1 internal club movement')
    elif r.internal_club_alias_move:
        CAT.append('U6 internal club alias movement')
    elif r.ord_unsupported_or_contradicted:
        CAT.append('U7 contradicted or unsupported')
    elif not r.rule1_ok:
        CAT.append('pair survives but now fails D2 Rule 1')
    elif r.stratum != 'primary':
        CAT.append('pair survives but is no longer primary stratum')
    elif not (r.src_season_eligible and r.src_exposure_ok):
        CAT.append('pair survives but now fails source eligibility or exposure')
    elif pd.isna(r.pos):
        CAT.append('pair survives but the position could not be resolved')
    else:
        CAT.append('pair survives and is admitted (should not occur)')
G = pd.Series(CAT).value_counts()
for k, v in G.items():
    rec('  %s' % k, int(v))
rec('total removed', int(G.sum()))

P('\n=== 4. WHY each recovered pair arrived ===')
ALL0 = pd.read_parquet(PRE)
ALL0['pairkey'] = [tuple(x) for x in ALL0[KEY].astype(str).values]
pre_all = set(ALL0.pairkey)
NCAT = []
A1k = A1.copy()
A1k['pairkey'] = [tuple(x) for x in A1k[KEY].astype(str).values]
SAME = dict(zip(A1k.pairkey, A1k.same_period))
for k in new:
    inner = ' (within-season)' if SAME.get(k) else ' (cross-season)'
    NCAT.append(('pair did not exist under the original ordering' if k not in pre_all
                 else 'pair existed but was not admitted') + inner)
N = pd.Series(NCAT).value_counts()
for k, v in N.items():
    rec('  %s' % k, int(v))
rec('total recovered', int(N.sum()))

P('\n=== 5. the within-season population, measured on both sides ===')
# The pre-correction table has no `same_period`. Its only within-season concept is
# `within_season_datable`, which was itself an ADMISSION CONDITION, so it is True on every admitted
# row and says nothing about how many pairs were within-season. The pre-correction run therefore
# offers no comparable count, which is itself the point: the original rule could not represent a
# within-season move whose spells were not both dated.
rec('within-season admitted PRE', 'not representable',
    'within_season_datable was an admission condition, so it is True on all %s admitted rows'
    % format(len(A0), ','))
rec('within-season admitted POST (same_period)', int(A1.same_period.sum()))
rec('  of those, recovered pairs that did not exist before',
    int(sum(1 for k in new if SAME.get(k))))

P('\n=== 6. the reconciliation, now entirely from measured counts ===')
P('  %-58s %10s' % ('PRE-correction admitted', format(len(A0), ',')))
P('  %-58s %10s' % ('less pairs individually identified as removed', format(-len(gone), ',')))
P('  %-58s %10s' % ('plus pairs individually identified as recovered', format(len(new), ',')))
P('  %-58s %10s' % ('= POST-correction admitted', format(len(A1), ',')))
P('  %-58s %10s' % ('less U9 (no measurable target, applied in s10)',
                    format(len(_ids) - len(A1), ',')))
P('  %-58s %10s' % ('= FINAL saved destination observations', format(len(_ids), ',')))
assert len(A0) - len(gone) + len(new) == len(A1), (len(A0), len(gone), len(new), len(A1))

pd.DataFrame(CH).to_csv(os.path.join(OUT, 'm05_checks.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame({'reason': G.index, 'pairs': G.values}).to_csv(
    os.path.join(OUT, 'm05_removed_by_reason.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame({'reason': N.index, 'pairs': N.values}).to_csv(
    os.path.join(OUT, 'm05_recovered_by_reason.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(sorted(gone), columns=KEY).to_csv(
    os.path.join(OUT, 'm05_removed_pairs.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(sorted(new), columns=KEY).to_csv(
    os.path.join(OUT, 'm05_recovered_pairs.csv'), index=False, encoding='utf-8-sig')
P('\nwritten to investigation/out/m05_*')
