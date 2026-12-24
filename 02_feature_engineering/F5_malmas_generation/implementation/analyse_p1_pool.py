# -*- coding: utf-8 -*-
"""What did P1's 373 candidates actually contain?

Materialises every distinct candidate from the saved definitions and asks how
much genuinely new information the pool carries, so the question "is this
volume justified?" can be answered with numbers rather than impressions.
"""
import ast, json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from malmas_adapter.cells import Cell
from malmas_adapter import sandbox

RUN = Path('../runs/p1d/cA_MID_s')
dev = Cell.load_spec('classification_A/MID/single').development()
cands = [json.loads(l) for l in (RUN / 'logs' / 'candidates.jsonl')
         .open(encoding='utf-8') if l.strip()]
for x in cands:
    sc = x.get('agent_scope') or ''
    x['_ag'], x['_r'] = sc.split(':')[0], int(sc.split(':r')[-1])

# ---- materialise every column each agent-round produced
cols, owner = {}, {}
for f in sorted((RUN / 'definitions').glob('*.py')):
    m = re.match(r'r(\d+)_([a-z]+)_', f.name)
    rnd, agent = int(m.group(1)), m.group(2)
    src = f.read_text(encoding='utf-8')
    env = sandbox.build_restricted_namespace()
    try:
        entry = sandbox.select_entry_point(ast.parse(src))
        exec(compile(src, f.name, 'exec'), env, env)
        for k, v in dict(env[entry](dev)).items():
            key = (agent, rnd, k)
            s = pd.Series(v, index=dev.index)
            if s.dtype == object:
                s = pd.Series(pd.factorize(s)[0], index=dev.index).astype(float)
            cols[key] = pd.to_numeric(s, errors='coerce').astype(float)
            owner[key] = (agent, rnd)
    except Exception as exc:
        print(f'  FAILED {f.name}: {exc}')

print(f'  materialised {len(cols)} agent-round columns')
M = pd.DataFrame({f'{a}|{r}|{n}': s for (a, r, n), s in cols.items()})
M = M.loc[:, M.nunique(dropna=True) > 1]          # drop degenerate
print(f'  of which non-degenerate: {M.shape[1]}')

# ---- professional family, from the name and the recorded logic
FAM = [
    ('normalisation / relative-to-peer',
     r'z_within|zscore|pct_rank|percentile|rank_within|_vs_|gap_within|_z$|_z_'),
    ('rate / per-90 / per-appearance', r'per_90|per_appearance|per_match|_rate$|_per_'),
    ('share / proportion of a total', r'_share|_pct$|_pct_|proportion|_ratio$|ratio_'),
    ('economic / market value', r'market_value|log_mv|mv_|value_per|wage|salary'),
    ('age / career stage', r'age|career_stage|peak|years_from'),
    ('temporal / trend / consistency', r'trend|delta|change|slope|consistency|volatil|prev|season|_cv$'),
    ('availability / injury / minutes', r'injur|avail|minutes|appearance|days_'),
    ('efficiency / over-performance residual', r'residual|overperform|minus_x|_vs_expected|conversion'),
    ('interaction / composite', r'_x_|interaction|composite|index$|product'),
]
def family(name, logic):
    blob = f'{name} {logic or ""}'.lower()
    for lab, pat in FAM:
        if re.search(pat, blob):
            return lab
    return 'other / direct construction'

import collections
fam = collections.Counter()
for x in cands:
    fam[family(x['feature'], x.get('logic'))] += 1
print()
print('  CANDIDATES BY PROFESSIONAL FAMILY')
for lab, n in fam.most_common():
    print(f'    {lab:40s} {n:>4d}  {100*n/len(cands):>5.1f}%')

# ---- near-duplicate structure across the WHOLE pool
print()
print('  NEAR-DUPLICATE STRUCTURE (|corr| on the development population)')
C = M.corr().abs().to_numpy()
np.fill_diagonal(C, 0.0)
names = list(M.columns)
for thr in (0.999, 0.99, 0.95, 0.90):
    # greedy clustering: a feature is "new" if it correlates <= thr with every
    # feature already accepted
    keep, kept_idx = [], []
    for i in range(len(names)):
        if not kept_idx or C[i, kept_idx].max() <= thr:
            keep.append(names[i]); kept_idx.append(i)
    print(f'    at |corr| > {thr:<6}: {len(keep):>4} of {len(names)} carry '
          f'information not already present ({100*len(keep)/len(names):.0f}%)')

# ---- what a 10-per-agent-per-round cap would have retained
print()
print('  A CAP OF 10 PER AGENT PER ROUND, applied to P1 as it ran')
tab = collections.Counter((x['_ag'], x['_r']) for x in cands)
capped = sum(min(v, 10) for v in tab.values())
print(f'    candidates: {len(cands)} -> {capped}  ({100*capped/len(cands):.0f}%)')
cap3 = sum(min(v, 10) for (a, r), v in tab.items() if r < 3)
print(f'    with 3 rounds instead of 4: {cap3}')
# which families would be lost if each agent kept only its 10 best by gain
best = collections.defaultdict(list)
for x in cands:
    best[(x['_ag'], x['_r'])].append(x)
kept = []
for k, group in best.items():
    group.sort(key=lambda z: -(z.get('gain') or -9))
    kept.extend(group[:10])
fam_k = collections.Counter(family(x['feature'], x.get('logic')) for x in kept)
print()
print('    family coverage under the cap (top 10 by gain per agent-round):')
for lab, n in fam.most_common():
    k = fam_k.get(lab, 0)
    print(f'      {lab:40s} {n:>4d} -> {k:>3d}  '
          f'{"KEPT" if k else "*** LOST ***"}')
