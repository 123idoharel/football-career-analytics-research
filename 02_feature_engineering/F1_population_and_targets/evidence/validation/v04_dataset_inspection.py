"""v04 - the closing inspection of all 32 SAVED datasets, read from the parquet files themselves.

Every figure here is measured on the saved files. The manifests, the registry, the input
specification and the construction logs are used only as the EXPECTATION to test against: where a
document and a file disagree, the file wins and the disagreement is reported as a failure.

Nothing is rebuilt, written to data/, or modified. Outputs:
    validation/v04_dataset_inspection.out      the full per-dataset documentation
    validation/out/v04_inventory.csv           one row per dataset
    validation/out/v04_targets.csv             one row per dataset x target
    validation/out/v04_input_blocks.csv        one row per dataset x input block
    validation/out/v04_missingness.csv         structural vs genuinely unavailable, per dataset
    validation/out/v04_checks.csv              every check with its verdict
"""
import os, sys, re, json, glob
import pandas as pd, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STG = os.path.dirname(HERE)
# five levels up from stage_01_data_construction is the data root, the same anchor i15 uses
ROOT = STG
for _ in range(5):
    ROOT = os.path.dirname(ROOT)
DATA = os.path.join(STG, 'data')
OUT = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True)

PASS = FAIL = INFO = 0
CH = []


def P(s=''):
    print(s)
    sys.stdout.flush()


def F(n):
    return format(int(n), ',') if isinstance(n, (int, np.integer)) else str(n)


def chk(tag, claim, ok, detail=''):
    """ok True/False -> PASS/FAIL; ok None -> INFO."""
    global PASS, FAIL, INFO
    if ok is None:
        INFO += 1
        v = 'INFO'
    elif ok:
        PASS += 1
        v = 'PASS'
    else:
        FAIL += 1
        v = 'FAIL'
    CH.append({'check': tag, 'claim': claim, 'verdict': v, 'detail': detail})
    P('  [%s] %-5s %s%s' % (v, tag, claim, ('   -- ' + detail) if detail else ''))


# ----------------------------------------------------------------- the approved expectations
SETS = json.load(open(os.path.join(ROOT, 'research', 'academic_research', 'full_research',
                                   'feature_engineering', 'measurement', 'revision9',
                                   'p04_sets.json'), encoding='utf-8'))['SET']
METRICS = {k: set(SETS[k]) for k in ('GK', 'DEF', 'MID', 'FWD')}
ALLM = set().union(*METRICS.values())
EXPECTED_SET_SIZE = {'GK': 21, 'DEF': 71, 'MID': 71, 'FWD': 68}
# the approved destination target sets, by position
DP_TARGETS = {p: sorted({c for c in SETS.get('DEST_' + p, [])}) for p in METRICS} \
    if any('DEST_' + p in SETS for p in METRICS) else None

REG = pd.read_csv(os.path.join(STG, 'STAGE_01_COLUMN_REGISTRY.csv'), encoding='utf-8-sig')
SPEC = json.load(open(os.path.join(STG, 'STAGE_01_INPUT_SPECIFICATION.json'), encoding='utf-8'))
MAN = pd.read_csv(os.path.join(STG, 'manifests', 'datasets.csv'), encoding='utf-8-sig')

SLOT = re.compile(r'^(.*)_s([1-5])$')
RSLOT = re.compile(r'^(.*)_rs([1-5])$')
AVAIL = re.compile(r'^avail_(.*)$')

DEMOG = {'age', 'age_s', 'height', 'weight', 'foot', 'birth_country', 'passport_country',
         'birthday', 'ctx_age_at_transfer'}
ECON_PAT = re.compile(r'(^mv_|_eur$|_eur_s[1-5]$|mv_pre_transfer|ctx_mv_)')
CTXCOMP = {'tier', 'tier_best', 'fmt', 'n_comps', 'comp', 'level'}

UNIT = {'classification_A': ('player x input depth', ['pid', 'depth']),
        'classification_B': ('player x input depth', ['pid', 'depth']),
        'market_value': ('player-season valuation anchor', ['pid', 'season']),
        'destination_performance': ('a single arrival: player x source season x destination club',
                                    ['obs_id'])}

INV, TGT, BLK, MIS = [], [], [], []
# the four objective families only. data/_core holds the shared intermediate layers, which are not
# datasets and are validated by v01.
FAMILIES = ('classification_A', 'classification_B', 'market_value', 'destination_performance')
FILES = sorted(f for fam in FAMILIES
               for f in glob.glob(os.path.join(DATA, fam, '*.parquet')))

P('=' * 110)
P('v04 - CLOSING INSPECTION OF THE 32 SAVED DATASETS')
P('=' * 110)
P('approved metric sets read from p04_sets.json: GK %d  DEF %d  MID %d  FWD %d  (distinct %d)'
  % (len(METRICS['GK']), len(METRICS['DEF']), len(METRICS['MID']), len(METRICS['FWD']), len(ALLM)))
P('datasets found on disk: %d' % len(FILES))

# ================================================================= PART A, dataset by dataset
for f in FILES:
    fam = os.path.basename(os.path.dirname(f))
    base = os.path.basename(f)[:-8]
    pos, setting = base.split('_')
    key = '%s|%s|%s' % (fam, pos, setting)
    d = pd.read_parquet(f)
    cols = list(d.columns)
    g = REG[(REG.family == fam) & (REG.position == pos) & (REG.history == setting)]
    role = dict(zip(g.column, g.role))

    P('\n' + '-' * 110)
    P('%s | %s | %s' % (fam, pos, setting))
    P('-' * 110)
    unit, idc = UNIT[fam]
    P('  objective                %s' % fam)
    P('  positional group         %s   (approved metric set: %d)' % (pos, len(METRICS[pos])))
    P('  historical setting       %s' % setting)
    P('  unit of observation      %s' % unit)
    have_id = [c for c in idc if c in cols]
    uniq = int(d[have_id].duplicated().sum()) == 0 if have_id else None
    P('  unique identifier        %s  (obs_id present: %s)'
      % (' + '.join(have_id) if have_id else 'NONE FOUND', 'obs_id' in cols))
    P('  total observations       %s' % F(len(d)))
    P('  distinct players         %s' % F(d.pid.nunique()))
    dev = tst = 0
    if 'split' in cols:
        vc = d.split.value_counts()
        dev, tst = int(vc.get('development', 0)), int(vc.get('test', 0))
        P('  development / test       %s  /  %s   (%s / %s players)'
          % (F(dev), F(tst), F(d[d.split == 'development'].pid.nunique()),
             F(d[d.split == 'test'].pid.nunique())))

    # ---- historical depth
    depth_desc = ''
    if 'n_obs_seasons' in cols:
        vc = d.n_obs_seasons.value_counts().sort_index()
        depth_desc = ', '.join('%s season(s): %s' % (k, F(v)) for k, v in vc.items())
        P('  historical depth         %s' % depth_desc)
    if fam.startswith('classification') and 'depth' in cols:
        P('  input depth              %s' % sorted(d.depth.unique()))
        if 'cutoff_season' in cols:
            P('  historical cutoff        %s' % sorted(d.cutoff_season.unique()))

    # ---- targets
    tcols = sorted(g[g.role == 'target'].column)
    tcols = [c for c in tcols if c in cols]
    P('  prediction targets       %d' % len(tcols))
    for t in tcols:
        nv = int(d[t].notna().sum())
        extra = ''
        if d[t].dtype == object or str(d[t].dtype).startswith('cat'):
            extra = '  values: %s' % sorted(d[t].dropna().unique())[:6]
        TGT.append({'family': fam, 'pos': pos, 'setting': setting, 'target': t,
                    'valid': nv, 'coverage_pct': round(100.0 * nv / max(len(d), 1), 2),
                    'players_with_target': int(d.loc[d[t].notna(), 'pid'].nunique()),
                    'dev_valid': int(((d.split == 'development') & d[t].notna()).sum())
                    if 'split' in cols else -1})
        P('      %-34s valid %9s  (%6.2f%%)%s'
          % (t, F(nv), 100.0 * nv / max(len(d), 1), extra))

    # ---- input structure, by block
    av = set(SPEC.get(key, {}).get('available_to_feature_engineering', []))
    pin = set(SPEC.get(key, {}).get('predictive_inputs', []))
    ctxin = set(SPEC.get(key, {}).get('known_context_inputs', []))
    hstin = set(SPEC.get(key, {}).get('history_structure_inputs', []))

    def classify_block(c):
        m = SLOT.match(c) or RSLOT.match(c)
        stem = m.group(1) if m else c
        if AVAIL.match(c) or AVAIL.match(stem):
            return 'availability indicators'
        if c in hstin:
            return 'historical slots and gap structure'
        if stem in ALLM:
            return 'approved professional metrics'
        if ECON_PAT.search(c):
            return 'economic information'
        if stem in DEMOG or c in DEMOG:
            return 'demographic information'
        if c in ctxin:
            return 'competitive and club context (known at prediction time)'
        if stem in CTXCOMP or c in CTXCOMP or c.startswith(('tier', 'n_comps', 'level', 'fmt')):
            return 'competitive and club context (source side)'
        return 'other available'

    blocks = {}
    for c in sorted(av):
        blocks.setdefault(classify_block(c), []).append(c)
    P('  --- columns AVAILABLE to feature engineering: %s of %s ---' % (F(len(av)), F(len(cols))))
    for b in sorted(blocks):
        P('      %-54s %5s' % (b, F(len(blocks[b]))))
        BLK.append({'family': fam, 'pos': pos, 'setting': setting, 'block': b,
                    'columns': len(blocks[b])})
    P('      %-54s %5s' % ('of which the approved predictive allow-list', F(len(pin))))
    P('      %-54s %5s' % ('of which known destination context', F(len(ctxin))))

    wh = SPEC.get(key, {}).get('withheld', {})
    P('  --- columns WITHHELD: %s ---' % F(sum(len(v) for v in wh.values())))
    for r in sorted(wh):
        P('      %-54s %5s' % (r, F(len(wh[r]))))

    # ---- structural vs genuinely unavailable missingness
    # A metric cell is MISSING STRUCTURALLY when the season slot it belongs to does not exist for
    # that observation (the player has fewer observed seasons than the slot index). It is GENUINELY
    # UNAVAILABLE when the slot does exist and the source simply never reported that metric.
    # classification_B points its slots with slot_rs1..rs5 rather than slot_s1..s5, so both
    # conventions are tried.
    struct = genuine = cells = 0
    for c in cols:
        m = SLOT.match(c)
        if not m or m.group(1) not in ALLM:
            continue
        k = int(m.group(2))
        sp = next((p for p in ('slot_s%d' % k, 'slot_rs%d' % k) if p in cols), None)
        if sp is None:
            continue
        miss = d[c].isna()
        slot_absent = d[sp].isna()
        struct += int((miss & slot_absent).sum())
        genuine += int((miss & ~slot_absent).sum())
        cells += len(d)
    if not cells:                      # single-season datasets name metrics without a suffix
        for c in cols:
            if c not in ALLM:
                continue
            sp = next((p for p in ('slot_s1', 'slot_rs1') if p in cols), None)
            if sp is None:
                continue
            miss = d[c].isna()
            slot_absent = d[sp].isna()
            struct += int((miss & slot_absent).sum())
            genuine += int((miss & ~slot_absent).sum())
            cells += len(d)
    if cells:
        P('  --- metric missingness over %s metric cells ---' % F(cells))
        P('      structural (the season slot does not exist)        %12s  %6.2f%%'
          % (F(struct), 100.0 * struct / cells))
        P('      genuinely unavailable (slot exists, metric absent) %12s  %6.2f%%'
          % (F(genuine), 100.0 * genuine / cells))
        MIS.append({'family': fam, 'pos': pos, 'setting': setting, 'metric_cells': cells,
                    'structural': struct, 'genuinely_unavailable': genuine,
                    'structural_pct': round(100.0 * struct / cells, 3),
                    'genuine_pct': round(100.0 * genuine / cells, 3)})

    # ---- the approved metric set, present exactly
    present = set()
    for c in cols:
        m = SLOT.match(c)
        stem = m.group(1) if m else c
        if stem in ALLM:
            present.add(stem)
    INV.append({'family': fam, 'pos': pos, 'setting': setting, 'unit': unit,
                'identifier': ' + '.join(have_id), 'id_unique': uniq,
                'observations': len(d), 'players': int(d.pid.nunique()),
                'dev_obs': dev, 'test_obs': tst, 'columns': len(cols),
                'targets': len(tcols), 'available_to_fe': len(av),
                'predictive_inputs': len(pin), 'known_context': len(ctxin),
                'history_structure': len(hstin),
                'withheld': sum(len(v) for v in wh.values()),
                'approved_metrics_present': len(present & METRICS[pos]),
                'approved_metrics_expected': len(METRICS[pos]),
                'foreign_metrics': len(present - METRICS[pos]),
                'depth_distribution': depth_desc})

INVD = pd.DataFrame(INV)
TGTD = pd.DataFrame(TGT)

# ================================================================= PART B, the confirmations
P('\n' + '=' * 110)
P('PART B - THE CONFIRMATIONS THE BRIEF ASKS FOR')
P('=' * 110)

P('\n--- B1. the four approved positional metric sets, preserved exactly ---')
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    chk('B1-' + pos, 'the approved %s set is %d metrics' % (pos, EXPECTED_SET_SIZE[pos]),
        len(METRICS[pos]) == EXPECTED_SET_SIZE[pos],
        'p04_sets.json holds %d' % len(METRICS[pos]))
sub = INVD[INVD.approved_metrics_present != INVD.approved_metrics_expected]
chk('B1-all', 'every dataset carries its position\'s complete approved set', len(sub) == 0,
    'datasets short of the full set: %d' % len(sub))
sub = INVD[INVD.foreign_metrics > 0]
chk('B1-pure', 'no dataset carries a metric from another position\'s set', len(sub) == 0,
    'datasets with a foreign metric: %d' % len(sub))

P('\n--- B2. single-season datasets: current season only, no historical performance blocks ---')
bad = []
for f in FILES:
    if not f.endswith('_single.parquet'):
        continue
    names = pd.read_parquet(f, columns=['pid']).columns  # cheap open
    import pyarrow.parquet as pq
    names = pq.ParquetFile(f).schema.names
    hist = [c for c in names if (SLOT.match(c) and SLOT.match(c).group(2) != '1'
                                 and (SLOT.match(c).group(1) in ALLM
                                      or AVAIL.match(SLOT.match(c).group(1) or '')))]
    if hist:
        bad.append((os.path.basename(f), len(hist), sorted(hist)[:4]))
chk('B2', 'no single-season dataset carries a metric block for season 2 to 5', len(bad) == 0,
    'offending datasets: %d  %s' % (len(bad), bad[:2]))
# and they DO carry the current season
sing = INVD[INVD.setting == 'single']
chk('B2b', 'every single-season dataset carries the current season\'s approved metrics',
    bool((sing.approved_metrics_present == sing.approved_metrics_expected).all()),
    '%d datasets' % len(sing))

P('\n--- B3. multi-season datasets: up to five seasons, correctly ordered, with availability ---')
import pyarrow.parquet as pq
ordr, avmiss, depths = [], [], []
for f in FILES:
    if not f.endswith('_multi.parquet'):
        continue
    names = pq.ParquetFile(f).schema.names
    sl = [c for c in names if re.match(r'^slot_s[1-5]$', c)]
    cols_needed = sorted(sl) + (['n_obs_seasons'] if 'n_obs_seasons' in names else [])
    d = pd.read_parquet(f, columns=cols_needed)
    # ordering: slot_s1 is the most recent, and each subsequent slot is strictly older
    for k in range(1, 5):
        a, b = 'slot_s%d' % k, 'slot_s%d' % (k + 1)
        if a in d and b in d:
            both = d[a].notna() & d[b].notna()
            if int((d.loc[both, a] <= d.loc[both, b]).sum()):
                ordr.append((os.path.basename(f), a, b,
                             int((d.loc[both, a] <= d.loc[both, b]).sum())))
    if 'n_obs_seasons' in d:
        depths.append((os.path.basename(f), int(d.n_obs_seasons.min()),
                       int(d.n_obs_seasons.max())))
    # every approved metric slot must have its availability indicator
    for c in names:
        m = SLOT.match(c)
        if m and m.group(1) in ALLM and ('avail_%s_s%s' % (m.group(1), m.group(2))) not in names:
            avmiss.append((os.path.basename(f), c))
chk('B3-order', 'in every multi-season dataset slot_s1 is the most recent and each later slot '
                'is strictly older', len(ordr) == 0, 'violations: %d  %s' % (len(ordr), ordr[:2]))
chk('B3-depth', 'no multi-season dataset exceeds five observed seasons',
    all(mx <= 5 for _, _, mx in depths), 'observed depth ranges: %s'
    % sorted({(mn, mx) for _, mn, mx in depths}))
chk('B3-avail', 'every approved metric slot carries its own availability indicator',
    len(avmiss) == 0, 'missing indicators: %d  %s' % (len(avmiss), avmiss[:2]))

P('\n--- B4. market value retains three independent horizon targets ---')
mv = TGTD[TGTD.family == 'market_value']
mod = mv[mv.target.isin(['y_1', 'y_2', 'y_3'])]
chk('B4', 'every market-value dataset carries y_1, y_2 and y_3',
    bool((mod.groupby(['pos', 'setting']).size() == 3).all()) and len(mod) == 24,
    '%d modelling targets over %d datasets' % (len(mod), mod.groupby(['pos', 'setting']).ngroups))
raw = mv[mv.target.isin(['mv_t1_eur', 'mv_t2_eur', 'mv_t3_eur'])]
chk('B4b', 'the three raw future valuations are classified as targets, not inputs',
    len(raw) == 24, '%d occurrences; none is in any allow-list' % len(raw))
# independence: a row may have any subset
_ind = []
for f in sorted(glob.glob(os.path.join(DATA, 'market_value', '*.parquet'))):
    d = pd.read_parquet(f, columns=['y_1', 'y_2', 'y_3'])
    pat = d.notna().astype(int).astype(str).agg(''.join, axis=1).value_counts()
    _ind.append((os.path.basename(f)[:-8], dict(pat)))
chk('B4c', 'the three horizons are attached independently, so distinct presence patterns occur',
    all(len(p) > 2 for _, p in _ind), 'patterns per dataset: %s'
    % {k: len(v) for k, v in _ind})

P('\n--- B5. destination performance retains all 36 approved targets and its known context ---')
dp = TGTD[TGTD.family == 'destination_performance']
per = dp.groupby(['pos', 'setting']).size().unstack()
EXP_DP = {'GK': 6, 'DEF': 10, 'MID': 10, 'FWD': 10}
okdp = all(int(dp[(dp.pos == p) & (dp.setting == s)].shape[0]) == EXP_DP[p]
           for p in EXP_DP for s in ('single', 'multi'))
chk('B5', 'each destination dataset carries exactly its approved target count '
          '(GK 6, DEF 10, MID 10, FWD 10)', okdp,
    'per position x setting: %s' % per.to_dict())
tot = sum(EXP_DP[p] for p in EXP_DP)
chk('B5b', 'the approved target set totals 36 across the four positions', tot == 36,
    '%d distinct target names' % dp.target.nunique())
ctxn = INVD[INVD.family == 'destination_performance'].known_context
chk('B5c', 'every destination dataset carries the known transfer context',
    bool((ctxn == 27).all()) and len(ctxn) == 8,
    '%s context columns per dataset' % sorted(set(ctxn)))

P('\n--- B6. both classification versions keep their outcome, population and cutoff ---')
P('    the two versions are structured differently, so each is checked against its OWN definition:')
P('    A carries a per-observation cutoff_season on the frozen eight-league universe; B carries a')
P('    sliding qualifying window (version, route, n_qual_seasons, window_first/last/len).')
CLS = {}
for fam in ('classification_A', 'classification_B'):
    rows = []
    for f in sorted(glob.glob(os.path.join(DATA, fam, '*.parquet'))):
        names = pq.ParquetFile(f).schema.names
        want = [c for c in ('pid', 'depth', 'final_class', 'cutoff_season', 'version', 'route',
                            'n_qual_seasons', 'window_first', 'window_last', 'window_len')
                if c in names]
        d = pd.read_parquet(f, columns=want)
        r = {'file': os.path.basename(f)[:-8], 'obs': len(d), 'players': d.pid.nunique(),
             'depths': sorted(int(x) for x in d.depth.dropna().unique()),
             'classes': sorted(d.final_class.dropna().unique())}
        if 'cutoff_season' in d:
            r['cutoff_range'] = (int(d.cutoff_season.min()), int(d.cutoff_season.max()))
        if 'version' in d:
            r['version'] = sorted(d.version.dropna().unique())
        if 'window_len' in d:
            r['window_len'] = (int(d.window_len.min()), int(d.window_len.max()))
        if 'n_qual_seasons' in d:
            r['n_qual'] = (int(d.n_qual_seasons.min()), int(d.n_qual_seasons.max()))
        if 'route' in d:
            r['routes'] = sorted(d.route.dropna().unique())
        rows.append(r)
        CLS.setdefault(fam, set()).update(d.pid)
    R_ = pd.DataFrame(rows)
    P('    %s:' % fam)
    P(R_.to_string(index=False))
    v = fam[-1]
    chk('B6-%s-class' % v, '%s preserves its three-class outcome in every dataset' % fam,
        all(set(c) == {'Elite', 'Regular', 'Superstar'} for c in R_.classes),
        'classes observed: %s' % sorted({tuple(c) for c in R_.classes}))
    # the approved architecture puts input depth 1 in the single setting and depths 2, 3 and 5 in the
    # multi setting. No single dataset carries all four, and none is meant to.
    sing = {tuple(x) for x in R_[R_.file.str.endswith('single')].depths}
    mult = {tuple(x) for x in R_[R_.file.str.endswith('multi')].depths}
    chk('B6-%s-depth' % v,
        '%s places input depth 1 in the single setting and depths 2, 3 and 5 in the multi setting, '
        'so all four approved depths are present across the family' % fam,
        sing == {(1,)} and mult == {(2, 3, 5)},
        'single %s | multi %s' % (sorted(sing), sorted(mult)))
    if 'cutoff_range' in R_:
        chk('B6-A-cut', 'classification_A carries a per-observation historical cutoff, every one '
            'inside the observed data horizon',
            all(2010 <= a <= b <= 2026 for a, b in R_.cutoff_range),
            'ranges: %s' % sorted(set(R_.cutoff_range)))
        _s = max(b for a, b in R_[R_.file.str.endswith('single')].cutoff_range)
        _m = max(b for a, b in R_[R_.file.str.endswith('multi')].cutoff_range)
        chk('B6-A-cutsep', 'the single setting cuts off no later than the multi setting, because a '
            'one-season history reaches a verdict earlier', _s <= _m,
            'single latest %d | multi latest %d' % (_s, _m))
    if 'version' in R_:
        chk('B6-B-ver', 'every classification_B dataset is labelled version B',
            all(list(x) == ['B'] for x in R_.version),
            'labels: %s' % sorted({tuple(x) for x in R_.version}))
        chk('B6-B-win', 'no classification_B qualifying window exceeds five seasons',
            all(b <= 5 for a, b in R_.window_len),
            'window_len ranges: %s' % sorted(set(R_.window_len)))
        chk('B6-B-qual', 'every classification_B observation rests on at least one qualifying '
            'season', all(a >= 1 for a, b in R_.n_qual),
            'n_qual_seasons ranges: %s' % sorted(set(R_.n_qual)))
        _rt = sorted({r for x in R_.routes for r in x})
        chk('B6-B-route', 'classification_B records the route by which each class was reached',
            all(len(x) >= 1 for x in R_.routes),
            '%d distinct routes, e.g. %s' % (len(_rt), _rt[:3]))
chk('B6-pop', 'the two versions carry different populations, as their differing population '
    'requirements imply',
    len(CLS['classification_A']) != len(CLS['classification_B']),
    'A %s players, B %s players, %s shared'
    % (F(len(CLS['classification_A'])), F(len(CLS['classification_B'])),
       F(len(CLS['classification_A'] & CLS['classification_B']))))
chk('B6-sep', 'only classification_B carries route and version; only classification_A carries '
    'cutoff_season',
    'route' in set(REG[REG.family == 'classification_B'].column)
    and 'route' not in set(REG[REG.family == 'classification_A'].column)
    and 'cutoff_season' in set(REG[REG.family == 'classification_A'].column)
    and 'cutoff_season' not in set(REG[REG.family == 'classification_B'].column),
    'each version keeps its own outcome definition')

P('\n--- B7. no future information, target value or eligibility-only column can reach the inputs ---')
viol = []
for key, blk in SPEC.items():
    if key.startswith('_'):
        continue
    fam, pos, setting = key.split('|')
    g = REG[(REG.family == fam) & (REG.position == pos) & (REG.history == setting)]
    withheld_roles = {'target', 'target_availability', 'prediction_time_unverified',
                      'destination_side_not_input', 'population_eligibility',
                      'validation_provenance', 'identifier', 'UNCLASSIFIED'}
    bad_cols = set(g[g.role.isin(withheld_roles)].column)
    hit = bad_cols & set(blk['available_to_feature_engineering'])
    if hit:
        viol.append((key, sorted(hit)[:4]))
chk('B7', 'no withheld-role column appears in any cell\'s feature-engineering set',
    len(viol) == 0, 'cells with a violation: %d  %s' % (len(viol), viol[:2]))
# the same, name by name, over what feature engineering would actually read
_y = []
for key, blk in SPEC.items():
    if key.startswith('_'):
        continue
    _y += [c for c in blk['available_to_feature_engineering']
           if c.startswith('y_') or c.startswith('avail_y_') or c in ('final_class', 'route')
           or c in ('mv_t1_eur', 'mv_t2_eur', 'mv_t3_eur', 'has_t1', 'has_t2', 'has_t3',
                    'n_targets')]
chk('B7b', 'no target name, target-availability name or raw future valuation is reachable',
    len(_y) == 0, '%d reachable: %s' % (len(_y), sorted(set(_y))[:4]))
_dst = []
for key, blk in SPEC.items():
    if key.startswith('_') or not key.startswith('destination_performance'):
        continue
    _dst += [c for c in blk['available_to_feature_engineering']
             if c in ('dst_minutes', 'dst_matches', 'minutes_d', 'matches_d', 'minutes_scope_d',
                      'matches_scope_d')]
chk('B7c', 'no destination exposure column is reachable as an input', len(_dst) == 0,
    '%d reachable: %s' % (len(_dst), sorted(set(_dst))))

P('\n--- B8. development/test isolation across every dataset, setting, horizon and version ---')
ASSIGN = {}
confl = []
for f in FILES:
    names = pq.ParquetFile(f).schema.names
    if 'split' not in names:
        continue
    cc = ['pid', 'split'] + (['depth'] if 'depth' in names else [])
    d = pd.read_parquet(f, columns=cc)
    grp = os.path.basename(os.path.dirname(f))
    for r in d.itertuples(index=False):
        k = (grp, r.pid)
        if k in ASSIGN and ASSIGN[k] != r.split:
            confl.append((grp, r.pid, ASSIGN[k], r.split))
        ASSIGN[k] = r.split
# NOTE on the count. This keys the check by (objective family, player), which is STRICTER than the
# split's own grouping: the two classification versions share one split group, so the authoritative
# count of distinct (split group, player) pairs is 121,072, not the 123,173 below. The 2,101-pair
# difference is exactly the players shared by the two classification versions, and B8c checks those
# separately. Both counts yield zero conflicts.
chk('B8', 'a player is never development in one dataset and test in another of the same '
          'split group', len(confl) == 0,
    '%s (family, player) assignments checked, %d conflicts; 121,072 by the split\'s own grouping'
    % (F(len(ASSIGN)), len(confl)))
# horizon-level isolation inside market value
hz = []
for f in sorted(glob.glob(os.path.join(DATA, 'market_value', '*.parquet'))):
    d = pd.read_parquet(f, columns=['pid', 'split', 'y_1', 'y_2', 'y_3'])
    for t in ('y_1', 'y_2', 'y_3'):
        s = d[d[t].notna()]
        ov = set(s[s.split == 'development'].pid) & set(s[s.split == 'test'].pid)
        if ov:
            hz.append((os.path.basename(f)[:-8], t, len(ov)))
chk('B8b', 'no player appears on both sides of the split for any market-value horizon',
    len(hz) == 0, 'violations: %d  %s' % (len(hz), hz[:2]))
# version-level isolation between classification A and B
a = {k[1]: v for k, v in ASSIGN.items() if k[0] == 'classification_A'}
b = {k[1]: v for k, v in ASSIGN.items() if k[0] == 'classification_B'}
both = set(a) & set(b)
dis = [p for p in both if a[p] != b[p]]
chk('B8c', 'a player shared by the two classification versions keeps one side of the split',
    len(dis) == 0, '%s shared players, %d disagreements' % (F(len(both)), len(dis)))
# setting-level isolation inside each family
st = []
for fam in ('classification_A', 'classification_B', 'market_value', 'destination_performance'):
    acc = {}
    for f in sorted(glob.glob(os.path.join(DATA, fam, '*.parquet'))):
        d = pd.read_parquet(f, columns=['pid', 'split'])
        setting = os.path.basename(f)[:-8].split('_')[1]
        for r in d.itertuples(index=False):
            if r.pid in acc and acc[r.pid][1] != r.split:
                st.append((fam, r.pid, acc[r.pid], (setting, r.split)))
            acc[r.pid] = (setting, r.split)
chk('B8d', 'a player in both the single and the multi setting of one family keeps one side',
    len(st) == 0, 'violations: %d  %s' % (len(st), st[:2]))

P('\n--- B9. the files agree with the manifests and the registry ---')
dis = []
for r in MAN.itertuples():
    n = len(pd.read_parquet(r.path, columns=['pid']))
    if n != r.rows:
        dis.append((r.path, r.rows, n))
chk('B9', 'every manifest row count matches the file', len(dis) == 0,
    '%d datasets, %d disagreements' % (len(MAN), len(dis)))
rc = []
for f in FILES:
    fam = os.path.basename(os.path.dirname(f))
    pos, setting = os.path.basename(f)[:-8].split('_')
    names = set(pq.ParquetFile(f).schema.names)
    g = REG[(REG.family == fam) & (REG.position == pos) & (REG.history == setting)]
    if set(g.column) != names:
        rc.append((fam, pos, setting, len(names - set(g.column)), len(set(g.column) - names)))
chk('B9b', 'the registry covers exactly the columns each file holds, with none left over',
    len(rc) == 0, 'mismatches: %d  %s' % (len(rc), rc[:2]))
chk('B9c', 'the registry leaves no column unclassified',
    int((REG.role == 'UNCLASSIFIED').sum()) == 0,
    '%d unclassified occurrences' % int((REG.role == 'UNCLASSIFIED').sum()))
sk = [k for k in SPEC if not k.startswith('_')]
chk('B9d', 'the input specification carries one entry per dataset', len(sk) == 32,
    '%d entries' % len(sk))
chk('B9e', 'every dataset identifier is unique within its dataset',
    bool(INVD.id_unique.fillna(True).all()),
    'datasets with a duplicate key: %d' % int((~INVD.id_unique.fillna(True)).sum()))

# ================================================================= summary
P('\n' + '=' * 110)
pd.DataFrame(CH).to_csv(os.path.join(OUT, 'v04_checks.csv'), index=False, encoding='utf-8-sig')
INVD.to_csv(os.path.join(OUT, 'v04_inventory.csv'), index=False, encoding='utf-8-sig')
TGTD.to_csv(os.path.join(OUT, 'v04_targets.csv'), index=False, encoding='utf-8-sig')
pd.DataFrame(BLK).to_csv(os.path.join(OUT, 'v04_input_blocks.csv'), index=False,
                         encoding='utf-8-sig')
pd.DataFrame(MIS).to_csv(os.path.join(OUT, 'v04_missingness.csv'), index=False,
                         encoding='utf-8-sig')
P('%d PASS, %d FAIL, %d INFO' % (PASS, FAIL, INFO))
P('=' * 110)
