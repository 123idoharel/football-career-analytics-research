# -*- coding: utf-8 -*-
"""E01 - audit the 16 staged RAW POOLs.  EXEC E01.  No feature is removed here."""
import collections
import csv
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

T0 = time.time()
OUT = C.stage_dir('e01_pool_audit')

inventory, descriptives, missingness, constants, nearconst, classdist = [], [], [], [], [], []
checksums = []
pool_cols = {}          # dsid -> (audit, candidates)
class_by_player = collections.defaultdict(set)
cohort_by_player = collections.defaultdict(dict)
ids_by_dataset = {}
gates = []
notes = []

for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)
    path = os.path.join(C.POOL_STAGED, '%s.csv' % dsid)
    header, rows = C.read_pool(path)
    checksums.append((dsid, C.sha256_file(path)))

    aud = C.audit_block(hor)
    missing_audit = [c for c in aud if c not in header]
    cand = [c for c in header if c not in aud and c != C.TARGET]

    pool_cols[dsid] = (aud, cand)
    ids = [r['wyscout_id'] for r in rows]
    ids_by_dataset[dsid] = ids

    # identity / target bookkeeping
    for r in rows:
        class_by_player[r['wyscout_id']].add(r[C.TARGET])
        cohort_by_player[r['wyscout_id']][hor] = r.get('pos_horizon', '')

    cc = collections.Counter(r[C.TARGET] for r in rows)
    n = len(rows)
    for cl in C.CLASSES:
        classdist.append({'dataset_id': dsid, 'class': cl, 'n': cc.get(cl, 0),
                          'proportion': '%.6f' % (cc.get(cl, 0) / float(n)) if n else ''})

    inventory.append({
        'dataset_id': dsid, 'position': pos, 'horizon': hor, 'n': n,
        'n_regular': cc.get('Regular', 0), 'n_elite': cc.get('Elite', 0),
        'n_superstar': cc.get('Superstar', 0),
        'pct_regular': '%.4f' % (100.0 * cc.get('Regular', 0) / n),
        'pct_elite': '%.4f' % (100.0 * cc.get('Elite', 0) / n),
        'pct_superstar': '%.4f' % (100.0 * cc.get('Superstar', 0) / n),
        'n_candidates': len(cand), 'audit_block_width': len(aud),
        'n_columns_total': len(header), 'sha256': checksums[-1][1]})

    # per-feature descriptives over the CANDIDATES
    for f in cand:
        raw = [r.get(f, '') for r in rows]
        vals = [C.to_float(v) for v in raw]
        obs = [v for v in vals if v is not None]
        nmiss = n - len(obs)
        mrate = nmiss / float(n)
        missingness.append({'dataset_id': dsid, 'feature': f,
                            'n_nonmissing': len(obs), 'n_missing': nmiss,
                            'missing_rate': '%.6f' % mrate})
        descriptives.append({
            'dataset_id': dsid, 'feature': f, 'n_nonmissing': len(obs),
            'missing_rate': '%.6f' % mrate,
            'min': '' if not obs else '%.6g' % min(obs),
            'max': '' if not obs else '%.6g' % max(obs),
            'mean': '' if not obs else '%.6g' % C.mean(obs),
            'median': '' if not obs else '%.6g' % C.median(obs),
            'sd': '' if C.sd(obs) is None else '%.6g' % C.sd(obs)})
        if obs and len(set(obs)) == 1:
            constants.append({'dataset_id': dsid, 'feature': f,
                              'reason': 'zero variance among observed values',
                              'value': '%.6g' % obs[0]})
        if obs:
            modal, mc = collections.Counter(obs).most_common(1)[0]
            share = mc / float(len(obs))
            if share >= 0.99:
                nearconst.append({'dataset_id': dsid, 'feature': f,
                                  'modal_value': '%.6g' % modal,
                                  'modal_share': '%.6f' % share,
                                  'n_nonmissing': len(obs)})

    # ---- per-dataset gates
    gates.append(('%s: readable, %d rows' % (dsid, n), n > 0, '%d rows' % n))
    gates.append(('%s: wyscout_id unique' % dsid, len(set(ids)) == len(ids),
                  '%d unique of %d' % (len(set(ids)), len(ids))))
    bad_int = [i for i in ids
               if not (i.lstrip('-').isdigit() and i.lstrip('-') != '')]
    gates.append(('%s: every wyscout_id parses as a signed integer' % dsid,
                  not bad_int, 'offenders: %s' % (bad_int[:3] or 'none')))
    gates.append(('%s: audit-block width == %d' % (dsid, C.AUDIT_WIDTH[hor]),
                  len(aud) == C.AUDIT_WIDTH[hor] and not missing_audit,
                  'width %d, missing %s' % (len(aud), missing_audit or 'none')))
    gates.append(('%s: the 3 invariants present by exact name' % dsid,
                  all(c in header for c in C.INVARIANTS),
                  str([c for c in C.INVARIANTS if c not in header]) or 'all present'))
    gates.append(('%s: final_class present and never null' % dsid,
                  C.TARGET in header and all(r[C.TARGET] in C.CLASSES for r in rows),
                  'distinct values: %s' % sorted(set(r[C.TARGET] for r in rows))))
    # The plan's "GK 30 / DEF 40 / MID 41 / FWD 39" is the PER-POSITION candidate
    # pool (the union across that position's four horizons).  Per-DATASET counts are
    # horizon-dependent by construction, because trend / multi-season / market-value
    # change features cannot exist at RS1.  The per-dataset authority is therefore
    # FEATURE_MANIFEST.csv, checked globally below; here we only assert that the
    # dataset's count never EXCEEDS its position pool.
    gates.append(('%s: candidate count <= the %s pool of %d'
                  % (dsid, pos, C.CANDIDATE_COUNT[pos]),
                  len(cand) <= C.CANDIDATE_COUNT[pos],
                  '%d candidates' % len(cand)))
    gates.append(('%s: no column unaccounted for' % dsid,
                  len(aud) + len(cand) + 1 == len(header),
                  '%d + %d + 1 = %d vs header %d'
                  % (len(aud), len(cand), len(aud) + len(cand) + 1, len(header))))
    full_missing = [m['feature'] for m in missingness
                    if m['dataset_id'] == dsid and m['n_nonmissing'] == 0]
    gates.append(('%s: no feature 100%% missing' % dsid, not full_missing,
                  'offenders: %s' % (full_missing[:3] or 'none')))

# ---------------------------------------------------------------- global checks
rs1_union = set()
for p in C.POSITIONS:
    rs1_union |= set(ids_by_dataset['%s_RS1' % p])

horizon_union, horizon_classes, horizon_disjoint = {}, {}, {}
for h in C.HORIZONS:
    u, cc, sizes = set(), collections.Counter(), []
    for p in C.POSITIONS:
        dsid = '%s_%s' % (p, h)
        s = set(ids_by_dataset[dsid])
        sizes.append(len(s))
        u |= s
    # class totals per horizon, counted from the four files
    for p in C.POSITIONS:
        dsid = '%s_%s' % (p, h)
        path = os.path.join(C.POOL_STAGED, '%s.csv' % dsid)
        _, rows = C.read_pool(path)
        cc.update(r[C.TARGET] for r in rows)
    horizon_union[h] = u
    horizon_classes[h] = cc
    horizon_disjoint[h] = (sum(sizes) == len(u))

gates.append(('RS1 id union is exactly %d players' % C.EXPECTED_N,
              len(rs1_union) == C.EXPECTED_N, '%d' % len(rs1_union)))
for h in C.HORIZONS:
    gates.append(('%s: id union == %d and equals the RS1 union' % (h, C.EXPECTED_N),
                  len(horizon_union[h]) == C.EXPECTED_N
                  and horizon_union[h] == rs1_union,
                  'n=%d, equal_to_RS1=%s' % (len(horizon_union[h]),
                                             horizon_union[h] == rs1_union)))
    exp = C.EXPECTED_CLASS_N
    got = horizon_classes[h]
    gates.append(('%s: class totals are %d / %d / %d'
                  % (h, exp['Regular'], exp['Elite'], exp['Superstar']),
                  all(got.get(k, 0) == v for k, v in exp.items()),
                  'Regular=%d Elite=%d Superstar=%d'
                  % (got.get('Regular', 0), got.get('Elite', 0),
                     got.get('Superstar', 0))))
    gates.append(('%s: the 4 position files are disjoint and partition the population'
                  % h, horizon_disjoint[h],
                  'sum of sizes == union size: %s' % horizon_disjoint[h]))

# per-position candidate pool == the plan 6 figure, and horizon nesting
for p in C.POSITIONS:
    u = set()
    for h in C.HORIZONS:
        u |= set(pool_cols['%s_%s' % (p, h)][1])
    gates.append(('%s: per-position candidate pool (union over horizons) == %d'
                  % (p, C.CANDIDATE_COUNT[p]),
                  len(u) == C.CANDIDATE_COUNT[p], '%d in the union' % len(u)))
    widest = set(pool_cols['%s_RS1_5' % p][1])
    gates.append(('%s: the widest horizon RS1_5 carries the whole pool' % p,
                  widest == u, '%d at RS1_5 vs %d in the union' % (len(widest), len(u))))
    nested = all(set(pool_cols['%s_%s' % (p, C.HORIZONS[i])][1])
                 <= set(pool_cols['%s_%s' % (p, C.HORIZONS[i + 1])][1])
                 for i in range(len(C.HORIZONS) - 1))
    gates.append(('%s: candidate sets are monotonically nested across horizons' % p,
                  nested, 'nested=%s' % nested))

multi = {k: sorted(v) for k, v in class_by_player.items() if len(v) != 1}
gates.append(('every player has exactly ONE final_class across all 16 files',
              not multi, 'offenders: %d' % len(multi)))

# cohort switching
switch_rows = []
cohort_change = {h: 0 for h in C.HORIZONS}
for pid in C.canonical_ids(rs1_union):
    per = cohort_by_player[pid]
    rs1 = per.get('RS1', '')
    distinct = set(per.values())
    for h in C.HORIZONS:
        if per.get(h, '') != rs1:
            cohort_change[h] += 1
    switch_rows.append({'wyscout_id': pid, 'pos_RS1': rs1,
                        'pos_RS1_2': per.get('RS1_2', ''),
                        'pos_RS1_3': per.get('RS1_3', ''),
                        'pos_RS1_5': per.get('RS1_5', ''),
                        'n_distinct_cohorts': len(distinct)})
n_switchers = sum(1 for r in switch_rows if r['n_distinct_cohorts'] > 1)

# cross-check candidate classification against the upstream FEATURE_MANIFEST
man_ok, man_detail = None, 'FEATURE_MANIFEST.csv not found'
manp = os.path.join(C.POOL_SOURCE, 'FEATURE_MANIFEST.csv')
if os.path.exists(manp):
    with io.open(manp, encoding='utf-8-sig', newline='') as fh:
        mrows = list(csv.DictReader(fh))
    hmap = {'RS1': 'RS1', 'RS1_2': 'RS1-2', 'RS1_3': 'RS1-3', 'RS1_5': 'RS1-5'}
    mism = []
    for dsid in C.DATASETS:
        pos, hor = C.split_dataset_id(dsid)
        want = {r['column_name'] for r in mrows
                if r['position'] == pos and r['horizon_applicability'] == hmap[hor]
                and r['model_feature'] == 'True'}
        got = set(pool_cols[dsid][1])
        if want != got:
            mism.append((dsid, sorted(want - got)[:3], sorted(got - want)[:3]))
    man_ok = not mism
    man_detail = ('all 16 datasets agree with the manifest' if man_ok
                  else 'mismatches: %s' % mism[:2])
gates.append(('candidate sets agree with the upstream FEATURE_MANIFEST (cross-check)',
              man_ok is True, man_detail))

# ---------------------------------------------------------------- outputs
C.write_csv(os.path.join(OUT, 'pool_inventory.csv'),
            ['dataset_id', 'position', 'horizon', 'n', 'n_regular', 'n_elite',
             'n_superstar', 'pct_regular', 'pct_elite', 'pct_superstar',
             'n_candidates', 'audit_block_width', 'n_columns_total', 'sha256'],
            inventory)
C.write_csv(os.path.join(OUT, 'feature_descriptives.csv'),
            ['dataset_id', 'feature', 'n_nonmissing', 'missing_rate', 'min', 'max',
             'mean', 'median', 'sd'], descriptives)
C.write_csv(os.path.join(OUT, 'missingness.csv'),
            ['dataset_id', 'feature', 'n_nonmissing', 'n_missing', 'missing_rate'],
            missingness)
C.write_csv(os.path.join(OUT, 'constant_features.csv'),
            ['dataset_id', 'feature', 'reason', 'value'], constants)
C.write_csv(os.path.join(OUT, 'near_constant_features.csv'),
            ['dataset_id', 'feature', 'modal_value', 'modal_share', 'n_nonmissing'],
            nearconst)
C.write_csv(os.path.join(OUT, 'class_distribution.csv'),
            ['dataset_id', 'class', 'n', 'proportion'], classdist)
C.write_csv(os.path.join(OUT, 'cohort_switchers.csv'),
            ['wyscout_id', 'pos_RS1', 'pos_RS1_2', 'pos_RS1_3', 'pos_RS1_5',
             'n_distinct_cohorts'], switch_rows)
C.write_csv(os.path.join(OUT, 'cohort_change_counts.csv'),
            ['horizon', 'n_players_differing_from_RS1_cohort'],
            [[h, cohort_change[h]] for h in C.HORIZONS])
with io.open(os.path.join(OUT, 'pool_checksums.txt'), 'w', encoding='utf-8',
             newline='') as fh:
    for dsid, h in checksums:
        fh.write('%s  data/pool/%s.csv\n' % (h, dsid))
C.write_csv(os.path.join(OUT, 'TABLE_A_partial.csv'),
            ['dataset_id', 'position', 'horizon', 'n', 'n_regular', 'n_elite',
             'n_superstar', 'pct_regular', 'pct_elite', 'pct_superstar',
             'n_candidates', 'n_selected'],
            [dict(list(r.items()) + [('n_selected', 'PENDING E07')]) for r in inventory])

ok = all(g[1] for g in gates)
wall = time.time() - T0

# ---------------------------------------------------------------- report
L = []
L.append('# E01 - POOL audit')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Quality-control the 16 local RAW POOLs and record their realized descriptive '
         'state. **No feature is removed at this step.**')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('data/pool/<DATASET_ID>.csv        x16, read-only')
L.append('cross-check only:')
L.append('  ../data/pre_model_raw/FEATURE_MANIFEST.csv')
L.append('```')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('Every file was read with `csv.reader` through `common.read_pool` '
         '(encoding `utf-8-sig`, so a BOM is tolerated). **A real CSV parser is '
         'mandatory here**: candidate names such as `Accurate passes, %` and '
         '`Average long pass length, m` contain commas, and a manual split on `,` '
         'would shatter them and silently change the candidate count.')
L.append('')
L.append('Column classification is derived from the frozen audit-block list in '
         'PLAN 6 - `audit = AUDIT_BASE + AUDIT_EXTRA[horizon]`, `target = final_class`, '
         '`candidates = everything else` - and then independently cross-checked against '
         '`FEATURE_MANIFEST.csv` (`model_feature == True` per position and horizon).')
L.append('')
L.append('Per-feature statistics use only observed values; the excluded count is '
         'printed. SD uses the sample convention `ddof=1`. Near-constant is defined as '
         'EXEC E01 defines it: a modal share `>= 0.99` of the non-missing rows.')
L.append('')
L.append('Script: `scripts/e01_pool_audit.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e01_pool_audit.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
for f in ['pool_inventory.csv', 'feature_descriptives.csv', 'missingness.csv',
          'constant_features.csv', 'near_constant_features.csv',
          'class_distribution.csv', 'cohort_switchers.csv', 'cohort_change_counts.csv',
          'pool_checksums.txt', 'TABLE_A_partial.csv']:
    L.append('e01_pool_audit/%s' % f)
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('### Inventory - all 16 datasets')
L.append('')
L.append('| dataset_id | N | Regular | Elite | Superstar | % Reg | % Eli | % Sup '
         '| candidates | audit width | total cols |')
L.append('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
for r in inventory:
    L.append('| `%s` | %d | %d | %d | %d | %s | %s | %s | %d | %d | %d |'
             % (r['dataset_id'], r['n'], r['n_regular'], r['n_elite'], r['n_superstar'],
                r['pct_regular'], r['pct_elite'], r['pct_superstar'],
                r['n_candidates'], r['audit_block_width'], r['n_columns_total']))
L.append('')
L.append('### Population, per horizon')
L.append('')
L.append('```')
L.append('%-8s %8s %8s %8s %8s   %s' % ('horizon', 'N', 'Regular', 'Elite', 'Superst',
                                         'partition of the 2,101'))
for h in C.HORIZONS:
    cc = horizon_classes[h]
    L.append('%-8s %8d %8d %8d %8d   %s'
             % (h, len(horizon_union[h]), cc.get('Regular', 0), cc.get('Elite', 0),
                cc.get('Superstar', 0), 'exact' if horizon_disjoint[h] else 'OVERLAP'))
L.append('')
L.append('RS1 union = %d players; every horizon union is identical to it.'
         % len(rs1_union))
L.append('```')
L.append('')
L.append('### Candidate counts - per dataset and per position')
L.append('')
L.append('```')
L.append('%-12s %10s   %s' % ('dataset_id', 'candidates', 'position pool'))
for r in inventory:
    L.append('%-12s %10d   %d' % (r['dataset_id'], r['n_candidates'],
                                  C.CANDIDATE_COUNT[r['position']]))
L.append('')
for p in C.POSITIONS:
    u = set()
    for h in C.HORIZONS:
        u |= set(pool_cols['%s_%s' % (p, h)][1])
    L.append('%-4s union over horizons = %2d   plan 6 figure = %2d   match=%s'
             % (p, len(u), C.CANDIDATE_COUNT[p], len(u) == C.CANDIDATE_COUNT[p]))
L.append('```')
L.append('')
L.append('**Clarification recorded, not a methodology change.** The plan 6 figure '
         '`GK 30 / DEF 40 / MID 41 / FWD 39` is the **per-position candidate pool** - '
         "it equals the union across that position's four horizons, and equals the "
         'widest horizon `RS1_5`, in all four positions. Per-**dataset** candidate '
         'counts are horizon-dependent **by construction**: trend features, '
         'multi-season features and market-value change features cannot exist at RS1, '
         "because a single season has no trend to measure. This matches the plan's own "
         '`DEVELOPMENT_TREND (13)` family, described there as "Form-A change features". '
         'The realized sets are monotonically nested across horizons in all four '
         'positions and agree exactly with `FEATURE_MANIFEST.csv` per '
         '`(position, horizon)`.')
L.append('')
L.append('Features present at `DEF_RS1_5` but absent at `DEF_RS1` - the 10 that make '
         'the difference:')
L.append('')
L.append('```')
for f_ in sorted(set(pool_cols['DEF_RS1_5'][1]) - set(pool_cols['DEF_RS1'][1])):
    L.append('  %s' % f_)
L.append('```')
L.append('')
L.append('### Missingness')
L.append('')
hi = sorted(missingness, key=lambda m: -float(m['missing_rate']))[:12]
L.append('Total feature-dataset cells examined: %d.' % len(missingness))
L.append('')
nz = [m for m in missingness if float(m['missing_rate']) > 0]
L.append('Cells with any missing value: **%d** of %d (%.1f%%).'
         % (len(nz), len(missingness), 100.0 * len(nz) / len(missingness)))
L.append('')
L.append('Highest missing rates observed:')
L.append('')
L.append('| dataset_id | feature | missing rate |')
L.append('|---|---|---:|')
for m in hi:
    L.append('| `%s` | `%s` | %.4f |' % (m['dataset_id'], m['feature'],
                                         float(m['missing_rate'])))
L.append('')
L.append('### Constant and near-constant features')
L.append('')
L.append('```')
L.append('constant (zero variance among observed values) : %d' % len(constants))
for c in constants[:20]:
    L.append('    %-14s %-44s value=%s' % (c['dataset_id'], c['feature'], c['value']))
L.append('near-constant (modal share >= 0.99)            : %d' % len(nearconst))
for c in nearconst[:20]:
    L.append('    %-14s %-44s share=%s' % (c['dataset_id'], c['feature'],
                                           c['modal_share']))
L.append('```')
L.append('')
L.append('### Cohort switching')
L.append('')
L.append('```')
L.append('players whose cohort is not identical at all four horizons : %d of %d'
         % (n_switchers, len(switch_rows)))
L.append('')
L.append('%-8s %s' % ('horizon', 'players whose cohort differs from their RS1 cohort'))
for h in C.HORIZONS:
    L.append('%-8s %d' % (h, cohort_change[h]))
L.append('```')
L.append('')
L.append('### Checksums of the staged POOLs')
L.append('')
L.append('| dataset_id | sha256 |')
L.append('|---|---|')
for dsid, h in checksums:
    L.append('| `%s` | `%s` |' % (dsid, h))
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('Every mandatory gate of EXEC E01, listed individually - %d assertions.'
         % len(gates))
L.append('')
L.append('```')
for label, res, detail in gates:
    L.append('%-4s - %-62s %s' % ('PASS' if res else 'STOP', label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
if notes:
    for n in notes:
        L.append('- %s' % n)
L.append('- `%d` constant and `%d` near-constant feature-dataset cells were found. '
         'EXEC E01 records these and does **not** stop: no feature is removed at E01. '
         'They are carried into E07, where the frozen selector excludes a constant '
         'column with reason `unscoreable_constant`.' % (len(constants), len(nearconst)))
L.append('- Missingness is recorded, never imputed at this step. Imputation happens '
         'only inside a fit scope, from E06 onward.')
L.append('- Descriptives differing from the NORMALIZED run is expected by design '
         '(PLAN 7.1) and is not an anomaly.')
L.append('')
L.append('## 9. Deviations')
L.append('')
L.append('```')
L.append('NONE')
L.append('```')
L.append('')
L.append('## 10. Stage verdict')
L.append('')
L.append('```')
L.append('PASS' if ok else 'STOP')
L.append('```')

C.emit_section('e01.md', '\n'.join(L) + '\n')
C.log_run('E01', 'pool audit', '16 datasets, %d gates' % len(gates), '%.1f' % wall)

print('=' * 78)
bad = [g for g in gates if not g[1]]
print('gates: %d   failures: %d' % (len(gates), len(bad)))
for label, res, detail in bad:
    print('STOP %-60s %s' % (label, detail))
print('N(RS1 union) = %d ; switchers = %d ; constants = %d ; near-constants = %d'
      % (len(rs1_union), n_switchers, len(constants), len(nearconst)))
print('E01 verdict:', 'PASS' if ok else 'STOP')
sys.exit(0 if ok else 1)
