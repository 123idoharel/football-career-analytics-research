"""The authoritative provenance of every persisted feature.

Why this module exists
----------------------
P2 and P3 wrote a `feature_identity.csv` whose `agent` column said
`agent0..agent5` and whose `round` column said the LAST round for every
feature. Both were synthesised in `runner._agent_labels()` -- upstream does not
expose `agent_names`, so the label fell back to `agent{i}`, and the round was
filled in as `n_rounds - 1` because the accepted frame is only assembled at the
end. Neither was a measurement. The true agent and round were in the logs the
whole time, one `persisted` event per feature.

This module derives provenance from those records instead of inventing it, and
keeps THREE digests apart, because conflating them is how a feature pool comes
to look more redundant, or less, than it is:

    source_digest   the executable implementation -- the normalised definition
                    MODULE. Several features share one, because one agent
                    module emits several columns; it answers "which code
                    produced this", not "is this the same formula".
    logic_digest    the agent's own description. Two agents can describe
                    different arithmetic identically, so a shared logic digest
                    is a HINT to look, never proof of equivalence.
    values_digest   the materialised column on the development population.
                    This is the only one that settles exact duplication: two
                    columns with the same values digest ARE the same feature,
                    whatever they are called or how they were written.
"""
from __future__ import annotations

import ast
import hashlib
import io
import json
import os
import re
from typing import Dict, List, Optional

import numpy as np
import pandas as pd

NL = chr(10)


def _norm_source(src: str) -> str:
    """Strip comments and blank lines so formatting is not identity."""
    out = []
    for line in src.splitlines():
        s = line.split('#')[0].rstrip()
        if s.strip():
            out.append(s)
    return NL.join(out)


def digest(text: str, n: int = 12) -> str:
    return hashlib.sha256((text or '').encode('utf-8')).hexdigest()[:n]


def values_digest(col: pd.Series, n: int = 12) -> str:
    """A digest of a column's VALUES, stable across name and dtype.

    Rounded to 10 significant decimals: two implementations of the same
    statistic can differ in the last float bit, and calling those distinct
    features would be a measurement artefact. NaN is encoded explicitly so a
    column of all-NaN has a digest rather than an empty one.
    """
    v = pd.to_numeric(col, errors='coerce').to_numpy(dtype='float64')
    r = np.where(np.isnan(v), np.nan, np.round(v, 10))
    return hashlib.sha256(r.tobytes()).hexdigest()[:n]


SLOT_RE = __import__('re').compile(r'_s([1-5])(?![0-9])')


def _names_base(base: str, text: str) -> bool:
    """Does `text` name this column base, as a name rather than a substring?

    The bare-base fallback has to be boundary-anchored. Without it `age`
    matches inside "Average", which attributed `age_s1..age_s5` to a feature
    whose interpretation merely began "Average sweeping actions ...".
    """
    import re as _re
    esc = _re.escape(base)
    # `base_s<k>`, `base_s1`, or the bare base as a whole name
    pat = '(?<![A-Za-z0-9_])' + esc + '(_s(<k>|[1-5])(?![0-9])|(?![A-Za-z0-9_]))'
    return _re.search(pat, text) is not None


def columns_in_text(text: str, real_columns) -> list:
    """The real column names this ONE feature's own formula names.

    `columns_read` is recorded while the whole module runs, so it is the
    MODULE's reads -- every column any of its features touched. Attributing
    all of them to each feature overstates every feature's dependencies.

    Agents write a slot column three ways and all three have to resolve:

      literal   `Exits per 90_s1`      -> itself
      pattern   `Exits per 90_s<k>`    -> every slot of that base that exists
      bare base `Exits per 90`         -> every slot of that base that exists

    Longest base first, and a base already covered by a longer match is not
    reported again, so `Accurate passes, %` is not also counted as `passes`.
    """
    text = text or ''
    real = [c for c in (real_columns or []) if c]
    by_base = {}
    for c in real:
        m = SLOT_RE.search(c)
        by_base.setdefault(c[:m.start()] if m else c, []).append(c)
    found, claimed = set(), []
    for base in sorted(by_base, key=len, reverse=True):
        if any(base in longer for longer in claimed):
            continue
        cols = by_base[base]
        hit_literal = [c for c in cols if c in text]
        if hit_literal:
            found.update(hit_literal)
            claimed.append(base)
        elif _names_base(base, text):
            found.update(cols)
            claimed.append(base)
    return sorted(found)


def resolve_source_columns(rec, real_columns) -> tuple:
    """(columns, basis) for ONE feature, with the basis named, never guessed.

    Two passes, because agents do not all put the column in the formula:

      'formula'        the formula/transform text names the columns outright.
      'sanitised_name' the formula names none, but the feature NAME or its
                       interpretation does once both sides are reduced to
                       letters and digits -- `exits_per90_mean_observed`
                       resolves to `Exits per 90_s1..s5` this way.
      'unresolved'     neither names a column. `module_columns_read` is then
                       the only available answer, and it is the MODULE's
                       reads, so it is left where it is rather than copied
                       here as if it were this feature's own.

    The basis travels with the columns so a reader can tell a column named in
    a formula from one inferred off a name.
    """
    import re as _re
    formula = str(rec.get('transform') or '')
    cols = columns_in_text(formula, real_columns)
    if cols:
        return cols, 'formula'
    blob = _re.sub(r'[^a-z0-9]', '',
                   (str(rec.get('feature') or '') + ' '
                    + str(rec.get('logic') or '')).lower().replace('%', 'pct'))
    by_base = {}
    for c in (real_columns or []):
        m = SLOT_RE.search(c)
        by_base.setdefault(c[:m.start()] if m else c, []).append(c)
    hits = []
    for base in sorted(by_base, key=len, reverse=True):
        san = _re.sub(r'[^a-z0-9]', '', base.lower().replace('%', 'pct'))
        if len(san) >= 6 and san in blob:
            if not any(san in _re.sub(r'[^a-z0-9]', '', b.lower().replace('%', 'pct'))
                       for b in hits):
                hits.append(base)
    if hits:
        out = sorted({c for b in hits for c in by_base[b]})
        return out, 'sanitised_name'
    return [], 'unresolved'


def depth_of(columns) -> int:
    """The deepest season slot the feature's own columns reach. 0 = none."""
    slots = {int(m.group(1)) for c in columns for m in [SLOT_RE.search(c)] if m}
    return max(slots) if slots else 0


def _definition_index(run_dir: str) -> Dict[tuple, str]:
    """(agent, round) -> definition file path, from the saved modules."""
    out = {}
    ddir = os.path.join(run_dir, 'definitions')
    if not os.path.isdir(ddir):
        return out
    pat = re.compile(r'^r(\d+)_([a-z]+)_r\d+_\d+\.py$')
    for fn in sorted(os.listdir(ddir)):
        m = pat.match(fn)
        if m:
            out.setdefault((m.group(2), int(m.group(1))),
                           os.path.join(ddir, fn))
    return out


def _entry_point(src: str) -> str:
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return ''
    fns = [n.name for n in tree.body
           if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    return fns[-1] if fns else ''


def build(run_dir: str, features: Optional[pd.DataFrame] = None,
          real_columns=None) -> pd.DataFrame:
    """One row per PERSISTED feature, with its measured provenance.

    `features` is the materialised development frame; when given, each row also
    carries a values digest and the duplicate groups it implies.
    """
    ev = [json.loads(l) for l in
          io.open(os.path.join(run_dir, 'logs', 'events.jsonl'),
                  encoding='utf-8') if l.strip()]
    persisted = [e for e in ev if e.get('event') == 'persisted']
    cands = [json.loads(l) for l in
             io.open(os.path.join(run_dir, 'logs', 'candidates.jsonl'),
                     encoding='utf-8') if l.strip()]
    by_name = {}
    for c in cands:                       # keep the record of the producer
        by_name.setdefault(c.get('feature'), c)
    defs = _definition_index(run_dir)

    rows: List[dict] = []
    for e in persisted:
        name = e.get('feature')
        rec = by_name.get(name, {})
        agent, rnd = e.get('agent'), e.get('round')
        path = defs.get((agent, rnd), '')
        src = io.open(path, encoding='utf-8').read() if path else ''
        rows.append({
            'feature': name,
            'agent': agent,                       # MEASURED, not synthesised
            'round': rnd,                         # MEASURED, not synthesised
            'gain': e.get('gain'),
            'interpretation': rec.get('logic') or '',
            'formula': rec.get('transform') or '',
            'type': rec.get('type') or '',
            # the MODULE's reads -- kept, but see `source_columns`
            'module_columns_read': rec.get('columns_read') or '',
            # this feature's OWN columns, named in its own formula
            'source_columns': '',          # filled just below, with its basis
            'source_columns_basis': '',
            'unknown_columns': rec.get('unknown_columns') or '',
            'configuration': rec.get('configuration') or '',
            'population_dependent': rec.get('population_dependent'),
            'fitted_per_fold': rec.get('fitted_per_fold'),
            'cross_row_primitives': rec.get('cross_row_primitives') or '',
            'min_slots_required': rec.get('min_slots_required'),
            'implementation': os.path.basename(path),
            'entry_point': _entry_point(src),
            'source_digest': digest(_norm_source(src)) if src else '',
            'logic_digest': digest(rec.get('logic') or ''),
        })
        _cols, _basis = resolve_source_columns(
            rec, real_columns or (rec.get('columns_read') or '').split(','))
        rows[-1]['source_columns'] = ';'.join(_cols)
        rows[-1]['source_columns_basis'] = _basis
        rows[-1]['history_depth'] = depth_of(_cols)
    df = pd.DataFrame(rows)
    if features is not None and len(df):
        df['values_digest'] = [
            values_digest(features[n]) if n in features.columns else ''
            for n in df['feature']]
        seen: Dict[str, str] = {}
        dup = []
        for n, vd in zip(df['feature'], df['values_digest']):
            if vd and vd in seen:
                dup.append(seen[vd])
            else:
                dup.append('')
                if vd:
                    seen[vd] = n
        df['duplicate_of'] = dup
    return df
