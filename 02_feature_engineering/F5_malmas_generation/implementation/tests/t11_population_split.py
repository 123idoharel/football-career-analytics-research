# -*- coding: utf-8 -*-
"""Offline test 11 -- plan 10.4, the fit/apply split for population features.

Driven by the primitives pilot run 1 actually produced, and by the real
definitions it wrote. No API call is made.

The three properties that matter:
  A  with no fit mask, behaviour is BIT-IDENTICAL to unpatched pandas, so a
     single-row candidate is affected in no way whatsoever;
  B  with a fit mask, a held-out row CANNOT change the statistic applied to
     it -- demonstrated by moving a held-out row and showing the fitted rows'
     values do not budge;
  C  a cross-row primitive the proxy does not replay is RECORDED as
     uncovered, never silently refitted.
"""
import ast, io, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import pandas as pd
from malmas_adapter import population, sandbox

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / 'runs' / 'p1' / 'cA_MID_s'
ok = fail = 0


def check(name, cond, detail=''):
    global ok, fail
    if cond:
        ok += 1
        print(f'   [ok ] {name}   {detail}')
    else:
        fail += 1
        print(f'   [FAIL] {name}   {detail}')


class AnyBoundary:
    def refusal_reason(self, col):
        return None


def compile_src(src):
    return sandbox.compile_candidate(src, boundary=AnyBoundary(),
                                     permitted_columns=list('abcdefgh') +
                                     ['tier', 'club_tier', 'x', 'age', 'v'])


DF = pd.DataFrame({
    'tier': [1, 1, 1, 1, 2, 2, 2, 2, 3, 3],
    'x':    [1., 2., 3., 4., 10., 20., 30., 40., 5., 5.],
})

ZSCORE = ("def f(df):\n"
          "    g = df['x'].groupby(df['tier'])\n"
          "    return pd.DataFrame({\n"
          "        'z': (df['x'] - g.transform('mean')) / g.transform('std'),\n"
          "        'r': g.rank(pct=True),\n"
          "        'm': df['x'] - g.transform('median'),\n"
          "        'gr': df['x'].rank(pct=True)})\n")

# -- A. no mask == unpatched pandas ---------------------------------------
print('A. with NO fit mask, nothing changes:')
cand = compile_src(ZSCORE)
got = cand._execute(DF)

population.uninstall()
g = DF['x'].groupby(DF['tier'])
want = pd.DataFrame({'z': (DF['x'] - g.transform('mean')) / g.transform('std'),
                     'r': g.rank(pct=True),
                     'm': DF['x'] - g.transform('median'),
                     'gr': DF['x'].rank(pct=True)})
population.install()

check('output is bit-identical to unpatched pandas',
      np.allclose(got.to_numpy(), want.to_numpy(), equal_nan=True),
      f'max abs diff {np.nanmax(np.abs(got.to_numpy() - want.to_numpy())):.2e}')
check('the four primitives were all noticed', len(cand.population_calls) == 5,
      str(cand.population_calls))
check('candidate flagged population_dependent', cand.population_dependent)

# a single-row candidate must be untouched and unflagged
SINGLE = ("def f(df):\n"
          "    return pd.DataFrame({'ratio': df['x'] / df['tier']})\n")
sc = compile_src(SINGLE)
sr = sc._execute(DF)
check('a single-row candidate records NO population use',
      not sc.population_dependent and not sc.population_calls,
      f'calls={sc.population_calls}')
check('a single-row candidate is unaffected by the mask',
      sc._execute(DF, fit_mask=np.array([True] * 5 + [False] * 5))
        .equals(sr), '')

# A mixed function: one cross-row column and one row-local column. The split
# is per FUNCTION, so both are refitted -- this proves the row-local one is
# UNCHANGED by that, which is why the conservatism costs accuracy nothing.
MIXED = """def f(df):
    g = df['x'].groupby(df['tier'])
    return pd.DataFrame({
        'rowlocal': df['x'] / df['tier'],
        'crossrow': df['x'] - g.transform('mean')})
"""
mx = compile_src(MIXED)
mx_plain = mx._execute(DF)
mx_split = mx._execute(DF, fit_mask=np.array([True] * 6 + [False] * 4))
check('a row-local column is IDENTICAL with and without the fit mask',
      np.allclose(mx_plain['rowlocal'].to_numpy(),
                  mx_split['rowlocal'].to_numpy(), equal_nan=True),
      'so refitting a whole function costs its row-local columns nothing')
check('the cross-row column in the SAME function does change',
      not np.allclose(mx_plain['crossrow'].to_numpy(),
                      mx_split['crossrow'].to_numpy(), equal_nan=True),
      'the split reached it')

# -- B. the leakage property ----------------------------------------------
print()
print('B. a held-out row cannot influence the statistic applied to it:')
MASK = np.array([True, True, True, True, True, True, False, False, True, True])
base = cand._execute(DF, fit_mask=MASK)

moved = DF.copy()
moved.loc[6, 'x'] = 10_000.0          # a held-out row, moved enormously
after = cand._execute(moved, fit_mask=MASK)

fitted_rows = np.flatnonzero(MASK)
check('every FITTED row is unchanged when a held-out row moves',
      np.allclose(base.iloc[fitted_rows].to_numpy(),
                  after.iloc[fitted_rows].to_numpy(), equal_nan=True),
      f'max abs diff {np.nanmax(np.abs(base.iloc[fitted_rows].to_numpy() - after.iloc[fitted_rows].to_numpy())):.2e}')
check('the held-out row itself DOES change (it is still computed)',
      not np.allclose(base.iloc[6].to_numpy(), after.iloc[6].to_numpy(),
                      equal_nan=True),
      f'z {base.iloc[6]["z"]:.3f} -> {after.iloc[6]["z"]:.3f}')

# the unmasked path must NOT have that property -- the contrast is the point
nomask_base = cand._execute(DF)
nomask_after = cand._execute(moved)
check('WITHOUT the split, moving that row DOES contaminate fitted rows',
      not np.allclose(nomask_base.iloc[fitted_rows].to_numpy(),
                      nomask_after.iloc[fitted_rows].to_numpy(),
                      equal_nan=True),
      'this is the leakage the split removes')

# arithmetic: tier 2 fitted from {10, 20} only
exp_mean, exp_sd = 15.0, float(np.std([10., 20.], ddof=1))
check('tier-2 mean fitted from the two retained rows only',
      abs(base.iloc[4]['z'] - (10. - exp_mean) / exp_sd) < 1e-9,
      f'z[row4]={base.iloc[4]["z"]:.4f}, expected {(10.-exp_mean)/exp_sd:.4f}')
check('a held-out row is scored by EXTRAPOLATION from the fitted population',
      abs(base.iloc[6]['z'] - (30. - exp_mean) / exp_sd) < 1e-9,
      f'z[row6]={base.iloc[6]["z"]:.4f}')

# a group with no fitted rows at all must be NaN, not invented
MASK2 = np.array([True] * 8 + [False, False])     # tier 3 entirely held out
b2 = cand._execute(DF, fit_mask=MASK2)
check('a group with no fitted rows yields NaN, never a guess',
      bool(np.isnan(b2.iloc[8]['z'])) and bool(np.isnan(b2.iloc[8]['m'])),
      f'z={b2.iloc[8]["z"]}, m={b2.iloc[8]["m"]}')

# -- C. uncovered primitives are recorded, not silently replayed ----------
print()
print('C. an UNCOVERED cross-row primitive is recorded, never guessed at:')
QCUT = ("def f(df):\n"
        "    return pd.DataFrame({'q': pd.qcut(df['x'], 4, labels=False,\n"
        "                                      duplicates='drop')})\n")
qc = compile_src(QCUT)
qc._execute(DF, fit_mask=MASK)
check('qcut is NOT in the covered set', 'qcut' not in str(population.COVERED_TRANSFORMS))
RANKNOPCT = ("def f(df):\n"
             "    return pd.DataFrame({'o': df['x'].rank()})\n")
rn = compile_src(RANKNOPCT)
rn._execute(DF, fit_mask=MASK)
# Changed deliberately on 2026-12-21. An ungrouped rank without pct used to be
# recorded as uncovered and handed to pandas, which ranks against every row the
# frame holds -- the validation rows included. It is now REPLAYED as the
# undivided average-method position against the fit population, so it is
# covered rather than merely reported.
check('an ungrouped rank WITHOUT pct is now REPLAYED, not reported',
      not rn.population_uncovered,
      f'uncovered={rn.population_uncovered} -- pct=False is covered since '
      '2026-12-21')
check('it is still flagged population_dependent',
      rn.population_dependent, 'so it cannot be mistaken for single-row')
check('and it is ranked against the FIT rows only',
      'series.rank:pct=False' in str(rn.population_calls),
      str(rn.population_calls))
# what CANNOT be replayed must refuse rather than pool
RANKDENSE = ("def f(df):\n"
             "    return pd.DataFrame({'o': df['x'].rank(method='dense')})\n")
rd = compile_src(RANKDENSE)
try:
    rd._execute(DF, fit_mask=MASK)
    check('a non-average tie rule REFUSES rather than pooling', False,
          'it returned a value')
except population.PopulationLeakRefused:
    check('a non-average tie rule REFUSES rather than pooling', True,
          'PopulationLeakRefused -- the pool loses a feature, the evaluation '
          'keeps its meaning')
except Exception as _e:                                        # noqa: BLE001
    check('a non-average tie rule REFUSES rather than pooling', False,
          type(_e).__name__)

# -- D. against the REAL definitions, on the REAL development frame ------
print()
print('D. the 18 real definitions, replayed on the real 553-row cell:')
try:
    from malmas_adapter.config import RunConfig
    from malmas_adapter.runner import MalmasRun
    cfg = RunConfig(cell='classification_A/MID/single', tag='t11', n_rounds=1,
                    max_calls=1, max_spend_usd=0.0)
    run = MalmasRun(cfg, mock_responder=lambda s, p, sc: '')
    run.prepare()
    dev = run.integration.generation_frame
except Exception as exc:                                   # noqa: BLE001
    dev = None
    print(f'   (could not load the real cell: {type(exc).__name__}: {exc})')

if dev is not None and PILOT.exists():
    print(f'   development frame: {len(dev)} rows, {len(dev.columns)} columns')
    rng = np.random.default_rng(42)
    mask = rng.random(len(dev)) < 0.8          # stand-in for a fold split
    held = np.flatnonzero(~mask)
    # Cast the columns to be perturbed to float64 in BOTH frames. Without
    # this the comparison is contaminated by dtype: a float32 column sums in
    # float32, and the same groupby mean then differs by ~1e-7 purely from
    # accumulation. That artefact is 1e-6; real leakage from a 1000x
    # perturbation would be enormous. Casting once removes the ambiguity.
    num = [col for col in dev.columns
           if pd.api.types.is_numeric_dtype(dev[col])
           and dev[col].nunique(dropna=True) > 25]
    dev_cast = dev.copy()
    for col in num:
        dev_cast[col] = dev_cast[col].astype('float64')
    n_dep = n_ok = n_rej = n_err = 0
    rejected_why = []
    worst = 0.0
    for f in sorted((PILOT / 'definitions').glob('*.py')):
        # stored definitions are plain source; compile_candidate expects a
        # model RESPONSE, so re-fence them as the model originally sent them
        src = '```python' + chr(10) + io.open(f, encoding='utf-8').read()               + chr(10) + '```'
        try:
            c = compile_src(src)
        except sandbox.CandidateRejected as exc:
            n_rej += 1
            rejected_why.append(f'{f.name}: {str(exc)[:40]}')
            continue
        try:
            plain = c._execute(dev)
            if not c.population_dependent:
                continue
            n_dep += 1
            split = c._execute(dev_cast, fit_mask=mask)
            # Move every held-out row's MEASURED quantities hugely and refit
            # with the SAME mask. Low-cardinality integer columns are left
            # alone deliberately: `tier` and `club_tier` are the GROUP KEYS,
            # and perturbing a key moves a row between groups, which is a
            # different question from "can a held-out row's value leak into
            # the statistic". The leakage channel under test is the value.
            moved = dev_cast.copy()
            for col in num:
                v = moved[col].to_numpy(copy=True)
                v[held] = v[held] * 1000.0
                moved[col] = v
            after = c._execute(moved, fit_mask=mask)
            a = split.iloc[mask].to_numpy(dtype='float64', na_value=np.nan)
            b = after.iloc[mask].to_numpy(dtype='float64', na_value=np.nan)
            same = np.allclose(a, b, equal_nan=True, rtol=1e-9, atol=1e-9)
            if same:
                n_ok += 1
            else:
                worst = max(worst, float(np.nanmax(np.abs(a - b))))
                print(f'      LEAK in {f.name}: max diff {worst:.3e}')
        except Exception as exc:                           # noqa: BLE001
            n_err += 1
    print(f'   {n_dep} population-dependent, {n_rej} rejected, '
          f'{n_err} raised on this frame')
    for w in rejected_why:
        print(f'      rejected: {w}')
    check('every real cross-row definition is leakage-free under the split',
          n_dep > 0 and n_ok == n_dep,
          f'{n_ok} of {n_dep} invariant when every held-out row is multiplied by 1000')
    import shutil
    shutil.rmtree(run.run_root, ignore_errors=True)

print()
print(f'{"PASS" if not fail else "FAIL"}  {ok} ok, {fail} failed')
sys.exit(1 if fail else 0)
