# -*- coding: utf-8 -*-
"""Summarise completed pilot runs against plan §13.3's twelve questions.

    python -X utf8 -I analyse_pilot.py --tags p1 p2 p3

Reads only what the runs wrote. Makes no API call, fits no model, and changes
nothing. Writes reports/pilot_findings_*.csv and prints the summary.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
import pandas as pd

from malmas_adapter import paths


#: the deepest season slot a column name can refer to
_SLOT_RE = __import__('re').compile(r'_s([1-5])(?![0-9])')

#: Persistence keeps at most this many per agent-round. It is
#: `config.long_memory_feature_num`, which `runner.py` passes to
#: `persist_top`; that function's own `top_k: int = 5` default is never used.
#: Simulating the chain at 4 reproduces 81/22/66 across the three pilot runs
#: exactly; at 5 it gives 97/22/78.
PERSIST_TOP_K = 4


def _depth_by_setting(all_c: pd.DataFrame) -> dict:
    """Deepest `_s{n}` column each candidate reads, split by cell setting.

    Depth has to be read from `columns_read`, and it has to be split by
    setting: a single-season cell has no slot columns at all, so its zeros are
    a property of the cell, not of the features.
    """
    out: dict = {}
    setting = (all_c['setting'] if 'setting' in all_c else
               all_c.get('cell', pd.Series(['?'] * len(all_c)))
               .astype(str).str.rsplit('/', n=1).str[-1])
    for s, read in zip(setting.fillna('?'),
                       all_c.get('columns_read',
                                 pd.Series([''] * len(all_c)))
                       .fillna('').astype(str)):
        slots = {int(m.group(1)) for m in _SLOT_RE.finditer(read)}
        out.setdefault(s, {})
        k = max(slots) if slots else 0
        out[s][k] = out[s].get(k, 0) + 1
    return out


def acceptance_chain(cands: list, events: list) -> dict:
    """The six populations the pilot kept being confused about.

    They are NOT interchangeable, and the gaps between them are the whole
    story of how 214 positive-gain candidates became 81 persisted features:

      generated  what the agent produced = evaluated + the cap's set-asides.
                 A code-rejected attempt never reaches a candidate record; it
                 appears only as a repair-loop retry in the API log.
      evaluated  reached the evaluator -- one candidates.jsonl row each.
      valid      passed the validity verdict (all-null and friends rejected).
      positive   mean gain across targets > 0. `gain` is the MEAN, not the max.
      persisted  survived the top-4-per-agent-round cut AND did not collide
                 with a name already in the working frame.
      distinct   by name, and separately by VALUES -- the only test that
                 settles duplication.
    """
    overflow = sum(len([x for x in (e.get('set_aside') or '').split(',') if x])
                   for e in events if e.get('event') == 'candidate_overflow')
    valid = [c for c in cands if not c.get('rejected')]
    positive = [c for c in valid
                if c.get('gain') is not None and c['gain'] > 0]
    persisted = [e for e in events if e.get('event') == 'persisted']
    # reproduce the cut, so the arithmetic is shown rather than asserted
    by_ar: dict = {}
    for c in positive:
        by_ar.setdefault(
            ((c.get('agent_scope') or '').split(':')[0], c.get('round')),
            []).append(c)
    taken, kept, cut_topk, cut_name = set(), 0, 0, 0
    for rnd in sorted({k[1] for k in by_ar}):
        for key in [k for k in by_ar if k[1] == rnd]:
            ranked = sorted(by_ar[key], key=lambda z: -z['gain'])
            cut_topk += max(0, len(ranked) - PERSIST_TOP_K)
            for c in ranked[:PERSIST_TOP_K]:
                if c['feature'] in taken:
                    cut_name += 1
                else:
                    taken.add(c['feature'])
                    kept += 1
    return {
        'generated': len(cands) + overflow,
        'set_aside_by_cap': overflow,
        'evaluated': len(cands),
        'valid': len(valid),
        'positive_gain': len(positive),
        'cut_by_top_k': cut_topk,
        'cut_by_name_collision': cut_name,
        'persisted_simulated': kept,
        'persisted_recorded': len(persisted),
        'distinct_names': len({c['feature'] for c in cands}),
    }


def authoritative_budget(run) -> dict:
    """Budget figures from the CALL LOG where it exceeds the manifest.

    The manifest's budget block is a snapshot, so a run interrupted between
    two writes under-reports. `p1` is the real case: its manifest says 49
    calls / $0.172544 while its own `logs/api_calls.jsonl` holds 53 calls /
    $0.192608 -- $0.020063 billed after the final snapshot. A pilot analysis
    that reads only the manifest therefore UNDERSTATES what the pilot cost,
    which is the one direction a cost finding must never err in.

    Same rule as `prepare_run_dir.spend_of`: the log is written per call, so
    it can only be ahead of the manifest, never behind. See defect 31.
    """
    bud = dict(((run['manifest'] or {}).get('llm') or {}).get('budget') or {})
    log = Path(run['dir']) / 'logs' / 'api_calls.jsonl'
    if not log.exists():
        return bud
    calls = 0
    spend = 0.0
    tin = tout = 0
    for line in log.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if 'input_tokens' not in rec:
            continue
        calls += 1
        spend += float(rec.get('cost_usd') or 0.0)
        tin += int(rec.get('input_tokens') or 0)
        tout += int(rec.get('output_tokens') or 0)
    # A tolerance, because the two records round differently: p1b's log sums
    # to $0.103571 against a manifest figure of $0.103569, and announcing a
    # $0.000002 discrepancy as if it were defect 31 would train the reader to
    # ignore the notice. Only a materially larger log is reported -- but the
    # LARGER figure is still the one used either way.
    m_calls = bud.get('calls') or 0
    m_spend = bud.get('spend_usd') or 0.0
    material = calls > m_calls or spend > m_spend + 0.0005
    if spend > m_spend or calls > m_calls:
        bud.update(calls=max(calls, bud.get('calls') or 0),
                   spend_usd=round(max(spend, bud.get('spend_usd') or 0.0), 6),
                   input_tokens=max(tin, bud.get('input_tokens') or 0),
                   output_tokens=max(tout, bud.get('output_tokens') or 0))
    if material:
        print(f'  [spend] {run["tag"]}/{run["cell"]}: the manifest says '
              f'{m_calls} calls / ${m_spend:.6f}, '
              f'its call log holds {calls} / ${spend:.6f}. Using the LOG '
              '(defect 31: the manifest snapshot is stale after an '
              'interruption).')
    return bud

def load_run(run_dir: Path) -> dict:
    out = {'dir': run_dir, 'cell': run_dir.name}
    mf = run_dir / 'manifest.json'
    out['manifest'] = json.loads(mf.read_text(encoding='utf-8')) if mf.exists() else None
    cf = run_dir / 'candidates.csv'
    out['candidates'] = (pd.read_csv(cf, encoding='utf-8-sig')
                         if cf.exists() else pd.DataFrame())
    cl = run_dir / 'logs' / 'api_calls.jsonl'
    out['calls'] = pd.DataFrame(
        [json.loads(l) for l in cl.read_text(encoding='utf-8').splitlines() if l.strip()]
    ) if cl.exists() else pd.DataFrame()
    el = run_dir / 'logs' / 'events.jsonl'
    out['events'] = pd.DataFrame(
        [json.loads(l) for l in el.read_text(encoding='utf-8').splitlines() if l.strip()]
    ) if el.exists() else pd.DataFrame()
    out['definitions'] = sorted((run_dir / 'definitions').glob('*.py'))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--tags', nargs='+', default=['p1', 'p2', 'p3'])
    args = ap.parse_args()

    runs = []
    for tag in args.tags:
        root = paths.RUNS_DIR / tag
        if not root.exists():
            print(f'  [skip] no run directory for tag {tag!r} ({root})')
            continue
        for d in sorted(root.iterdir()):
            # prepare_run_dir.py archives a failed-and-free run beside itself
            # as '<cell>__failed_<timestamp>'. It keeps its manifest, so
            # without this it would be loaded as a SECOND run of the same
            # cell and counted into the pilot's findings. Archives are
            # history, not results.
            if '__failed_' in d.name:
                print(f'  [archive] ignoring {tag}/{d.name}')
                continue
            if (d / 'manifest.json').exists() or (d / 'candidates.csv').exists():
                r = load_run(d)
                r['tag'] = tag
                runs.append(r)
    if not runs:
        print('No completed runs found. Run the pilot first.')
        return 1

    all_c = pd.concat(
        [r['candidates'].assign(_tag=r['tag'], _cell=r['cell'])
         for r in runs if len(r['candidates'])], ignore_index=True)
    all_calls = pd.concat(
        [r['calls'].assign(_tag=r['tag']) for r in runs if len(r['calls'])],
        ignore_index=True) if any(len(r['calls']) for r in runs) else pd.DataFrame()

    print('=' * 84)
    print('Q0  THE ACCEPTANCE CHAIN -- six populations, not one')
    print('=' * 84)
    print(f'  {"run":6s} {"gen":>5s} {"eval":>5s} {"valid":>6s} '
          f'{"gain>0":>7s} {"-top4":>6s} {"-name":>6s} {"persist":>8s} '
          f'{"rec":>5s} {"names":>6s}')
    for r in runs:
        cl = r['candidates'].to_dict('records')
        ev = r['events'].to_dict('records') if len(r['events']) else []
        a = acceptance_chain(cl, ev)
        flag = '' if a['persisted_simulated'] == a['persisted_recorded']             else '  <-- CHAIN DOES NOT REPRODUCE'
        print(f'  {r["tag"]:6s} {a["generated"]:5d} {a["evaluated"]:5d} '
              f'{a["valid"]:6d} {a["positive_gain"]:7d} '
              f'{a["cut_by_top_k"]:6d} {a["cut_by_name_collision"]:6d} '
              f'{a["persisted_simulated"]:8d} {a["persisted_recorded"]:5d} '
              f'{a["distinct_names"]:6d}{flag}')
    print()
    print('  gen = evaluated + the cap set-asides; a code-rejected attempt '
          'never becomes a candidate')
    print('  record, so it shows only as a repair-loop retry in the API log.')
    print(f'  -top4 = cut by the per-agent-round persistence limit '
          f'(long_memory_feature_num={PERSIST_TOP_K}).')
    print('  -name = silently skipped because the NAME was already in the '
          'working frame.')
    print('  persist vs rec = the chain simulated from the records, against '
          'what the run recorded.')
    print()
    print('  A persisted feature is NOT the same thing as a distinct one: '
          'duplication is settled')
    print('  by VALUES, in feature_provenance.csv, not by name or '
          'description.')

    print()
    print('=' * 84)
    print('Q0b  P1: ORIGINALLY PERSISTED versus SUBSEQUENTLY RECOVERED')
    print('=' * 84)
    for r in runs:
        rec_dir = Path(r['dir']) / 'recovered'
        if not rec_dir.is_dir():
            continue
        ev = r['events'].to_dict('records') if len(r['events']) else []
        n_persisted = len([e for e in ev if e.get('event') == 'persisted'])
        rep = rec_dir / 'recovery_report.json'
        info = json.loads(rep.read_text(encoding='utf-8'))             if rep.exists() else {}
        print(f'  {r["tag"]}: the run FAILED at parquet export, so it wrote no '
              'accepted-features file.')
        print(f'    originally persisted, per the live persistence log : '
              f'{n_persisted}')
        print(f'    recovered offline from definitions + records        : '
              f'{info.get("recovered_columns", "?")}'
              f'  (blocked by a name collision: '
              f'{info.get("blocked_by_name_collision", "?")})')
        print(f'    distinct name/formula pairs seen across the run     : '
              f'{info.get("distinct_name_formula_pairs", "?")}'
              f'   definitions replayed: '
              f'{info.get("definitions_executed", "?")} '
              f'(failed {info.get("definitions_failed", "?")})')
        miss = info.get('missing_persisted') or []
        print(f'    persisted features NOT recoverable                 : '
              f'{len(miss)}'
              + (f'  {miss[:4]}' if miss else '  -- every one reproduced'))
        print('    These are different claims. The persistence log is what '
              'the run DID; the recovered')
        print('    frame is what could be rebuilt from saved formulas '
              'afterwards. A feature present in')
        print('    the first and absent from the second is a recovery '
              'limitation, not a pilot result.')

    print()
    print('=' * 84)
    print('Q10 / Q9  ACTUAL CONSUMPTION, COST AND TIME')
    print('=' * 84)
    rows = []
    for r in runs:
        m = r['manifest'] or {}
        llm = m.get('llm', {})
        bud = authoritative_budget(r)        # NOT llm['budget'] -- defect 31
        rows.append(dict(
            tag=r['tag'], cell=m.get('cell', r['cell']),
            status=m.get('status', 'complete'),
            wall_s=round(m.get('wall_clock_s', float('nan')), 1),
            calls=bud.get('calls'), input_tokens=bud.get('input_tokens'),
            output_tokens=bud.get('output_tokens'),
            spend_usd=bud.get('spend_usd'),
            candidates=len(r['candidates']),
            accepted=int(r['candidates'].get(
                'rejected', pd.Series(dtype=bool)).eq(False).sum())
            if 'rejected' in r['candidates'] else None,
            definitions=len(r['definitions'])))
    cons = pd.DataFrame(rows)
    print(cons.to_string(index=False))
    failed = cons[cons.status != 'complete']
    if len(failed):
        print()
        print(f'  !! {len(failed)} run(s) did NOT complete: '
              f'{", ".join(failed.tag)} -- their records are PARTIAL.')
    if cons.spend_usd.notna().any():
        print(f'\n  TOTAL SPEND: ${cons.spend_usd.sum():.4f}   '
              f'TOTAL CALLS: {int(cons.calls.sum())}   '
              f'TOTAL WALL: {cons.wall_s.sum()/3600:.2f} h')

    # ---- revised projections, recomputed from THIS run -------------------
    print()
    print('=' * 84)
    print('PROJECTION TO THE 32 PRODUCTION RUNS, FROM THIS PILOT')
    print('=' * 84)
    print('  The pre-pilot projection ($0.00096/call, $2.33 for 32 runs) was')
    print('  built from input-token arithmetic and did NOT account for')
    print('  thinking tokens, which bill as output. Run 1 measured 78% of')
    print('  output tokens as thinking. These figures replace it.')
    print()
    tot_calls = int(cons.calls.sum()) if cons.calls.notna().any() else 0
    tot_spend = float(cons.spend_usd.sum()) if cons.spend_usd.notna().any() else 0.0
    tot_wall = float(cons.wall_s.sum())
    complete = cons[cons.status == 'complete']
    if tot_calls and tot_spend:
        per_call = tot_spend / tot_calls
        print(f'  measured cost per call        : ${per_call:.5f}')
        print(f'  measured wall clock per call  : {tot_wall / tot_calls:.1f} s')
        PROD_CALLS = 2432          # 32 runs x 4 rounds x 6 agents + summaries
        print(f'  32 production runs, {PROD_CALLS} calls : '
              f'${PROD_CALLS * per_call:.2f}')
        if len(complete) < len(cons):
            print('  !! at least one run is PARTIAL, so the per-call rate is')
            print('     an estimate from an interrupted sample.')
        # r['calls'] is a DataFrame; iterate records, not column names
        recs = [c for r in runs
                for c in (r['calls'].to_dict('records')
                          if len(r['calls']) else [])]
        trunc = sum(1 for c in recs if c.get('stop_reason') == 'max_tokens')
        n_ok = sum(1 for c in recs if pd.notna(c.get('output_tokens')))
        empty = sum(1 for c in recs if pd.notna(c.get('output_tokens'))
                    and not c.get('response_chars'))
        if n_ok:
            print()
            print(f'  truncated at max_tokens       : {trunc} of {n_ok} '
                  f'({trunc / n_ok:.0%})   [run 1: 42%]')
            print(f'  returned no text at all       : {empty} of {n_ok} '
                  f'({empty / n_ok:.0%})   [run 1: 15%]')
            if trunc:
                # The advice that used to stand here -- "the thinking effort
                # is the next lever" -- was REFUTED before v3.2 shipped, and
                # effort is already 'low'. localpattern's last call in run 2
                # emitted ~16,079 tokens of TEXT and was still incomplete, so
                # no reduction in thinking would have fitted it.
                print("  !! STILL TRUNCATING -- the central finding if so.")
                print('     effort is already low and')
                print('     lowering it further cannot help: the overrun in')
                print('     run 2 was TEXT, not thinking. The per-field')
                print('     mandate has been removed from all three agents,')
                print('     so a remaining truncation means the cause is NOT')
                print('     (only) that mandate. Read the offending responses')
                print('     in exchanges.jsonl before changing anything, and')
                print('     note each truncation is now billed ONCE -- the')
                print('     identical retry is refused for free.')
            if empty:
                print('  !! EMPTY RESPONSES. Distinct from truncation: the')
                print('     budget was spent before any text was emitted.')

    # ---- plan 10.4, what the split actually did --------------------------
    print()
    print('=' * 84)
    print('Q7b / 10.4  POPULATION-DEPENDENT FEATURES AND THE FIT/APPLY SPLIT')
    print('=' * 84)
    for r in runs:
        pop = (r['manifest'] or {}).get('population')
        if not pop:
            print(f'  {r["tag"]}: no population block (run predates 10.4)')
            continue
        print(f'  {r["tag"]}: {pop["population_dependent"]} of '
              f'{pop["candidates_executed"]} candidates depend on other rows '
              f'(share {pop["share"]}), {pop["refits_performed"]} per-fold '
              f'refits')
        if pop.get('primitives_replayed'):
            print(f'      replayed : {pop["primitives_replayed"]}')
        if pop.get('primitives_uncovered'):
            print(f'      !! UNCOVERED (scored the upstream way, carries '
                  f'in-fold optimism): {pop["primitives_uncovered"]}')
            print('      10.4 says to extend the covered set once, with the '
                  'measurement that justified it. This is that measurement.')

    print()
    print('=' * 84)
    print('Q8  YIELD AND ACCEPTANCE, BY AGENT AND BY ROUND')
    print('=' * 84)
    if 'agent_scope' in all_c:
        all_c['agent'] = all_c.agent_scope.astype(str).str.split(':').str[0]
        by_agent = all_c.groupby('agent').agg(
            candidates=('feature', 'size'),
            accepted=('rejected', lambda s: int((~s.astype(bool)).sum())),
            mean_gain=('gain', 'mean'), best_gain=('gain', 'max'),
            distinct_transforms=('transform', 'nunique')).reset_index()
        by_agent['acceptance'] = (by_agent.accepted / by_agent.candidates).round(3)
        print(by_agent.to_string(index=False))
        by_round = all_c.groupby('round').agg(
            candidates=('feature', 'size'),
            accepted=('rejected', lambda s: int((~s.astype(bool)).sum())),
            mean_gain=('gain', 'mean'), best_gain=('gain', 'max')).reset_index()
        by_round['acceptance'] = (by_round.accepted / by_round.candidates).round(3)
        print()
        print(by_round.to_string(index=False))
        by_agent.to_csv(paths.REPORTS_DIR / 'pilot_findings_by_agent.csv',
                        index=False, encoding='utf-8-sig')

    print()
    print('=' * 84)
    print('Q2  DO AGENTS REFERENCE ONLY REAL, PERMITTED COLUMNS?')
    print('=' * 84)
    if 'columns_read' in all_c:
        read = all_c.columns_read.fillna('').astype(str)
        n_cols = read.apply(lambda s: len([c for c in s.split(',') if c]))
        print(f'  candidates                      : {len(all_c)}')
        print(f'  mean distinct columns read      : {n_cols.mean():.2f} '
              f'(median {n_cols.median():.0f}, max {n_cols.max():.0f})')
        print(f'  boundary violations recorded    : '
              f"{int(all_c.get('rejected_reason', pd.Series(dtype=str)).astype(str).str.contains('boundary').sum())}"
              '   (a non-zero count here is the guard working, not a leak)')
        if 'avail' in read.str.cat(sep=','):
            n_avail = read.str.contains('avail_').sum()
            print(f'  candidates consulting avail_*   : {n_avail} '
                  f'({n_avail/len(all_c):.1%})  -- the slot contract in use')

    print()
    print('=' * 84)
    print('Q3 / Q7b  HISTORICAL DEPTH AND CROSS-ROW DEPENDENCE')
    print('=' * 84)
    # `min_slots_required` answers "may this candidate run for a player with
    # one observed season?". `infer_min_slots_required` returns 1 whenever the
    # code calls any of mean/sum/max/min/std/median/count or any NaN helper --
    # which nearly every feature does for some purpose -- so a flat 1 across
    # every candidate is the GATE passing, not a measurement of depth. Reading
    # it as depth produced the claim that all 658 candidates needed one
    # season. Depth is measured from the slots the code actually READS.
    if 'min_slots_required' in all_c:
        print('  min_slots_required (the M8 GATE, not a depth measure):')
        print('   ', dict(all_c.min_slots_required.value_counts().sort_index()))
        print('    1 = "runs for a player with one observed season". A flat 1 '
              'is the gate passing.')
    print()
    print('  HISTORICAL DEPTH ACTUALLY USED (deepest _s{n} column read):')
    depth = _depth_by_setting(all_c)
    for setting, dist in sorted(depth.items()):
        n = sum(dist.values())
        deep = sum(v for k, v in dist.items() if k >= 2)
        if setting == 'single':
            print(f'    {setting:7s} {n:4d} candidates -- a single-season cell '
                  'has NO _s{n} slots, so depth 0 is correct, not a finding')
        else:
            print(f'    {setting:7s} {n:4d} candidates, deepest slot read '
                  f'{dict(sorted(dist.items()))}, '
                  f'{deep} ({deep/n:.1%}) read slot 2 or deeper')
    print('    Pooling single- and multi-season cells here is what made the '
          'depth look uniform.')
    if 'cross_row_primitives' in all_c:
        cr = all_c.cross_row_primitives.fillna('').astype(str)
        n_cr = int((cr != '').sum())
        print()
        print(f'  candidates computing a cross-row statistic: {n_cr} / '
              f'{len(all_c)} ({n_cr/len(all_c):.1%})')
        if n_cr:
            prim = (cr[cr != ''].str.split(',').explode().str.strip()
                    .value_counts())
            print('  by primitive:')
            print(prim.to_string())
        print()
        print('  >> THIS IS THE MEASUREMENT THAT DECIDES PLAN §10.4. '
              f'{"Negligible -> do not build it." if n_cr == 0 else "Non-zero -> report which primitives, then decide."}')

    print()
    print('=' * 84)
    print('Q4  MULTI-TARGET BEHAVIOUR — does the aggregate collapse onto one target?')
    print('=' * 84)
    gcols = [c for c in all_c.columns if c.startswith('gain::')]
    if len(gcols) > 1:
        for r in runs:
            c = r['candidates']
            g = [x for x in c.columns if x.startswith('gain::')]
            if len(g) < 2 or not len(c):
                continue
            G = c[g].astype(float)
            print(f'  {r["cell"]}  ({len(g)} targets, {len(c)} candidates)')
            print('    per-target mean gain :',
                  '  '.join(f'{x.split("::")[1]}={G[x].mean():+.4f}' for x in g))
            rho = G.corr(method='spearman')
            iu = np.triu_indices(len(g), 1)
            print(f'    pairwise Spearman    : median {np.median(rho.values[iu]):+.3f}, '
                  f'min {rho.values[iu].min():+.3f}, max {rho.values[iu].max():+.3f}')
            dom = G.abs().idxmax(axis=1).value_counts(normalize=True)
            print(f'    largest |gain| driven by a single target: '
                  f'{dom.iloc[0]:.1%} by {dom.index[0]}')
            agree = (np.sign(G).nunique(axis=1) == 1).mean()
            print(f'    all targets agree in sign: {agree:.1%}')

    print()
    print('=' * 84)
    print('Q5  THE TWO REGRESSION GAIN FORMS')
    print('=' * 84)
    sd = [c for c in all_c.columns if c.startswith('sd_normalised::')]
    if sd:
        for s in sd:
            rel = 'gain::' + s.split('::', 1)[1]
            if rel in all_c:
                d = all_c[[rel, s]].astype(float).dropna()
                if len(d) > 2:
                    print(f'  {s.split("::")[1]:28s} Spearman '
                          f'{d[rel].corr(d[s], method="spearman"):+.4f}  (n={len(d)})')
    if 'degenerate_baseline' in all_c:
        n_eps = int(all_c.degenerate_baseline.fillna('').astype(str).ne('').sum())
        print(f'  epsilon-guard firings: {n_eps}')

    print()
    print('=' * 84)
    print('Q6  AGENT DIVERSITY, AND THE SEEDED-NOISE CONTRAST (§13.3.1)')
    print('=' * 84)
    if 'base_columns' in all_c and 'agent' in all_c:
        for a, grp in all_c.groupby('agent'):
            cols = set()
            for s in grp.base_columns.fillna('').astype(str):
                cols |= {c.strip() for c in s.split(',') if c.strip()}
            print(f'  {a:22s} {len(grp):3d} candidates, {len(cols):3d} distinct '
                  f'base columns, transforms: '
                  f'{", ".join(sorted(set(grp["transform"].dropna().astype(str)))[:6])}')
    if 'gain' in all_c:
        pos = (all_c.gain.astype(float) > 0).mean()
        print()
        print(f'  share with gain > 0: {pos:.1%}.  '
              'Offline, PURE NOISE scored +0.029 on the 553-row cell and would '
              'have been accepted,')
        print('  so read this against that baseline, not as a quality measure '
              '(plan §13.3.1).')

    print()
    print('=' * 84)
    print('Q1 / Q11  INTEGRITY AND TERMINATION, FROM THE RUNS THEMSELVES')
    print('=' * 84)
    for r in runs:
        m = r['manifest'] or {}
        a = m.get('startup_assertions', {})
        ab = (r['events'].event == 'agent_round_abandoned').sum() \
            if len(r['events']) and 'event' in r['events'] else 0
        retro = m.get('candidates', {}).get('reads_retrospective_input', 'n/a')
        print(f'  {r["tag"]:4s} {m.get("cell", r["cell"]):34s} '
              f'assertions {a.get("n_checks", "?")}/{a.get("n_failed", "?")} failed, '
              f'agent-rounds abandoned {ab}, '
              f'candidates reading club_tier* {retro}')

    if len(all_c):
        all_c.to_csv(paths.REPORTS_DIR / 'pilot_findings_candidates.csv',
                     index=False, encoding='utf-8-sig')
    if len(all_calls):
        all_calls.to_csv(paths.REPORTS_DIR / 'pilot_findings_calls.csv',
                         index=False, encoding='utf-8-sig')
    cons.to_csv(paths.REPORTS_DIR / 'pilot_findings_consumption.csv',
                index=False, encoding='utf-8-sig')
    print()
    print(f'  written to {paths.REPORTS_DIR}')
    print()
    print('  NOT DONE HERE, and deliberately: professional meaningfulness is a '
          'reading of the')
    print('  actual feature definitions in definitions/, not a statistic. '
          'That is the one')
    print('  pilot question no script can answer.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
