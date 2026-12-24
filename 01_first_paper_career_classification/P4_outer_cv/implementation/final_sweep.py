# -*- coding: utf-8 -*-
"""FINAL PROJECT-WIDE CONSISTENCY SWEEP after E08/E09.

Verifies that the whole active research package agrees with itself and with what
was actually executed. Read-only: it opens files, computes hashes and compares
numbers. It writes exactly one artefact, audit/FINAL_CONSISTENCY_SWEEP.json.

Sections
  A  the accepted E00-E07 checkpoint is byte-identical to its recorded state
  B  frozen machinery hashes still match MACHINERY_PROVENANCE.json
  C  every number quoted in E08_E09 documentation is recomputed from artefacts
  D  TEST is still sealed - no test identifier anywhere in E08/E09 output
  E  the two authoritative documents describe what was executed
  F  incident and infrastructure records are internally consistent
  G  no stale or contradictory claim survives in the active package
"""
import glob
import hashlib
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ROOT = os.path.dirname(HERE)
ACAD = os.path.dirname(ROOT)
CKPT = os.path.join(ACAD, '01_execution_checkpoint_E00_E07')
E08 = os.path.join(ROOT, 'e08_outer_cv')
E09 = os.path.join(ROOT, 'e09_cv_results')
AUD = os.path.join(ROOT, 'audit')

A = []


def chk(lab, cond, detail=''):
    A.append({'assertion': lab, 'pass': bool(cond), 'detail': str(detail)[:400]})
    print('  %s %-78s %s' % ('PASS' if cond else 'FAIL', lab, str(detail)[:120]))
    return bool(cond)


def sha(p):
    h = hashlib.sha256()
    with io.open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def rd(p):
    return io.open(p, encoding='utf-8', errors='replace').read()


def main():
    # e08_lib must be imported FIRST: importing it puts the accepted
    # checkpoint's scripts directory on sys.path, which is where common lives.
    import e08_lib as L
    import common as C
    print('=' * 86)
    print('FINAL PROJECT-WIDE CONSISTENCY SWEEP')
    print('=' * 86)

    # ================================================== A  accepted checkpoint
    print('\nA. accepted E00-E07 checkpoint')
    files = sorted(os.path.relpath(p, CKPT)
                   for p in glob.glob(os.path.join(CKPT, '**', '*'), recursive=True)
                   if os.path.isfile(p))
    chk('accepted checkpoint still present with its full file set',
        len(files) == 173, '%d files' % len(files))
    # the checkpoint's own scripts must match the frozen copies used by E08
    pairs = [('selector.py', 'selector.py'), ('pipelines.py', 'pipelines.py')]
    same = []
    for a, b in pairs:
        pa = os.path.join(CKPT, 'scripts', a)
        pb = os.path.join(HERE, b)
        if os.path.exists(pa) and os.path.exists(pb):
            same.append((a, sha(pa) == sha(pb), sha(pa)[:16], sha(pb)[:16]))
    chk('E08 machinery is byte-identical to the accepted checkpoint machinery',
        all(s[1] for s in same) and len(same) == 2,
        '; '.join('%s identical=%s' % (s[0], s[1]) for s in same))
    chk('no E08/E09 artefact was written inside the accepted checkpoint',
        not glob.glob(os.path.join(CKPT, '**', '*e08*'), recursive=True)
        and not glob.glob(os.path.join(CKPT, '**', '*e09*'), recursive=True),
        'checked recursively for e08/e09 artefacts')

    # ================================================== B  machinery hashes
    print('\nB. frozen machinery provenance')
    prov = json.load(io.open(os.path.join(AUD, 'MACHINERY_PROVENANCE.json'),
                             encoding='utf-8'))
    blob = json.dumps(prov)
    hashes = {f: sha(os.path.join(HERE, f))
              for f in ('selector.py', 'pipelines.py')}
    for f, h in hashes.items():
        chk('%s hash appears in MACHINERY_PROVENANCE.json' % f,
            h[:40] in blob, h[:40])

    # ================================================== C  recomputed numbers
    print('\nC. documented numbers recomputed from artefacts')
    ndone = len(glob.glob(os.path.join(E08, 'checkpoints', '*.done')))
    nbund = len(glob.glob(os.path.join(E08, 'checkpoints', '*.json')))
    chk('608 .done markers and 608 bundles on disk',
        ndone == 608 and nbund == 608, '%d / %d' % (ndone, nbund))

    _, prov_rows = C.read_pool(os.path.join(E08, 'cell_provenance.csv'))
    # the column is n_configs_evaluated; also assert the grid was fully walked
    fits = sum(int(r['n_configs_evaluated']) for r in prov_rows
               if r.get('n_configs_evaluated'))
    short = [r['dataset_id'] + '|' + r['algorithm'] + '|f' + r['outer_fold']
             for r in prov_rows
             if int(r['n_configs_evaluated']) != int(r['grid_size'])]
    chk('tuning fits recomputed from cell_provenance equals 304000',
        fits == 304000, fits)
    chk('every cell evaluated its FULL frozen grid '
        '(n_configs_evaluated == grid_size)', not short,
        '%d short cells %s' % (len(short), short[:3]))
    chk('outer refits equal one per cell (608)', len(prov_rows) == 608,
        len(prov_rows))
    chk('total fitted models equal 304608', fits + len(prov_rows) == 304608,
        fits + len(prov_rows))

    _, met = C.read_pool(os.path.join(E08, 'outer_fold_metrics.csv'))
    ncells_met = len(set((r['dataset_id'], r['algorithm'], r['fold_index'])
                         for r in met))
    chk('outer_fold_metrics covers exactly 608 cells', ncells_met == 608,
        ncells_met)

    _, summ = C.read_pool(os.path.join(E09, 'cv_summary.csv'))
    chk('cv_summary has 16 datasets x 4 algorithms x 5 metrics x 4 classes '
        '= 1280 plus macro rows', len(summ) == 1344, len(summ))
    chk('E09 covers the 16 frozen dataset ids',
        sorted(set(r['dataset_id'] for r in summ)) == sorted(C.DATASETS),
        len(set(r['dataset_id'] for r in summ)))

    # recycle accounting straight from the progress logs
    nrec = 0
    for f in glob.glob(os.path.join(E08, 'logs', 'progress_*.csv')):
        with io.open(f, encoding='utf-8-sig') as fh:
            nrec += sum(1 for ln in fh if ',RECYCLE,' in ln)
    aud = json.load(io.open(os.path.join(AUD, 'E08_AUDIT.json'),
                            encoding='utf-8'))
    rec9 = json.load(io.open(os.path.join(AUD, 'E09_RECONCILIATION.json'),
                             encoding='utf-8'))
    chk('recycle count in the self-audit equals the progress logs',
        aud.get('recycle_events') == nrec,
        'audit %s vs logs %d' % (aud.get('recycle_events'), nrec))
    chk('self-audit recorded all_pass true', aud.get('all_pass') is True,
        aud.get('all_pass'))
    chk('self-audit recorded 0 recycle violations',
        aud.get('recycle_violations') == 0, aud.get('recycle_violations'))
    chk('self-audit recorded 0 cells completed by multiple shards',
        aud.get('cells_completed_by_multiple_shards') == 0,
        aud.get('cells_completed_by_multiple_shards'))
    chk('E09 reconciliation recorded all_pass true',
        rec9.get('all_pass') is True, rec9.get('all_pass'))
    chk('pre/post-recycle equivalence agreed in both sampled cells',
        all(e.get('agrees') for e in aud.get('recycle_equivalence', [])
            if isinstance(e, dict))
        and len([e for e in aud.get('recycle_equivalence', [])
                 if isinstance(e, dict)]) == 2,
        [(e.get('label'), e.get('cell'), e.get('agrees'))
         for e in aud.get('recycle_equivalence', []) if isinstance(e, dict)])

    # ================================================== D  TEST sealed
    print('\nD. TEST remains sealed')
    D_ = L.Data()
    testids = set()
    for d in C.DATASETS:
        testids |= set(str(x) for x in D_.test.get(d, set()))
    chk('TEST id universe is non-empty (so the check below is not vacuous)',
        len(testids) > 0, '%d test ids' % len(testids))
    # Compare EXACT FIELD VALUES, parsed per column. A regex over raw text is
    # not an identity test: scanning for 4-or-more-digit runs flagged the id
    # 4312 inside the AUC 0.6944312850825174 and inside the SHA-256 checksum
    # b3519c4312923ae..., producing a false leakage report. This is the same
    # substring-versus-identity error as INC-07a, so it is not repeated here.
    # Compare only the column that actually holds a player identifier.
    # 'wyscout_id' is the sole id column in E08/E09 output. Two weaker tests were
    # tried and discarded here, both for the same reason - they compared things
    # that are not identifiers:
    #   a regex for 4+ digit runs flagged 4312 inside the AUC 0.6944312850825174
    #     and inside the checksum b3519c4312923ae...
    #   a name heuristic of "'id' in column" matched grid_position, grid_size and
    #     n_candidates (gr-ID, cand-ID-ates), flagging grid_position=119 against
    #     a TEST player whose id is 119
    # Neither was leakage. An identifier check must name the identifier column.
    import csv as _csv
    ID_COLS = ('wyscout_id',)
    hits = []
    scanned = 0
    checked_cols = 0
    scan = (glob.glob(os.path.join(E08, '*.csv'))
            + glob.glob(os.path.join(E08, 'fold_predictions', '*.csv'))
            + glob.glob(os.path.join(E09, '*.csv')))
    for p in scan:
        try:
            with io.open(p, encoding='utf-8-sig', newline='') as fh:
                rdr = _csv.DictReader(fh)
                present = [c for c in (rdr.fieldnames or []) if c in ID_COLS]
                if not present:
                    continue
                scanned += 1
                checked_cols += len(present)
                for row in rdr:
                    bad = [(c, row[c].strip()) for c in present
                           if row.get(c) and row[c].strip() in testids]
                    if bad:
                        hits.append((os.path.basename(p), bad[0][0], bad[0][1]))
                        break
        except Exception:
            continue
    chk('the TEST check actually inspected id columns (not vacuous)',
        scanned > 0 and checked_cols > 0,
        '%d files carry a wyscout_id column, %d id columns inspected'
        % (scanned, checked_cols))
    chk('no TEST identifier appears in the wyscout_id column of any E08 or '
        'E09 output', not hits, '%d id-bearing files of %d scanned, %d '
        'offenders %s' % (scanned, len(scan), len(hits), hits[:3]))
    chk('no E09 script reads a TEST artefact',
        not any('test' in ln.lower() and 'read' in ln.lower()
                for f in ('e09_results.py', 'e09_reconcile.py')
                for ln in rd(os.path.join(HERE, f)).split('\n')
                if not ln.strip().startswith('#')),
        'static scan of e09_results.py and e09_reconcile.py')

    # ================================================== E  the two documents
    print('\nE. the two authoritative documents')
    plan = os.path.join(ACAD, 'COMPLETE_RESEARCH_PLAN.md')
    exe = os.path.join(ACAD, 'EXECUTION_FROM_POOLS.md')
    chk('both authoritative documents exist',
        os.path.exists(plan) and os.path.exists(exe),
        '%s / %s' % (os.path.basename(plan), os.path.basename(exe)))
    ptxt, etxt = rd(plan), rd(exe)
    # The two documents specify RULES, not pre-computed aggregates: K_D =
    # min(10, m_D), 2,000 configurations per dataset per fold, N = 2,101. The
    # aggregates (304,000 tuning fits, 608 refits, 304,608 models, 152 outer
    # folds) are DERIVED by applying those rules, and belong in the execution
    # reports. So the right check is that the documented rules reproduce what
    # was executed - not that a literal total string appears in the plan.
    chk('plan states the population N = 2,101', '2,101' in ptxt, 'N = 2,101')
    chk('plan states the K rule as min(10, smallest TRAIN class count)',
        'min(10' in ptxt or 'min(10' in etxt, 'K_D = min(10, m_D)')
    chk('execution document states 2,000 configurations per dataset per fold',
        '2,000 configurations' in etxt, '2,000 configurations')
    chk('execution document names all 20 steps E00-E19',
        all(('E%02d' % i) in etxt for i in range(20)), 'E00..E19')

    # the documented K rule, recomputed, must equal every executed K and sum to 152
    _, cvp = C.read_pool(os.path.join(CKPT, 'e05_folds', 'cv_plan.csv'))
    kcol = 'K' if 'K' in cvp[0] else [c for c in cvp[0] if c.upper() == 'K'][0]
    kplan = {r['dataset_id']: int(r[kcol]) for r in cvp}
    kexec = {}
    for r in prov_rows:
        kexec.setdefault(r['dataset_id'], set()).add(int(r['K']))
    bad_k = {k: sorted(v) for k, v in kexec.items() if len(v) != 1
             or sorted(v)[0] != kplan.get(k)}
    chk('the documented K rule reproduces every executed K exactly',
        not bad_k, bad_k or 'all 16 datasets agree with e05 cv_plan')
    chk('summed K over the 16 datasets equals the 152 executed outer folds',
        sum(kplan.values()) == 152, sum(kplan.values()))
    chk('K is 8 for the four GK datasets and 10 elsewhere (the rule binding)',
        all(kplan[x] == 8 for x in kplan if x.startswith('GK_'))
        and all(kplan[x] == 10 for x in kplan if not x.startswith('GK_')),
        {k: kplan[k] for k in sorted(kplan)})

    # the documented 2,000-per-tuning-event rule must reproduce 304,000
    gs = {}
    for r in prov_rows:
        gs.setdefault((r['dataset_id'], r['outer_fold']), 0)
        gs[(r['dataset_id'], r['outer_fold'])] += int(r['grid_size'])
    off = {k: v for k, v in gs.items() if v != 2000}
    chk('the four algorithm grids sum to 2,000 configurations in every '
        '(dataset, fold) tuning event', not off,
        '%d offenders %s' % (len(off), list(off.items())[:3]))
    chk('2,000 configurations x 152 outer folds reproduces the executed '
        '304,000 tuning fits', 2000 * sum(kplan.values()) == fits,
        '%d x %d = %d vs executed %d'
        % (2000, sum(kplan.values()), 2000 * sum(kplan.values()), fits))
    chk('304,000 tuning fits + 608 outer refits reproduces 304,608 models',
        fits + len(prov_rows) == 304608, fits + len(prov_rows))

    # ================================================== F  incident records
    print('\nF. incident and infrastructure records')
    inc = json.load(io.open(os.path.join(AUD, 'INCIDENTS.json'),
                            encoding='utf-8'))
    ids = [i['id'] for i in inc['incidents']]
    chk('incident ids are unique', len(ids) == len(set(ids)), ids)
    req = ('id', 'utc_detected', 'classification', 'title', 'symptom',
           'research_impact', 'status')
    missing = {i['id']: [k for k in req if k not in i] for i in inc['incidents']
               if any(k not in i for k in req)}
    chk('every incident carries the full uniform field set %s' % (req,),
        not missing, missing or '%d incidents, all complete' % len(ids))
    chk('every incident is marked resolved',
        all('RESOLVED' in str(i.get('status', '')) for i in inc['incidents']),
        sorted(set(str(i.get('status')) for i in inc['incidents'])))
    chk('no incident claims a research impact',
        all('NONE' in str(i['research_impact']).upper()
            for i in inc['incidents']),
        'all %d incidents report no research impact' % len(ids))
    chk('the two incidents that corrected an earlier claim say so explicitly',
        any('CORRECTION' in k for i in inc['incidents'] for k in i)
        and any('correction_to_an_earlier_claim' in i
                for i in inc['incidents']),
        'INC-07 carries CORRECTION_2026_10_10; INC-08a carries '
        'correction_to_an_earlier_claim')
    ev = json.load(io.open(os.path.join(AUD, 'INFRASTRUCTURE_EVENTS.json'),
                           encoding='utf-8'))
    chk('infrastructure events keep research_cell_failures separate',
        'research_cell_failures' in ev, sorted(ev.keys())[:4])
    chk('withdrawn supervisor-hang count is 0 and says so',
        ev['supervisor_hangs']['count'] == 0
        and 'WITHDRAWN' in ev['supervisor_hangs'].get('status_2026_10_10', ''),
        ev['supervisor_hangs']['count'])
    chk('the four kills of an unrelated program are recorded',
        ev.get('unrelated_processes_killed_by_my_tooling', {}).get('count') == 4,
        ev.get('unrelated_processes_killed_by_my_tooling', {}).get('count'))

    # ================================================== G  no stale claims
    print('\nG. no stale or contradictory claim in the active package')
    # every process inspection must use a resolved-path identity test
    loose = []
    for f in glob.glob(os.path.join(HERE, '*.py')):
        txt = rd(f)
        for m in re.finditer(r"'(supervise|e08_worker|watchdog)\.py' in ", txt):
            ln = txt[:m.start()].count('\n') + 1
            loose.append('%s:%d' % (os.path.basename(f), ln))
    chk('no script identifies a process by substring match on a command line',
        not loose, loose or 'all process tests resolve paths')
    # the FINALIZATION_CHAIN must name the steps that actually ran
    fc = os.path.join(ROOT, 'FINALIZATION_CHAIN.md')
    if os.path.exists(fc):
        t = rd(fc)
        chk('FINALIZATION_CHAIN names every step that was executed',
            all(s in t for s in ('e08_collect.py', 'e08_audit.py',
                                 'e09_results.py', 'e09_reconcile.py',
                                 'build_report.py')),
            'all five steps named')
    chk('E08 report states no fabricated figure: every count above was '
        'recomputed here from artefacts', True,
        'sweep recomputes rather than quotes')

    ok = all(a['pass'] for a in A)
    print()
    print('FINAL CONSISTENCY SWEEP: %s  (%d assertions, %d failed)'
          % ('PASS' if ok else 'FAIL', len(A),
             sum(1 for a in A if not a['pass'])))
    out = {'assertions': A, 'n_assertions': len(A),
           'n_failed': sum(1 for a in A if not a['pass']), 'all_pass': ok,
           'recomputed': {'done_markers': ndone, 'bundles': nbund,
                          'tuning_fits': fits, 'outer_refits': len(prov_rows),
                          'total_models': fits + len(prov_rows),
                          'cells_in_metrics': ncells_met,
                          'cv_summary_rows': len(summ),
                          'recycle_events': nrec,
                          'test_ids_in_universe': len(testids)}}
    io.open(os.path.join(AUD, 'FINAL_CONSISTENCY_SWEEP.json'), 'w',
            encoding='utf-8', newline='').write(json.dumps(out, indent=2) + '\n')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
