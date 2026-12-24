# -*- coding: utf-8 -*-
"""Plan 10.4 -- the fit/apply split for population-dependent features.

WHY THIS EXISTS, AND WHY IT IS THIS SMALL
-----------------------------------------
10.4 committed to a principle and deferred the mechanism until the pilot
measured what the agents actually write. Pilot run 1 measured it: **12 of 30
candidates computed a statistic over other rows**, and the recorded primitive
set was exactly `groupby, rank, transform`. Reading the 18 definitions, the
whole observed vocabulary is three calls:

    series.groupby(keys).transform("mean" | "median" | "std" | "count")
    series.groupby(keys).rank(pct=True, ...)
    series.rank(pct=True, ...)

Nothing else. No `qcut`, no `value_counts`, no `quantile`, no `rolling`. So
this module covers those three and refuses to guess about anything else --
10.4's own scope limit: "the proxy covers the primitives the pilot observes
and nothing else."

WHY NOT A SUBCLASS
------------------
The obvious implementation -- hand generated code a Series subclass that
overrides `.groupby()` -- does not work, and the pilot shows why. One real
definition does:

    tmp = pd.DataFrame({"x": x, **keys}).dropna()
    grp = tmp.groupby(list(keys.keys()))["x"]

`pd.DataFrame({...})` is a plain DataFrame, so a subclass-based proxy never
sees that call. A leakage mechanism that silently misses a case is worse than
none. So this patches the three pandas methods themselves, for the duration of
the call, which is also what 10.4 specified: "the generated code is never
rewritten or parsed -- only the library beneath it changes."

WHAT IT DOES
------------
With NO active fit mask the patched methods call straight through to pandas.
Behaviour is bit-identical to an unpatched run; the only effect is that the
call is *noted*, which is how a cross-row candidate is told from a single-row
one without a separate classifier.

With a fit mask active, a population statistic is computed from the masked
rows ONLY and then applied to every row:

  * evaluation  -- mask = the fold's training rows, frame = development rows.
    The validation rows of a fold no longer contribute to the statistic that
    is used to score them. Five statistic computations per cross-row
    candidate and NO additional model fits, exactly as 10.4 costed it.
  * materialisation -- mask = the development rows, frame = development +
    test. Test rows never contribute to any fitted quantity.

One mechanism serves both, so no statistics table has to be persisted,
keyed by call site, or versioned. That is the whole design.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager
from typing import List, Optional

import numpy as np
import pandas as pd
from pandas.core.groupby.generic import SeriesGroupBy

#: the aggregations replayed against the fit population by name.
#: `size` is handled separately: it counts ROWS, including NaN, so it is a
#: groupby method rather than an agg name.
COVERED_TRANSFORMS = frozenset({'mean', 'median', 'std', 'count', 'var',
                                'min', 'max', 'sum'})


class PopulationLeakRefused(RuntimeError):
    """A population statistic that cannot be replayed on the fit rows alone.

    Raised INSTEAD of computing it over every row in the frame. Before this
    existed the uncovered branch fell through to pandas, which pools whatever
    rows it is handed -- during fold evaluation that includes the validation
    rows, so an unsupported operation was silently scored against a statistic
    it should never have seen. Refusing turns a silent leak into a rejected
    candidate, which is the conservative direction: the pool loses a feature,
    the evaluation keeps its meaning.
    """


def _needs_split(index: pd.Index, use: 'PopulationUse') -> bool:
    """Whether this call can see rows outside the fit population.

    Separates the two cases the replay helpers both signalled with None:
    nothing to split (passing through to pandas is SAFE, because every row the
    call sees is a fit row) versus cannot replay (passing through would leak).
    """
    mask = _mask_for(index, use)
    return mask is not None and not bool(mask.all())

_local = threading.local()
_PATCHED = False
_ORIG = {}


class PopulationUse:
    """What one candidate's execution did with other rows."""

    def __init__(self, fit_mask: Optional[np.ndarray]):
        self.fit_mask = fit_mask
        self.calls: List[str] = []       # e.g. 'groupby.transform:mean'
        self.uncovered: List[str] = []   # cross-row calls NOT replayed

    @property
    def is_population_dependent(self) -> bool:
        return bool(self.calls or self.uncovered)

    def note(self, what: str, covered: bool = True) -> None:
        (self.calls if covered else self.uncovered).append(what)


def active() -> Optional[PopulationUse]:
    return getattr(_local, 'use', None)


@contextmanager
def population_scope(fit_mask: Optional[np.ndarray] = None):
    """Run generated code with the population split active on THIS thread.

    `fit_mask` is a boolean array positionally aligned to the frame the
    candidate is called with. None means "no split": pandas behaviour is
    untouched and the calls are only noted.
    """
    install()
    prev = getattr(_local, 'use', None)
    use = PopulationUse(fit_mask)
    _local.use = use
    try:
        yield use
    finally:
        _local.use = prev


def _mask_for(index: pd.Index, use: PopulationUse) -> Optional[np.ndarray]:
    """Align the fit mask to the rows this particular call sees.

    Generated code routinely reindexes before grouping -- the real pilot case
    is `pd.DataFrame({...}).dropna()`, which drops rows. The mask is built over
    the ORIGINAL frame, so it is carried by index label, not by position. A
    label the mask does not know (a row the candidate invented) is excluded
    from the fit: it cannot be a development row.
    """
    if use.fit_mask is None:
        return None
    base = getattr(_local, 'base_index', None)
    if base is None or len(base) != len(use.fit_mask):
        return None
    keep = pd.Series(np.asarray(use.fit_mask), index=base)
    aligned = keep.reindex(index)
    return aligned.fillna(False).to_numpy(dtype=bool)


def _pct_rank_against(fit_values: np.ndarray,
                      all_values: np.ndarray,
                      pct: bool = True) -> np.ndarray:
    """Percentile rank of every value against the FITTED values only.

    pandas' default `method='average'` gives a tied value the mean of the
    ranks it spans. Replayed against a fitted population that is the formula
    below: L values strictly less, E equal, so the average rank is
    L + (E + 1) / 2, divided by the fitted count. A value absent from the
    fitted population gets L + 0.5, the natural interpolation, and this is
    stated rather than left implicit because it IS a modelling choice.
    """
    out = np.full(all_values.shape, np.nan, dtype='float64')
    fit = fit_values[~np.isnan(fit_values)]
    n = fit.size
    if n == 0:
        return out
    fit = np.sort(fit)
    ok = ~np.isnan(all_values)
    v = all_values[ok]
    lo = np.searchsorted(fit, v, side='left')          # count strictly less
    hi = np.searchsorted(fit, v, side='right')         # less or equal
    rank = lo + (hi - lo + 1) / 2.0
    # pct=False is the ORDINAL rank -- the same average-method position,
    # simply not divided by the fitted count. Approved 2026-12-21 after the
    # pilot recorded 10 executions of groupby.rank(pct=False).
    out[ok] = rank / n if pct else rank
    return out


def _grouped_fit_apply(g: SeriesGroupBy, use: PopulationUse, how: str,
                       statname: str = '', pct: bool = True,
                       func=None, **kw):
    """The one function that does the actual split, for a grouped call."""
    obj = g.obj
    gid = g.ngroup()                       # public API, aligned to obj.index
    mask = _mask_for(obj.index, use)
    if mask is None or mask.all():
        return None                        # nothing to split; caller passes through
    fit_vals = obj[mask]
    fit_gid = gid[mask]
    if how == 'size':
        # rows per group among the FIT rows. A group with no fit row has a
        # fitted size of exactly 0 -- that is the true statistic ("no
        # comparable row in the reference population"), not a missing value,
        # and it is stated here because it IS a modelling choice.
        table = fit_gid.value_counts()
        return gid.map(table).fillna(0).astype('float64')
    if how == 'callable':
        # A callable is replayable only if it REDUCES each group to one
        # value; then the fitted value broadcasts exactly like a named
        # aggregation. If pandas cannot reduce it, the caller refuses.
        table = fit_vals.groupby(fit_gid).agg(func)
        if isinstance(table, pd.DataFrame) or table.ndim != 1:
            return None
        return gid.map(table).astype('float64')
    if how == 'transform':
        table = fit_vals.groupby(fit_gid).agg(statname, **kw)
        return gid.map(table).astype('float64')
    # how == 'rank'
    out = pd.Series(np.nan, index=obj.index, dtype='float64')
    all_v = pd.to_numeric(obj, errors='coerce').to_numpy(dtype='float64')
    fit_v = pd.to_numeric(fit_vals, errors='coerce').to_numpy(dtype='float64')
    gid_all = gid.to_numpy()
    gid_fit = fit_gid.to_numpy()
    for grp in np.unique(gid_all):
        if grp < 0:                        # pandas marks a NaN key as -1
            continue
        sel = gid_all == grp
        out.iloc[np.flatnonzero(sel)] = _pct_rank_against(
            fit_v[gid_fit == grp], all_v[sel], pct)
    return out


# ---------------------------------------------------------------------------
# The patches
# ---------------------------------------------------------------------------
def _patched_group_transform(self, func, *args, **kwargs):
    use = active()
    if use is None:
        return _ORIG['gt'](self, func, *args, **kwargs)
    name = func if isinstance(func, str) else getattr(func, '__name__', '?')
    split = _needs_split(self.obj.index, use)
    if not split:
        # every row this call can see is a fit row; pandas cannot leak
        use.note(f'groupby.transform:{name}', covered=True)
        return _ORIG['gt'](self, func, *args, **kwargs)

    res = None
    if func == 'size':
        res = _grouped_fit_apply(self, use, 'size')
    elif isinstance(func, str) and func in COVERED_TRANSFORMS:
        res = _grouped_fit_apply(self, use, 'transform', func, **kwargs)
    elif callable(func):
        try:
            res = _grouped_fit_apply(self, use, 'callable', func=func)
        except Exception:                                      # noqa: BLE001
            res = None                                   # not a reduction
    use.note(f'groupby.transform:{name}', covered=res is not None)
    if res is not None:
        return res
    raise PopulationLeakRefused(
        f'groupby.transform({name!r}) cannot be replayed on the fit rows '
        'alone, and the frame contains rows outside the fit population. '
        'Refusing rather than pooling them.')


def _patched_group_rank(self, *args, **kwargs):
    use = active()
    if use is None:
        return _ORIG['gr'](self, *args, **kwargs)
    pct = bool(kwargs.get('pct', False))
    method = kwargs.get('method', 'average')
    label = f'groupby.rank:pct={pct},method={method}'
    if not _needs_split(self.obj.index, use):
        use.note(label, covered=True)
        return _ORIG['gr'](self, *args, **kwargs)
    # pct=False is now replayed too: the same average-method position,
    # undivided. Only a non-average tie rule remains unreplayable.
    res = (_grouped_fit_apply(self, use, 'rank', pct=pct)
           if method == 'average' else None)
    use.note(label, covered=res is not None)
    if res is not None:
        return res
    raise PopulationLeakRefused(
        f'groupby.rank(method={method!r}) cannot be replayed on the fit rows '
        'alone, and the frame contains rows outside the fit population. '
        'Refusing rather than pooling them.')


def _patched_series_rank(self, *args, **kwargs):
    use = active()
    if use is None:
        return _ORIG['sr'](self, *args, **kwargs)
    pct = kwargs.get('pct', False)
    method = kwargs.get('method', 'average')
    label = f'series.rank:pct={pct},method={method}'
    if not _needs_split(self.index, use):
        use.note(label, covered=True)
        return _ORIG['sr'](self, *args, **kwargs)
    if method == 'average':
        # ungrouped, over the whole frame -- the fit population is the mask.
        # pct=False is replayed as the undivided ordinal position.
        all_v = pd.to_numeric(self, errors='coerce').to_numpy(dtype='float64')
        mask = _mask_for(self.index, use)
        use.note(label, covered=True)
        return pd.Series(_pct_rank_against(all_v[mask], all_v, pct),
                         index=self.index, dtype='float64')
    use.note(label, covered=False)
    raise PopulationLeakRefused(
        f'Series.rank(method={method!r}) cannot be replayed on the fit rows '
        'alone, and the frame contains rows outside the fit population. '
        'Refusing rather than pooling them.')


def install() -> None:
    """Idempotent. The patches consult a THREAD-LOCAL recorder, so they are
    inert on every thread that is not running generated code -- which matters,
    because upstream runs six agent coroutines through `asyncio.to_thread`.
    """
    global _PATCHED
    if _PATCHED:
        return
    _ORIG['gt'] = SeriesGroupBy.transform
    _ORIG['gr'] = SeriesGroupBy.rank
    _ORIG['sr'] = pd.Series.rank
    SeriesGroupBy.transform = _patched_group_transform
    SeriesGroupBy.rank = _patched_group_rank
    pd.Series.rank = _patched_series_rank
    _PATCHED = True


def uninstall() -> None:
    """For tests that must prove the patch is removable and inert."""
    global _PATCHED
    if not _PATCHED:
        return
    SeriesGroupBy.transform = _ORIG['gt']
    SeriesGroupBy.rank = _ORIG['gr']
    pd.Series.rank = _ORIG['sr']
    _PATCHED = False


@contextmanager
def base_index(index: pd.Index):
    """Record the index the fit mask is aligned to, for this thread."""
    prev = getattr(_local, 'base_index', None)
    _local.base_index = index
    try:
        yield
    finally:
        _local.base_index = prev
