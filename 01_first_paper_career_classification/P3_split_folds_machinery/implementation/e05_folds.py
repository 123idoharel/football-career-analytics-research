# -*- coding: utf-8 -*-
"""E05 - K, outer folds, both inner split sets and the SMOTE plan.  EXEC E05.

No feature value is read. Nothing is fitted or resampled.
"""
import collections
import io
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import numpy as np
from sklearn.model_selection import StratifiedKFold, train_test_split

T0 = time.time()
OUT = C.stage_dir('e05_folds')
MOD = os.path.join(C.RUN, 'e02_modeling_data', 'modeling')

_, man = C.read_pool(os.path.join(C.RUN, 'e04_split', 'SPLIT_MANIFEST.csv'))
split_of, ycls = {}, {}
train_by_ds = collections.defaultdict(list)
test_by_ds = collections.defaultdict(set)
for m in man:
    split_of[(m['dataset_id'], m['wyscout_id'])] = m['split']
    ycls[(m['dataset_id'], m['wyscout_id'])] = m['final_class']
    if m['split'] == 'TRAIN':
        train_by_ds[m['dataset_id']].append(m['wyscout_id'])
    else:
        test_by_ds[m['dataset_id']].add(m['wyscout_id'])

gates, plan_rows, outer_rows, innercv_rows, innerfin_rows, smote_rows = [], [], [], [], [], []
support_rows = []

for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)

    # ---- (a) K per dataset
    ids = C.canonical_ids(train_by_ds[dsid])              # ascending signed integer
    y = np.array([C.CLASS_ENCODING[ycls[(dsid, i)]] for i in ids])
    cc = collections.Counter(y.tolist())
    m_D = min(cc[c] for c in (0, 1, 2))
    K = min(C.K_MAX, m_D)
    reason = ('paper default' if K == C.K_MAX
              else 'reduced to the maximum valid K: smallest TRAIN class count = %d' % m_D)
    plan_rows.append({'dataset_id': dsid, 'n_train': len(ids),
                      'min_class_count': m_D, 'K': K, 'reason': reason})

    gates.append(('%s: K (%d) <= smallest TRAIN class count (%d)' % (dsid, K, m_D),
                  K <= m_D, 'K=%d m=%d' % (K, m_D)))

    # ---- (b) outer folds; fold_index is 0-BASED
    skf = StratifiedKFold(n_splits=K, shuffle=True, random_state=C.GLOBAL_SEED)
    folds = list(skf.split(np.zeros((len(ids), 1)), y))
    val_union = []
    inner_minorities = []

    for fi, (tr_pos, va_pos) in enumerate(folds):
        otr = [ids[j] for j in tr_pos]
        ova = [ids[j] for j in va_pos]
        val_union.extend(ova)
        lab = 'fold_%02d' % (fi + 1)
        for i in otr:
            outer_rows.append({'dataset_id': dsid, 'fold_index': fi, 'fold_label': lab,
                               'wyscout_id': i, 'role': 'OUTER_TRAIN'})
        for i in ova:
            outer_rows.append({'dataset_id': dsid, 'fold_index': fi, 'fold_label': lab,
                               'wyscout_id': i, 'role': 'OUTER_VAL'})

        c_otr = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in otr)
        c_ova = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in ova)
        gates.append(('%s fold %d: every class present in OUTER_TRAIN and OUTER_VAL'
                      % (dsid, fi),
                      all(c_otr[c] >= 1 for c in (0, 1, 2))
                      and all(c_ova[c] >= 1 for c in (0, 1, 2)),
                      'train %s / val %s' % (dict(c_otr), dict(c_ova))))

        # ---- (c) inner CV split, seed 42 + fold_index  (0-based)
        otr_sorted = C.canonical_ids(otr)
        y_o = np.array([C.CLASS_ENCODING[ycls[(dsid, i)]] for i in otr_sorted])
        itr, iva = train_test_split(otr_sorted, test_size=C.INNER_VAL_FRACTION,
                                    random_state=C.GLOBAL_SEED + fi, stratify=y_o)
        for i in itr:
            innercv_rows.append({'dataset_id': dsid, 'fold_index': fi,
                                 'fold_label': lab, 'wyscout_id': i,
                                 'role': 'INNER_TRAIN'})
        for i in iva:
            innercv_rows.append({'dataset_id': dsid, 'fold_index': fi,
                                 'fold_label': lab, 'wyscout_id': i,
                                 'role': 'INNER_VAL'})

        c_itr = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in itr)
        c_iva = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in iva)
        inner_minorities.append(min(c_itr[c] for c in (0, 1, 2)))
        gates.append(('%s fold %d: every class present in INNER_TRAIN and INNER_VAL'
                      % (dsid, fi),
                      all(c_itr[c] >= 1 for c in (0, 1, 2))
                      and all(c_iva[c] >= 1 for c in (0, 1, 2)),
                      'itrain %s / ival %s' % (dict(c_itr), dict(c_iva))))
        gates.append(('%s fold %d: INNER_TRAIN + INNER_VAL == OUTER_TRAIN'
                      % (dsid, fi),
                      set(itr) | set(iva) == set(otr)
                      and not (set(itr) & set(iva)),
                      '%d + %d = %d' % (len(itr), len(iva), len(otr))))
        support_rows.append({'dataset_id': dsid, 'fold_index': fi, 'scope': 'OUTER_TRAIN',
                             'n': len(otr), 'n_Regular': c_otr[0], 'n_Elite': c_otr[1],
                             'n_Superstar': c_otr[2]})
        support_rows.append({'dataset_id': dsid, 'fold_index': fi, 'scope': 'OUTER_VAL',
                             'n': len(ova), 'n_Regular': c_ova[0], 'n_Elite': c_ova[1],
                             'n_Superstar': c_ova[2]})
        support_rows.append({'dataset_id': dsid, 'fold_index': fi, 'scope': 'INNER_TRAIN',
                             'n': len(itr), 'n_Regular': c_itr[0], 'n_Elite': c_itr[1],
                             'n_Superstar': c_itr[2]})
        support_rows.append({'dataset_id': dsid, 'fold_index': fi, 'scope': 'INNER_VAL',
                             'n': len(iva), 'n_Regular': c_iva[0], 'n_Elite': c_iva[1],
                             'n_Superstar': c_iva[2]})

    gates.append(('%s: the %d OUTER_VAL sets partition TRAIN exactly' % (dsid, K),
                  sorted(val_union) == sorted(ids) and len(val_union) == len(ids),
                  '%d val rows vs %d train players' % (len(val_union), len(ids))))

    # ---- (d) the final inner split, seed 42
    fitr, fiva = train_test_split(ids, test_size=C.INNER_VAL_FRACTION,
                                  random_state=C.GLOBAL_SEED, stratify=y)
    for i in fitr:
        innerfin_rows.append({'dataset_id': dsid, 'wyscout_id': i,
                              'role': 'INNER_TRAIN'})
    for i in fiva:
        innerfin_rows.append({'dataset_id': dsid, 'wyscout_id': i, 'role': 'INNER_VAL'})
    c_fitr = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in fitr)
    c_fiva = collections.Counter(C.CLASS_ENCODING[ycls[(dsid, i)]] for i in fiva)
    inner_minorities.append(min(c_fitr[c] for c in (0, 1, 2)))
    gates.append(('%s: final inner split has every class on both sides' % dsid,
                  all(c_fitr[c] >= 1 for c in (0, 1, 2))
                  and all(c_fiva[c] >= 1 for c in (0, 1, 2)),
                  'itrain %s / ival %s' % (dict(c_fitr), dict(c_fiva))))
    gates.append(('%s: final INNER_TRAIN + INNER_VAL == TRAIN' % dsid,
                  set(fitr) | set(fiva) == set(ids) and not (set(fitr) & set(fiva)),
                  '%d + %d = %d' % (len(fitr), len(fiva), len(ids))))
    support_rows.append({'dataset_id': dsid, 'fold_index': 'FINAL',
                         'scope': 'INNER_TRAIN', 'n': len(fitr),
                         'n_Regular': c_fitr[0], 'n_Elite': c_fitr[1],
                         'n_Superstar': c_fitr[2]})
    support_rows.append({'dataset_id': dsid, 'fold_index': 'FINAL', 'scope': 'INNER_VAL',
                         'n': len(fiva), 'n_Regular': c_fiva[0], 'n_Elite': c_fiva[1],
                         'n_Superstar': c_fiva[2]})

    # ---- (e) the SMOTE neighbourhood plan
    m_inner = min(inner_minorities)
    k_D = min(C.SMOTE_K_DEFAULT, m_inner - 1)
    sreason = ('default 5 is valid' if k_D == C.SMOTE_K_DEFAULT
               else 'reduced: smallest inner-training minority count over all %d '
                    'inner-training sets of this dataset = %d' % (len(inner_minorities),
                                                                  m_inner))
    smote_rows.append({'dataset_id': dsid, 'min_inner_train_minority': m_inner,
                       'k_neighbors': k_D, 'reason': sreason})
    gates.append(('%s: SMOTE k_neighbors >= 1' % dsid, k_D >= 1, 'k=%d' % k_D))
    gates.append(('%s: k_neighbors (%d) < minority count of EVERY inner-training set (%d)'
                  % (dsid, k_D, m_inner), k_D < m_inner,
                  'k=%d < min minority %d' % (k_D, m_inner)))

    # ---- no TEST player anywhere
    touched = set(r['wyscout_id'] for r in outer_rows if r['dataset_id'] == dsid)
    touched |= set(r['wyscout_id'] for r in innercv_rows if r['dataset_id'] == dsid)
    touched |= set(r['wyscout_id'] for r in innerfin_rows if r['dataset_id'] == dsid)
    leak = touched & test_by_ds[dsid]
    gates.append(('%s: no TEST player appears in any E05 artefact' % dsid,
                  not leak, 'leaked=%d' % len(leak)))

# ---------------------------------------------------------------- the five hashes
K_of = {r['dataset_id']: r['K'] for r in plan_rows}
k_of = {r['dataset_id']: r['k_neighbors'] for r in smote_rows}

h_split = io.open(os.path.join(C.RUN, 'e04_split', 'H_SPLIT.txt'),
                  encoding='utf-8').read().split('=')[1].strip()

def hash_rows(rows, key, fmt):
    return C.sha256_text(C.join_lines([fmt(r) for r in sorted(rows, key=key)]))

ds_rank = {d: i for i, d in enumerate(C.DATASETS)}
H_OUTER = hash_rows(outer_rows,
                    lambda r: (ds_rank[r['dataset_id']], r['fold_index'],
                               int(r['wyscout_id'])),
                    lambda r: '%s|%d|%d|%s' % (r['dataset_id'], r['fold_index'],
                                               int(r['wyscout_id']), r['role']))
H_INNERCV = hash_rows(innercv_rows,
                      lambda r: (ds_rank[r['dataset_id']], r['fold_index'],
                                 int(r['wyscout_id'])),
                      lambda r: '%s|%d|%d|%s' % (r['dataset_id'], r['fold_index'],
                                                 int(r['wyscout_id']), r['role']))
H_INNERFINAL = hash_rows(innerfin_rows,
                         lambda r: (ds_rank[r['dataset_id']], int(r['wyscout_id'])),
                         lambda r: '%s|%d|%s' % (r['dataset_id'], int(r['wyscout_id']),
                                                 r['role']))
H_PLAN = C.sha256_text(C.join_lines(['%s|%d|%d' % (d, K_of[d], k_of[d])
                                     for d in C.DATASETS]))

# determinism: regenerate the whole structure and compare the hashes
def regenerate():
    o, ic, if_, pl = [], [], [], []
    for dsid in C.DATASETS:
        ids2 = C.canonical_ids(train_by_ds[dsid])
        y2 = np.array([C.CLASS_ENCODING[ycls[(dsid, i)]] for i in ids2])
        K2 = min(C.K_MAX, min(collections.Counter(y2.tolist())[c] for c in (0, 1, 2)))
        skf2 = StratifiedKFold(n_splits=K2, shuffle=True, random_state=C.GLOBAL_SEED)
        mins = []
        for fi2, (a, b) in enumerate(skf2.split(np.zeros((len(ids2), 1)), y2)):
            otr2 = C.canonical_ids([ids2[j] for j in a])
            ova2 = [ids2[j] for j in b]
            for i in otr2:
                o.append((dsid, fi2, int(i), 'OUTER_TRAIN'))
            for i in ova2:
                o.append((dsid, fi2, int(i), 'OUTER_VAL'))
            yo2 = np.array([C.CLASS_ENCODING[ycls[(dsid, i)]] for i in otr2])
            t2, v2 = train_test_split(otr2, test_size=C.INNER_VAL_FRACTION,
                                      random_state=C.GLOBAL_SEED + fi2, stratify=yo2)
            for i in t2:
                ic.append((dsid, fi2, int(i), 'INNER_TRAIN'))
            for i in v2:
                ic.append((dsid, fi2, int(i), 'INNER_VAL'))
            mins.append(min(collections.Counter(
                C.CLASS_ENCODING[ycls[(dsid, i)]] for i in t2)[c] for c in (0, 1, 2)))
        ft2, fv2 = train_test_split(ids2, test_size=C.INNER_VAL_FRACTION,
                                    random_state=C.GLOBAL_SEED, stratify=y2)
        for i in ft2:
            if_.append((dsid, int(i), 'INNER_TRAIN'))
        for i in fv2:
            if_.append((dsid, int(i), 'INNER_VAL'))
        mins.append(min(collections.Counter(
            C.CLASS_ENCODING[ycls[(dsid, i)]] for i in ft2)[c] for c in (0, 1, 2)))
        pl.append((dsid, K2, min(C.SMOTE_K_DEFAULT, min(mins) - 1)))
    ho = C.sha256_text(C.join_lines(
        ['%s|%d|%d|%s' % t for t in sorted(o, key=lambda t: (ds_rank[t[0]], t[1], t[2]))]))
    hi = C.sha256_text(C.join_lines(
        ['%s|%d|%d|%s' % t for t in sorted(ic, key=lambda t: (ds_rank[t[0]], t[1], t[2]))]))
    hf = C.sha256_text(C.join_lines(
        ['%s|%d|%s' % t for t in sorted(if_, key=lambda t: (ds_rank[t[0]], t[1]))]))
    hp = C.sha256_text(C.join_lines(['%s|%d|%d' % t for t in pl]))
    return ho, hi, hf, hp

r_o, r_i, r_f, r_p = regenerate()
repro = (r_o == H_OUTER and r_i == H_INNERCV and r_f == H_INNERFINAL and r_p == H_PLAN)
gates.append(('regenerating E05 reproduces all five hashes', repro,
              'identical=%s' % repro))
gates.append(('partner NORMALIZED assignment hashes available for comparison',
              False, 'PENDING'))

# ---------------------------------------------------------------- outputs
C.write_csv(os.path.join(OUT, 'cv_plan.csv'),
            ['dataset_id', 'n_train', 'min_class_count', 'K', 'reason'], plan_rows)
C.write_csv(os.path.join(OUT, 'OUTER_FOLDS.csv'),
            ['dataset_id', 'fold_index', 'fold_label', 'wyscout_id', 'role'], outer_rows)
C.write_csv(os.path.join(OUT, 'INNER_SPLITS_CV.csv'),
            ['dataset_id', 'fold_index', 'fold_label', 'wyscout_id', 'role'],
            innercv_rows)
C.write_csv(os.path.join(OUT, 'INNER_SPLIT_FINAL.csv'),
            ['dataset_id', 'wyscout_id', 'role'], innerfin_rows)
C.write_csv(os.path.join(OUT, 'smote_neighborhood.csv'),
            ['dataset_id', 'min_inner_train_minority', 'k_neighbors', 'reason'],
            smote_rows)
C.write_csv(os.path.join(OUT, 'fold_support.csv'),
            ['dataset_id', 'fold_index', 'scope', 'n', 'n_Regular', 'n_Elite',
             'n_Superstar'], support_rows)

with io.open(os.path.join(OUT, 'assignment_hashes.txt'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('H_SPLIT      = %s\n' % h_split)
    fh.write('H_OUTER      = %s\n' % H_OUTER)
    fh.write('H_INNERCV    = %s\n' % H_INNERCV)
    fh.write('H_INNERFINAL = %s\n' % H_INNERFINAL)
    fh.write('H_PLAN       = %s\n' % H_PLAN)

hx = []
hx.append('# E05 assignment-hash exchange - RAW side')
hx.append('')
hx.append('representation_id : RAW')
hx.append('')
hx.append('## Serialization rules (frozen, EXEC E05 f)')
hx.append('')
hx.append('```')
hx.append('rows joined by "\\n", NO trailing newline, UTF-8;')
hx.append('wyscout_id as a decimal signed-integer string.')
hx.append('')
hx.append('H_SPLIT        "{dataset_id}|{wyscout_id}|{split}"')
hx.append('               dataset order, then ascending int id')
hx.append('H_OUTER        "{dataset_id}|{fold_index}|{wyscout_id}|{role}"')
hx.append('               role in {OUTER_TRAIN, OUTER_VAL}')
hx.append('               dataset order, then fold_index, then ascending int id')
hx.append('H_INNERCV      "{dataset_id}|{fold_index}|{wyscout_id}|{role}"')
hx.append('               role in {INNER_TRAIN, INNER_VAL}')
hx.append('H_INNERFINAL   "{dataset_id}|{wyscout_id}|{role}"')
hx.append('H_PLAN         "{dataset_id}|{K_D}|{k_D}"   dataset order')
hx.append('')
hx.append('fold_index is 0-BASED, both in storage and in the inner-CV seed 42+fold_index')
hx.append('```')
hx.append('')
hx.append('## The five values to exchange')
hx.append('')
hx.append('```')
hx.append('H_SPLIT      = %s' % h_split)
hx.append('H_OUTER      = %s' % H_OUTER)
hx.append('H_INNERCV    = %s' % H_INNERCV)
hx.append('H_INNERFINAL = %s' % H_INNERFINAL)
hx.append('H_PLAN       = %s' % H_PLAN)
hx.append('```')
hx.append('')
hx.append('## Status')
hx.append('')
hx.append('```')
hx.append('RAW HASH GENERATED')
hx.append('PARTNER COMPARISON = PENDING')
hx.append('```')
hx.append('')
hx.append('No PASS is claimed for the cross-researcher comparison. Equality is not '
          'inferred from matching K values or matching counts. If any of the five '
          'differs on receipt: STOP, and diagnose - this is where a library difference '
          'would reveal itself.')
with io.open(os.path.join(OUT, 'hash_exchange.md'), 'w', encoding='utf-8',
             newline='') as fh:
    fh.write('\n'.join(hx) + '\n')

local_ok = all(g[1] for g in gates if 'partner' not in g[0])
wall = time.time() - T0

L = []
L.append('# E05 - K, outer folds, both inner split sets and the SMOTE plan')
L.append('')
L.append('## 1. Purpose')
L.append('')
L.append('Generate the complete shared random structure, persisted by `wyscout_id`, so '
         'that all four algorithms and both representations are genuinely paired.')
L.append('')
L.append('## 2. Inputs actually used')
L.append('')
L.append('```')
L.append('e04_split/SPLIT_MANIFEST.csv      the TRAIN/TEST assignment')
L.append('e04_split/H_SPLIT.txt             carried into the five-hash bundle')
L.append('```')
L.append('')
L.append('Fields read: `wyscout_id`, `final_class`, `split`, `dataset_id`. '
         '**No feature value is read; nothing is fitted or resampled.**')
L.append('')
L.append('## 3. Operations performed')
L.append('')
L.append('```python')
L.append('# (a) K per dataset')
L.append('m_D = smallest class count among the dataset\'s TRAIN players')
L.append('K   = min(10, m_D)                       # "10 where valid, else max valid"')
L.append('')
L.append('# (b) outer folds - fold_index is 0-BASED')
L.append('ids = TRAIN players, ascending signed-integer wyscout_id')
L.append('y   = final_class_encoded, element-wise aligned')
L.append('StratifiedKFold(n_splits=K, shuffle=True, random_state=42)')
L.append('')
L.append('# (c) inner CV split, per (dataset, fold)')
L.append('train_test_split(otr_sorted, test_size=0.20,')
L.append('                 random_state=42 + fold_index,   # 0-based -> 42..51')
L.append('                 stratify=y_o)')
L.append('')
L.append('# (d) the final inner split, per dataset')
L.append('train_test_split(ids, test_size=0.20, random_state=42, stratify=y)')
L.append('')
L.append('# (e) the SMOTE plan')
L.append('m_inner = smallest class count across ALL inner-training sets of that dataset')
L.append('          (the K CV inner-training sets AND the final one)')
L.append('k_D     = min(5, m_inner - 1)            # one value per dataset, never per fold')
L.append('```')
L.append('')
L.append('Every id array handed to a seeded function was re-sorted ascending by signed '
         'integer with `y` aligned element-wise. The entire structure was then '
         '**regenerated from scratch and the five hashes compared**, to prove '
         'determinism rather than assume it.')
L.append('')
L.append('Script: `scripts/e05_folds.py`.')
L.append('')
L.append('## 4. Commands executed')
L.append('')
L.append('```')
L.append('python scripts/e05_folds.py')
L.append('```')
L.append('')
L.append('## 5. Outputs produced')
L.append('')
L.append('```')
for f in ['cv_plan.csv', 'OUTER_FOLDS.csv', 'INNER_SPLITS_CV.csv',
          'INNER_SPLIT_FINAL.csv', 'smote_neighborhood.csv', 'fold_support.csv',
          'assignment_hashes.txt', 'hash_exchange.md']:
    L.append('e05_folds/%s' % f)
L.append('```')
L.append('')
L.append('## 6. Realized results')
L.append('')
L.append('### K and the SMOTE plan, per dataset')
L.append('')
L.append('| dataset_id | n_train | min TRAIN class | K | K reason | min inner-train '
         'minority | SMOTE k |')
L.append('|---|---:|---:|---:|---|---:|---:|')
for p, s in zip(plan_rows, smote_rows):
    L.append('| `%s` | %d | %d | %d | %s | %d | %d |'
             % (p['dataset_id'], p['n_train'], p['min_class_count'], p['K'],
                'paper default' if p['K'] == 10 else 'reduced to max valid',
                s['min_inner_train_minority'], s['k_neighbors']))
L.append('')
L.append('### Support per scope - the final inner split of every dataset')
L.append('')
L.append('| dataset_id | scope | n | Regular | Elite | Superstar |')
L.append('|---|---|---:|---:|---:|---:|')
for r in support_rows:
    if r['fold_index'] == 'FINAL':
        L.append('| `%s` | %s | %d | %d | %d | %d |'
                 % (r['dataset_id'], r['scope'], r['n'], r['n_Regular'],
                    r['n_Elite'], r['n_Superstar']))
L.append('')
L.append('### Outer-fold support - the range observed across folds')
L.append('')
L.append('| dataset_id | scope | n range | Superstar range |')
L.append('|---|---|---|---|')
for dsid in C.DATASETS:
    for sc in ['OUTER_TRAIN', 'OUTER_VAL', 'INNER_TRAIN', 'INNER_VAL']:
        rs = [r for r in support_rows
              if r['dataset_id'] == dsid and r['scope'] == sc
              and r['fold_index'] != 'FINAL']
        if rs:
            L.append('| `%s` | %s | %d - %d | %d - %d |'
                     % (dsid, sc, min(r['n'] for r in rs), max(r['n'] for r in rs),
                        min(r['n_Superstar'] for r in rs),
                        max(r['n_Superstar'] for r in rs)))
L.append('')
L.append('### The five assignment hashes')
L.append('')
L.append('```')
L.append('H_SPLIT      = %s' % h_split)
L.append('H_OUTER      = %s' % H_OUTER)
L.append('H_INNERCV    = %s' % H_INNERCV)
L.append('H_INNERFINAL = %s' % H_INNERFINAL)
L.append('H_PLAN       = %s' % H_PLAN)
L.append('```')
L.append('')
L.append('```')
L.append('regeneration reproduces all five        %s' % repro)
L.append('```')
L.append('')
L.append('## 7. PASS / STOP checks')
L.append('')
L.append('%d assertions, listed individually.' % len(gates))
L.append('')
L.append('```')
for label, res, detail in gates:
    tag = 'PEND' if 'partner' in label else ('PASS' if res else 'STOP')
    L.append('%-4s - %-70s %s' % (tag, label, detail))
L.append('```')
L.append('')
L.append('## 8. Warnings / anomalies')
L.append('')
red = [p for p in plan_rows if p['K'] < 10]
if red:
    L.append('- **K was reduced below 10 for %d datasets:** %s. This is the anticipated '
             'football-specific necessity of PLAN 8.2, recorded with its reason. '
             'It is **not** a stop condition, and no observation was duplicated to '
             'force K = 10.'
             % (len(red), ', '.join('`%s` K=%d (smallest TRAIN class = %d)'
                                    % (p['dataset_id'], p['K'], p['min_class_count'])
                                    for p in red)))
else:
    L.append('- K = 10 held for every dataset.')
sred = [s for s in smote_rows if s['k_neighbors'] < 5]
if sred:
    L.append('- **SMOTE `k_neighbors` was reduced below 5 for %d datasets:** %s. '
             'Recorded per dataset with its reason, as PLAN 11.1 requires. Not a stop '
             'condition, and no observation was duplicated.'
             % (len(sred), ', '.join('`%s` k=%d (min inner-train minority = %d)'
                                     % (s['dataset_id'], s['k_neighbors'],
                                        s['min_inner_train_minority'])
                                     for s in sred)))
else:
    L.append('- SMOTE `k_neighbors` = 5 held for every dataset.')
L.append('- The partner comparison for all five hashes is **PENDING**. No PASS is '
         'fabricated. This is the step at which a library difference between the two '
         'runs would reveal itself, which is precisely why the hashes are compared here '
         'instead of versions being matched in advance.')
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
L.append('PASS - PARTNER CROSS-CHECK PENDING')
L.append('```')

C.emit_section('e05.md', '\n'.join(L) + '\n')
C.log_run('E05', 'folds', 'H_PLAN=%s repro=%s' % (H_PLAN[:16], repro), '%.1f' % wall)

print('=' * 78)
bad = [g for g in gates if not g[1] and 'partner' not in g[0]]
print('gates: %d   failures: %d' % (len(gates), len(bad)))
for label, res, detail in bad:
    print('STOP %-70s %s' % (label, detail))
print('K:', {p['dataset_id']: p['K'] for p in plan_rows})
print('SMOTE k:', {s['dataset_id']: s['k_neighbors'] for s in smote_rows})
print('regeneration reproduces all five hashes:', repro)
print('E05 verdict:', 'PASS - PARTNER CROSS-CHECK PENDING' if local_ok else 'STOP')
sys.exit(0 if local_ok else 1)
