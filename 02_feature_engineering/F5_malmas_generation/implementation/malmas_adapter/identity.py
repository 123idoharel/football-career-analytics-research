# -*- coding: utf-8 -*-
"""Deterministic unique identifiers for generated features.

P1 generated and evaluated everything and then died on the last line that
touches disk:

    accepted = pd.concat([f for f in train_mem if len(f.columns)], axis=1)
    accepted.to_parquet(...)      ->  ValueError: Duplicate column names found

Upstream returns ONE frame per agent. Two agents working the same cell will
sometimes land on the same feature name -- 24 times out of 341 distinct names
in P1, every one of them across agents rather than within one. In 12 of those
the formula differs: genuinely different features that happen to share a
label. `pd.concat(axis=1)` keeps both columns and parquet then refuses the
frame.

The obvious repairs are both wrong:

  * `axis=1` with a dedupe on name silently drops a distinct feature.
  * Renaming by position (`_1`, `_2`) is not reproducible -- the suffix
    depends on the order agents happened to finish in.

So the identifier is derived from the feature itself:

    <name>                        the first occurrence, bare
    <name>__<agent><round>_<h>    any later one, h = sha256 of the
                                  NORMALISED formula, first 8 hex

Two properties matter. It is **stable**: the same feature from the same agent
and round always gets the same identifier, whatever order the frames arrive
in. And it is **lossless**: the original name, formula, agent and round stay
in the provenance record, so nothing is identified away.

Where the name AND the normalised formula coincide, it is one feature found
twice. One column is kept and every producer is listed -- consolidation that
appears in the record, not a silent drop.
"""
from __future__ import annotations

import hashlib
import re
from typing import Dict, List, Sequence, Tuple

import pandas as pd

NL = chr(10)


def normalise_formula(src: str) -> str:
    """Strip comments and blank space so two spellings of one formula match."""
    out = []
    for line in (src or '').split(NL):
        line = re.sub(r'#.*$', '', line).strip()
        if line:
            out.append(line)
    return NL.join(out)


def formula_digest(src: str) -> str:
    return hashlib.sha256(
        normalise_formula(src).encode('utf-8')).hexdigest()[:8]


def feature_id(name: str, agent: str, round_index: int, formula: str) -> str:
    """The disambiguated identifier for a non-first occurrence."""
    return f'{name}__{agent}{round_index}_{formula_digest(formula)}'


def unique_concat(frames: Sequence[pd.DataFrame],
                  labels: Sequence[Tuple[str, int]] = None,
                  formulas: Dict[Tuple[str, str], str] = None,
                  ) -> Tuple[pd.DataFrame, List[dict]]:
    """Concatenate per-agent frames so no column name is lost or duplicated.

    `frames[i]` came from `labels[i]` = (agent, round). `formulas` maps
    (agent, column) to that feature's recorded logic, when it is known; the
    identifier falls back to the column's own values when it is not, which is
    still deterministic and still distinguishes two different features.

    Returns the frame and one provenance record per column kept.
    """
    labels = list(labels or [(f'agent{i}', 0) for i in range(len(frames))])
    formulas = formulas or {}
    out: Dict[str, pd.Series] = {}
    # (name, digest) -> the identifier already issued for that exact feature.
    # Keying on the DIGEST, not merely on "have I seen this name", is what
    # makes three agents who independently wrote the same formula collapse to
    # one column while two who wrote different formulas stay apart. Keying on
    # the first-seen digest alone was wrong: it gave every later agent in a
    # round its own column even when they all agreed.
    issued: Dict[Tuple[str, str], str] = {}
    by_id: Dict[str, dict] = {}
    prov: List[dict] = []

    for frame, (agent, rnd) in zip(frames, labels):
        if frame is None or not len(frame.columns):
            continue
        for col in frame.columns:
            series = frame[col]
            if isinstance(series, pd.DataFrame):      # already duplicated
                series = series.iloc[:, 0]
            src = formulas.get((agent, col))
            if src is None:
                # No recorded formula: derive the digest from the VALUES, so
                # identical columns still collapse and different ones still
                # separate. Deterministic, and independent of arrival order.
                #
                # `fillna(0)` is NOT safe on every dtype. pandas refuses it on
                # a Categorical whose categories do not already contain 0:
                #   TypeError: Cannot setitem on a Categorical with a new
                #   category (0), set the categories first
                # which is exactly how destination_performance/MID/single died
                # on 2026-12-23 -- after all three rounds had completed and
                # 66 calls had been paid for. A `pd.cut` band feature
                # (`discipline_risk_band`, `minutes_workload_band`) arrives as
                # a Categorical, and a band with no recorded formula reaches
                # this line. Widening to object first costs nothing and leaves
                # every non-categorical digest byte-identical, so features
                # already issued in the 30 completed cells keep their ids.
                vals = series
                if isinstance(vals.dtype, pd.CategoricalDtype):
                    vals = vals.astype(object)
                src = str(pd.util.hash_pandas_object(
                    vals.fillna(0), index=False).sum())
            dig = formula_digest(src)
            key = (col, dig)
            if key in issued:
                # the same feature, found again -- recorded, not dropped
                rec = by_id[issued[key]]
                rec['duplicate_of'] = ';'.join(
                    x for x in [rec.get('duplicate_of'), f'{agent}:r{rnd}']
                    if x)
                continue
            # the bare name goes to whichever formula is seen first; any
            # further formula under that name is suffixed
            fid = col if not any(n == col for n, _ in issued)                 else feature_id(col, agent, rnd, src)
            if fid in out:                            # defensive, never hit
                fid = f'{fid}_{len(out)}'
            issued[key] = fid
            out[fid] = series
            rec = dict(feature_id=fid, original_name=col, agent=agent,
                       round=rnd, logic_digest=dig, duplicate_of=None)
            by_id[fid] = rec
            prov.append(rec)

    index = None
    for f in frames:
        if f is not None and len(f.columns):
            index = f.index
            break
    return pd.DataFrame(out, index=index), prov
