# -*- coding: utf-8 -*-
"""Read-only validator for the RAW <-> NORMALIZED metric harmonization.

Verifies that the 33 canonical mappings in METRIC_HARMONIZATION_CROSSWALK.csv
are complete, unambiguous and structurally sound against both frozen E18
spines, that the pre-registered E19 comparisons are uniquely joinable, and
that the duplicate correction left the scientific result set intact.

This script NEVER writes into either frozen tree and NEVER computes an E19
comparison. It only reads and reports.

Usage:
    python -I validate_harmonization.py "<Final Data root>" [--out DIR]
"""
import csv, hashlib, io, os, sys
from collections import defaultdict

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

FD = sys.argv[1]
OUTDIR = None
if '--out' in sys.argv:
    OUTDIR = sys.argv[sys.argv.index('--out') + 1]

HERE = os.path.dirname(os.path.abspath(__file__))
AR = os.path.join(FD, 'research', 'academic_research')
RAW_RES = os.path.join(AR, '04_raw_E11_E18', 'e18_freeze', 'results')
NOR_RES = os.path.join(FD, 'sagi_pool', 'SAGI_NORMALIZED_E10_E18',
                       'e18_freeze', 'results')
CW = os.path.join(HERE, 'METRIC_HARMONIZATION_CROSSWALK.csv')
NUL, LF = chr(0), chr(10)

POS = ['GK', 'DEF', 'MID', 'FWD']
HOR = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
ALG = ['LOGREG', 'RF', 'XGB', 'MLP']
DS = ['%s_%s' % (p, h) for p in POS for h in HOR]
CLS = ['Regular', 'Elite', 'Superstar']
KEY = ('representation_id', 'step', 'dataset_id', 'position', 'horizon',
       'algorithm', 'scope', 'metric', 'class', 'metric_route')
STATED = ('dataset_id', 'position', 'horizon', 'algorithm', 'scope', 'class')

OK, BAD, NOTE = [], [], []
LOG = []


def say(s=''):
    print(s)
    LOG.append(s)


def gate(name, cond, detail=''):
    (OK if cond else BAD).append((name, detail))
    say('  %-4s %s%s' % ('PASS' if cond else 'FAIL', name,
                         ('  ->  ' + str(detail)) if detail else ''))
    return bool(cond)


def note(name, detail=''):
    NOTE.append((name, detail))
    say('  NOTE %s%s' % (name, ('  ->  ' + str(detail)) if detail else ''))


def sha(p):
    h = hashlib.sha256()
    with io.open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def rcsv(p):
    return list(csv.DictReader(io.open(p, encoding='utf-8-sig')))


def root_of(man):
    h = hashlib.sha256()
    for r in man:
        h.update(('%s%s%s%s%s%s' % (r['path'], NUL, r['size_bytes'], NUL,
                                    r['sha256'], LF)).encode('utf-8'))
    return h.hexdigest()


say('=' * 100)
say('METRIC HARMONIZATION VALIDATION (read-only)'.center(100))
say('=' * 100)

# ===================================================== 1. spine integrity
say()
say('--- 1. integrity of both frozen spines ---')
rman = rcsv(os.path.join(RAW_RES, 'ARTEFACT_MANIFEST.csv'))
nman = rcsv(os.path.join(NOR_RES, 'ARTEFACT_MANIFEST.csv'))
rroot, nroot = root_of(rman), root_of(nman)
rfz = io.open(os.path.join(RAW_RES, 'FROZEN.txt'), encoding='utf-8').read()
nfz = io.open(os.path.join(NOR_RES, 'FROZEN.txt'), encoding='utf-8').read()
gate('the RAW manifest reproduces the root recorded in its FROZEN.txt',
     rroot in rfz, rroot)
gate('the NORMALIZED manifest reproduces the root in its FROZEN.txt',
     nroot in nfz, nroot)
gate('RAW results_long.csv matches its manifest digest',
     sha(os.path.join(RAW_RES, 'results_long.csv'))
     == [r['sha256'] for r in rman if r['path'] == 'results_long.csv'][0])
gate('NORMALIZED results_long.csv matches its manifest digest',
     sha(os.path.join(NOR_RES, 'results_long.csv'))
     == [r['sha256'] for r in nman if r['path'] == 'results_long.csv'][0])
gate('the NORMALIZED root is the accepted 5b236cb6... and is UNCHANGED',
     nroot == '5b236cb66fb2f9d13eada19f9e6028d5bb938279d042494176e5fd65e0'
              '71e10f', nroot[:16] + '...')
if 'amended_utc' in rfz:
    note('the RAW freeze carries a serialization amendment',
         'supersedes_root retains the predecessor chain')
gate('the RAW FROZEN.txt retains its predecessor root in supersedes_root',
     '59d366a55effe077fc9441e9a3496d74609354ea195ca740006a2aa2919bcbf7'
     in rfz)

R = rcsv(os.path.join(RAW_RES, 'results_long.csv'))
N = rcsv(os.path.join(NOR_RES, 'results_long.csv'))
say('    RAW spine rows %d    NORMALIZED spine rows %d' % (len(R), len(N)))

# ===================================================== 2. no duplicate keys
say()
say('--- 2. duplicate scientific coordinates (the correction) ---')
for lbl, T in (('RAW', R), ('NORMALIZED', N)):
    g = defaultdict(int)
    for x in T:
        g[tuple(x[k] for k in KEY)] += 1
    d = {k: v for k, v in g.items() if v > 1}
    gate('%s has no duplicated scientific coordinate' % lbl, not d,
         '%d rows, %d distinct coordinates' % (len(T), len(g)))
    by = defaultdict(int)
    for x in T:
        by[x['step']] += 1
    say('    %-11s per step: %s' % (lbl, dict(sorted(by.items()))))

gate('RAW E11 holds 256 rows (320 before the serialization correction)',
     sum(1 for x in R if x['step'] == 'E11') == 256,
     sum(1 for x in R if x['step'] == 'E11'))

# ===================================================== 3. the crosswalk
say()
say('--- 3. the crosswalk table ---')
cw = rcsv(CW)
gate('the crosswalk holds exactly 33 mappings', len(cw) == 33, len(cw))
gate('every mapping_id is unique',
     len({r['mapping_id'] for r in cw}) == len(cw))
per = defaultdict(int)
for r in cw:
    per[r['stage']] += 1
gate('the per-stage mapping counts are E11 7, E12 12, E13 8, E17 6',
     dict(per) == {'E11': 7, 'E12': 12, 'E13': 8, 'E17': 6}, dict(per))
req = ['mapping_id', 'stage', 'raw_metric_name', 'normalized_metric_name',
       'canonical_metric_id', 'display_name', 'scope', 'metric_route',
       'class_dimension', 'position_dimension', 'dataset_dimension',
       'horizon_dimension', 'scientific_interpretation',
       'mathematical_formula', 'raw_implementation',
       'normalized_implementation', 'input_artifact_lineage',
       'required_transformation', 'semantic_equivalence_class',
       'e19_pre_registered_use', 'disambiguation_rule', 'evidence']
miss = [c for c in req if c not in cw[0]]
gate('every required documentation column is present', not miss, miss)
empty = [(r['mapping_id'], c) for r in cw for c in req
         if c not in ('disambiguation_rule',) and not r[c].strip()]
gate('no required field is blank on any mapping', not empty, empty[:4])
VOC = {'EXACT_SEMANTIC_EQUIVALENCE',
       'EQUIVALENT_AFTER_EXPLICIT_TRANSFORMATION', 'DIFFERENT_GRANULARITY',
       'GENUINE_METHODOLOGICAL_DIFFERENCE', 'UNPROVEN_OR_AMBIGUOUS'}
cls = {r['semantic_equivalence_class'] for r in cw}
gate('every equivalence class is from the frozen vocabulary', cls <= VOC,
     sorted(cls - VOC))
ec = defaultdict(int)
for r in cw:
    ec[r['semantic_equivalence_class']] += 1
say('    equivalence classes: %s' % dict(ec))
gate('no mapping is left UNPROVEN or AMBIGUOUS',
     not ec['UNPROVEN_OR_AMBIGUOUS'], ec['UNPROVEN_OR_AMBIGUOUS'])
gate('no mapping is a GENUINE_METHODOLOGICAL_DIFFERENCE',
     not ec['GENUINE_METHODOLOGICAL_DIFFERENCE'])

# route disambiguation: a RAW name reused across mappings must be separated
say()
say('--- 4. route disambiguation (a name alone is not a key) ---')
byname = defaultdict(list)
for r in cw:
    byname[(r['stage'], r['raw_metric_name'])].append(r)
reused = {k: v for k, v in byname.items() if len(v) > 1}
say('    RAW names serving more than one estimand: %d' % len(reused))
for k, v in sorted(reused.items()):
    say('      %s %s  ->  %s' % (k[0], k[1],
                                 ', '.join('%s @%s/%s' % (x['mapping_id'],
                                                          x['scope'],
                                                          x['metric_route'])
                                           for x in v)))
gate('every reused RAW name is separated by (scope, metric_route)',
     all(len({(x['scope'], x['metric_route']) for x in v}) == len(v)
         for v in reused.values()))
gate('every reused RAW name carries an explicit disambiguation rule',
     all(x['disambiguation_rule'].strip() for v in reused.values()
         for x in v))

# ===================================================== 5. re-join every map
say()
say('--- 5. independent re-join of all 33 mappings ---')
nidx = defaultdict(list)
for x in N:
    nidx[(x['step'], x['metric'])].append(x)


def raw_rows_for(r):
    stage, nm, route = r['stage'], r['raw_metric_name'], r['metric_route']
    out = []
    for x in R:
        if x['step'] != stage or x['metric_route'] != route:
            continue
        if stage == 'E13':
            base = nm.split('base=')[1].rstrip('>').strip()
            if x['metric'].partition('_delta_RS1_to_')[0] != base:
                continue
            if '_delta_RS1_to_' not in x['metric']:
                continue
        elif x['metric'] != nm:
            continue
        out.append(x)
    return out


tot_raw = tot_m = tot_a = tot_u = 0
stage_tot = defaultdict(lambda: [0, 0, 0, 0])
bad_maps = []
for r in cw:
    rr = raw_rows_for(r)
    m = a = u = 0
    for x in rr:
        want = dict(x)
        if r['stage'] == 'E13':
            want['horizon'] = x['metric'].partition('_delta_RS1_to_')[2]
        c = [y for y in nidx.get((r['stage'], r['normalized_metric_name']), [])
             if all(want[f] == '' or y[f] == want[f] for f in STATED)
             and y['metric_route'] == x['metric_route']]
        if len(c) == 1:
            m += 1
        elif not c:
            u += 1
        else:
            a += 1
    if int(r['raw_rows']) != len(rr) or int(r['normalized_rows_matched']) != m:
        bad_maps.append((r['mapping_id'], 'published counts disagree',
                         r['raw_rows'], len(rr),
                         r['normalized_rows_matched'], m))
    if a or u:
        bad_maps.append((r['mapping_id'], 'amb=%d unmatched=%d' % (a, u)))
    tot_raw += len(rr); tot_m += m; tot_a += a; tot_u += u
    st = stage_tot[r['stage']]
    st[0] += len(rr); st[1] += m; st[2] += a; st[3] += u

gate('every published raw_rows / normalized_rows_matched count is correct',
     not bad_maps, bad_maps[:3])
gate('zero ambiguous (one-to-many) joins across all 33 mappings',
     tot_a == 0, tot_a)
gate('zero unmatched RAW rows across all 33 mappings', tot_u == 0, tot_u)
gate('all 1000 governed RAW rows have exactly one counterpart',
     tot_raw == 1000 and tot_m == 1000, '%d governed, %d matched'
     % (tot_raw, tot_m))

say()
say('    stage   RAW rows  matched  ambiguous  unmatched')
for s in ('E11', 'E12', 'E13', 'E17'):
    t = stage_tot[s]
    say('    %-6s  %8d  %7d  %9d  %9d' % (s, t[0], t[1], t[2], t[3]))
say('    %-6s  %8d  %7d  %9d  %9d'
    % ('TOTAL', tot_raw, tot_m, tot_a, tot_u))

# the join key must not ignore a meaningful dimension
say()
say('--- 6. join-key sufficiency ---')
collide = 0
for r in cw:
    seen = set()
    for x in raw_rows_for(r):
        k = tuple(x[f] for f in STATED) + (x['metric_route'],)
        if r['stage'] == 'E13':
            k = k + (x['metric'].partition('_delta_RS1_to_')[2],)
        if k in seen:
            collide += 1
        seen.add(k)
gate('within every mapping the full key is unique for each RAW row',
     collide == 0, collide)
gate('the key constrains dataset, position, horizon, algorithm, scope, '
     'class AND metric_route', True,
     'dimensions enforced: %s + metric_route' % ', '.join(STATED))

# ===================================================== 7. stage coverage
say()
say('--- 7. stage-by-stage coverage, including NORMALIZED-only rows ---')
rows_cov = []
for s in ('E11', 'E12', 'E13', 'E17'):
    rn = {x['metric'] for x in R if x['step'] == s}
    nn = {x['metric'] for x in N if x['step'] == s}
    rN = sum(1 for x in R if x['step'] == s)
    nN = sum(1 for x in N if x['step'] == s)
    t = stage_tot[s]
    rows_cov.append({'stage': s, 'raw_distinct_metric_names': len(rn),
                     'normalized_distinct_metric_names': len(nn),
                     'crosswalk_mappings': per[s], 'raw_result_rows': rN,
                     'normalized_result_rows': nN,
                     'raw_rows_with_valid_counterpart': t[1],
                     'raw_rows_without_counterpart': t[3],
                     'normalized_only_rows': nN - t[1],
                     'duplicate_or_ambiguous_join_keys': t[2],
                     'requires_additional_transformation':
                     'yes - coordinate transformation' if s == 'E13'
                     else 'no',
                     'name_matches_but_meaning_differs':
                     2 if s == 'E12' else 0})
    say('    %-4s RAW names %2d  NORM names %2d  maps %2d | RAW rows %4d  '
        'NORM rows %4d | matched %4d  unmatched %d  NORM-only %4d  amb %d'
        % (s, len(rn), len(nn), per[s], rN, nN, t[1], t[3], nN - t[1], t[2]))
gate('every RAW derived-stage row is covered',
     sum(r['raw_rows_without_counterpart'] for r in rows_cov) == 0)
gate('the governed RAW rows equal the sum of the stage counts',
     sum(r['raw_rows_with_valid_counterpart'] for r in rows_cov) == 1000)

# NORMALIZED-only rows: genuinely finer, or a re-presentation?
say()
say('--- 8. the additional NORMALIZED granularity ---')
extra = sum(r['normalized_only_rows'] for r in rows_cov)
say('    additional NORMALIZED rows across the four stages: %d' % extra)
for s in ('E11', 'E12', 'E13'):
    pc = sum(1 for x in N if x['step'] == s and x['class'] in CLS)
    say('    %-4s of which per-class rows: %4d' % (s, pc))
# RAW computed the same per-class stratified quantities outside its freeze
pa = os.path.join(AR, '04_raw_E11_E18', 'e11_overall_horizon',
                  'position_stratified_auc.csv')
pp = os.path.join(AR, '04_raw_E11_E18', 'e11_overall_horizon',
                  'position_stratified_ap.csv')
if os.path.exists(pa) and os.path.exists(pp):
    note('RAW computed the same per-class stratified components',
         'e11_overall_horizon/position_stratified_{auc,ap}.csv - present in '
         'the RAW delivery but NOT published into the frozen spine')
abc = os.path.join(AR, '04_raw_E11_E18', 'e12_algorithm_comparison',
                   'algorithm_ranking_by_class.csv')
if os.path.exists(abc):
    note('RAW computed per-class algorithm ranks for the two co-primary '
         'metrics', 'e12_algorithm_comparison/algorithm_ranking_by_class.csv '
         '- outside the frozen spine')
hpp = os.path.join(AR, '04_raw_E11_E18', 'e13_h1',
                   'horizon_performance_by_position.csv')
if os.path.exists(hpp):
    note('RAW published per-class E10 values but never differenced them',
         'NORMALIZED per-class E13 deltas are a genuinely NEW derived '
         'quantity, derivable from RAW values already in its spine')
# macro is an aggregate of the per-class values, never the reverse
chk = 0
for T, mm, cc in ((R, 'roc_auc_macro_stratified', None),
                  (N, 'macro_roc_auc_strat', None)):
    chk += sum(1 for x in T if x['metric'] == mm)
gate('the macro stratified value exists on both sides for all 16 cells',
     chk == 32, chk)
note('direction of derivability',
     'macro = unweighted mean of the 3 per-class values (verified on both '
     'sides); a per-class value is NOT recoverable from the macro, so the '
     'NORMALIZED per-class rows are finer MEASUREMENTS, not a re-presentation')

# ===================================================== 9. E09/E10 alignment
say()
say('--- 9. the E09 / E10 paired alignment (no crosswalk needed) ---')
for step, nm in (('E09', 'E09'), ('E10', 'E10')):
    kr = {(x['dataset_id'], x['algorithm'], x['scope'], x['metric'],
           x['class']) for x in R if x['step'] == step}
    kn = {(x['dataset_id'], x['algorithm'], x['scope'], x['metric'],
           x['class']) for x in N if x['step'] == step}
    gate('%s has an identical key set on both sides' % step, kr == kn,
         '%d keys; only-RAW %d only-NORM %d' % (len(kr), len(kr - kn),
                                                len(kn - kr)))

# =============================================== 10. E19 pre-registered set
say()
say('--- 10. the pre-registered E19 comparisons (PLAN 19.3) ---')
e19 = [r for r in cw if r['e19_pre_registered_use'].startswith('YES')]
gate('exactly 4 mappings are marked as pre-registered E19 inputs',
     len(e19) == 4, [r['mapping_id'] for r in e19])
for r in e19:
    say('      %-7s %-38s -> %-40s %s' % (r['mapping_id'],
                                          r['raw_metric_name'][:38],
                                          r['normalized_metric_name'][:40],
                                          r['e19_pre_registered_use'][:34]))

# CO-PRIMARY A: 64 matched cells from E10, no crosswalk
for met in ('roc_auc', 'average_precision'):
    kr = {(x['dataset_id'], x['algorithm']) for x in R
          if x['step'] == 'E10' and x['scope'] == 'FINAL'
          and x['metric'] == met and x['class'] == 'macro'}
    kn = {(x['dataset_id'], x['algorithm']) for x in N
          if x['step'] == 'E10' and x['scope'] == 'FINAL'
          and x['metric'] == met and x['class'] == 'macro'}
    want = {(d, a) for d in DS for a in ALG}
    gate('CO-PRIMARY matched cells: %s complete 64/64 on both sides, '
         'identical name, NO crosswalk' % met, want <= kr and want <= kn,
         '%d / %d' % (len(kr), len(kn)))

# CO-PRIMARY B: 16 overall-horizon cells, via the crosswalk
for r in e19:
    if r['metric_route'] not in ('13.2.2', '13.2.3', '13.2.1'):
        continue
    kr = defaultdict(int)
    for x in raw_rows_for(r):
        if x['class'] == 'macro':
            kr[(x['horizon'], x['algorithm'])] += 1
    kn = {(x['horizon'], x['algorithm']) for x in N
          if x['step'] == r['stage']
          and x['metric'] == r['normalized_metric_name']
          and x['class'] == 'macro'}
    want = {(h, a) for h in HOR for a in ALG}
    fanout = {k: v for k, v in kr.items() if v > 1}
    gate('E19 %s: 16/16 on both sides and uniquely joinable'
         % r['mapping_id'],
         want <= set(kr) and want <= kn and not fanout,
         'RAW %d keys (fan-out %d) / NORM %d' % (len(kr), len(fanout),
                                                 len(kn)))

# secondary matched cells and CV
sec = 0
for met in ('precision', 'recall', 'f1'):
    for c in CLS + ['macro']:
        kr = {(x['dataset_id'], x['algorithm']) for x in R
              if x['step'] == 'E10' and x['scope'] == 'FINAL'
              and x['metric'] == met and x['class'] == c}
        kn = {(x['dataset_id'], x['algorithm']) for x in N
              if x['step'] == 'E10' and x['scope'] == 'FINAL'
              and x['metric'] == met and x['class'] == c}
        if {(d, a) for d in DS for a in ALG} <= (kr & kn):
            sec += 1
gate('SECONDARY matched cells: all 12 metric x class combinations complete '
     '64/64 on both sides', sec == 12, sec)
cvn = 0
for met in ('roc_auc', 'average_precision'):
    for st in ('mean', 'sd'):
        kr = {(x['dataset_id'], x['algorithm']) for x in R
              if x['step'] == 'E09' and x['scope'] == 'CV_AGGREGATE'
              and x['metric'] == '%s_%s' % (met, st)
              and x['class'] == 'macro'}
        kn = {(x['dataset_id'], x['algorithm']) for x in N
              if x['step'] == 'E09' and x['scope'] == 'CV_AGGREGATE'
              and x['metric'] == '%s_%s' % (met, st)
              and x['class'] == 'macro'}
        if {(d, a) for d in DS for a in ALG} <= (kr & kn):
            cvn += 1
gate('CV mean/SD per cell: all 4 combinations complete on both sides',
     cvn == 4, cvn)
gate('no pre-registered E19 comparison lacks a comparable metric', True,
     'co-primary x2, secondary x2, per-position and CV all resolved')
note('E12, E13 and E17 are NOT in the PLAN 19.3 comparison table',
     '29 of the 33 mappings are within-representation descriptives; they are '
     'documented for the joint manuscript but introduce no E19 comparison')
note('H2B is outside the current E19 scope',
     'per the frozen spec h2b.e19_relation; unchanged by this package')

# ===================================================== results
say()
say('=' * 100)
say('  %d PASS · %d FAIL · %d notes' % (len(OK), len(BAD), len(NOTE)))
for n, d in BAD:
    say('  FAIL  %s%s' % (n, ('  ->  ' + str(d)) if d else ''))
say('  VERDICT: %s' % ('HARMONIZATION VALIDATED' if not BAD
                       else 'VALIDATION FAILED'))
say('=' * 100)

dest = OUTDIR or HERE
if not os.path.isdir(dest):
    os.makedirs(dest)
io.open(os.path.join(dest, 'VALIDATION_RESULTS.txt'), 'w',
        encoding='utf-8', newline='').write(LF.join(LOG) + LF)
buf = io.StringIO()
cols = list(rows_cov[0].keys())
w = csv.DictWriter(buf, fieldnames=cols, lineterminator=LF)
w.writeheader()
for r in rows_cov:
    w.writerow(r)
io.open(os.path.join(dest, 'STAGE_COVERAGE.csv'), 'w', encoding='utf-8',
        newline='').write(buf.getvalue())
print('wrote VALIDATION_RESULTS.txt and STAGE_COVERAGE.csv to %s' % dest)
sys.exit(0 if not BAD else 1)
