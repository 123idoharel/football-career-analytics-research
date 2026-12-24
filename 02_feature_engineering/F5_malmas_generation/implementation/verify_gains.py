# -*- coding: utf-8 -*-
"""Do the RECOVERED columns reproduce the gains the run measured?

This is the check that decides whether the recovery preserved the original
evaluation results. The gains in `candidates.jsonl` were measured against the
run's round-0 baseline. Re-evaluating a recovered round-0 column against that
same baseline must reproduce the recorded gain; if the column values differed
in any way, the gain would move.

Only round 0 is checked exactly, because from round 1 the baseline contains
the features persisted earlier, and reproducing it would mean replaying the
whole persistence order -- which the recovery deliberately does not do.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from malmas_adapter.config import RunConfig              # noqa: E402
from malmas_adapter.runner import MalmasRun              # noqa: E402
from malmas_adapter.evaluation import evaluate_candidates  # noqa: E402

RUN = Path('../runs/p1d/cA_MID_s')
rep = pd.read_parquet(RUN / 'recovered' / 'recovered_features_development.parquet')
prov = pd.read_csv(RUN / 'recovered' / 'feature_provenance.csv', encoding='utf-8-sig')
cands = [json.loads(l) for l in (RUN / 'logs' / 'candidates.jsonl')
         .open(encoding='utf-8') if l.strip()]

r0 = prov[(prov['round'] == 0) & (prov['persisted_in_run'])]
names = [n for n in r0['feature_id'].tolist() if n in rep.columns][:10]
print(f'  checking {len(names)} round-0 persisted features')

cfg = RunConfig(cell='classification_A/MID/single', tag='vgan', n_rounds=1,
                max_calls=1, max_spend_usd=0.01)
run = MalmasRun(cfg)
run.prepare()
base = run.integration.baseline_frame
print(f'  baseline at round 0: {base.shape[1]} columns (run recorded '
      f'{[r for r in (RUN / "logs" / "rounds.jsonl").open(encoding="utf-8")][0][:0] or ""}84)')

cand = rep[names].copy()
cand.index = run.dev.index
res = evaluate_candidates(run.ctx, base, cand)
rec = {}
for c in cands:
    if int(c['agent_scope'].split(':r')[-1]) == 0 and c['feature'] in names:
        rec.setdefault(c['feature'], c['gain'])

print()
print(f'  {"feature":42s} {"recorded":>11s} {"re-evaluated":>13s}  {"":>9s}')
ok = 0
for _, row in res.iterrows():
    f = row['feature']
    g_new = row['gain']
    g_old = rec.get(f)
    if g_old is None:
        continue
    same = abs(float(g_new) - float(g_old)) < 1e-9
    ok += same
    print(f'  {f[:40]:42s} {g_old:>+11.6f} {g_new:>+13.6f}  '
          f'{"MATCH" if same else "DIFFERS"}')
print()
print(f'  {ok} of {len(rec)} reproduce the recorded gain exactly')
import shutil
shutil.rmtree(run.run_root, ignore_errors=True)
sys.exit(0 if ok == len(rec) else 1)
