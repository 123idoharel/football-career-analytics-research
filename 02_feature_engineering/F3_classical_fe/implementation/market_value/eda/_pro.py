# -*- coding: utf-8 -*-
"""
Shared machinery for generating `PROPOSAL.md`.

The rule carried over from round one: **prose is authored, every number is a token.**  Round one's
verifier caught hand-written figures in the prose that mixed horizons, and the fix was to stop
writing numbers by hand at all.  A token names a candidate, a quantity and an optional scope; it is
resolved against the evidence CSVs at generation time, and an unresolved token is a hard error
rather than a blank.

    {R1:rho}            median over all of R1's cells
    {R1:rho@h1}         median over R1's +1y cells
    {R1:rho@FWD}        median over R1's forward cells
    {R1:gain_ci@FWD,h1} the interval, forwards at +1y
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import _mv as M

TOKEN = re.compile(r'\{([A-Z]+\d+):([a-z_0-9]+%?)(?:@([A-Za-z0-9,]+))?\}')
HORIZON = {'h1': 1, 'h2': 2, 'h3': 3}

#  Quantities that can genuinely be negative and are therefore printed with an explicit sign.
#  Everything else is a share, a count or a proportion and is printed unsigned.
SIGNED = {'rho', 'rho_component', 'rho_best_component', 'rho_nearest', 'gain', 'gain_lo',
          'gain_hi', 'partial_age_value', 'tau_b', 'curvature', 'dcor', 'slope_future_on_current',
          'pearson_level_target', 'rho_level_target'}


class Evidence(object):
    """One candidate table, addressed by (id, quantity, scope)."""

    def __init__(self, frame, idcol='id'):
        self.f = frame
        self.idcol = idcol
        self.unresolved = []

    def rows(self, cid, scope):
        """Rows for this candidate under this scope, or None when the frame cannot express it.

        Returning None rather than ignoring the scope matters: several of these tables are +1y
        only and have no `horizon` column, and silently dropping `@h1` would hand back a figure
        averaged over three horizons under a label that says one.  None lets the next source try.
        """
        if self.idcol not in self.f.columns:
            return None
        f = self.f[self.f[self.idcol] == cid]
        for part in (scope or '').split(','):
            part = part.strip()
            if not part:
                continue
            col = 'horizon' if part in HORIZON else 'pos'
            if col not in f.columns:
                return None
            f = f[f[col] == (HORIZON[part] if col == 'horizon' else part)]
        return f

    def value(self, cid, quant, scope):
        f = self.rows(cid, scope)
        if f is None or f.empty:
            return None
        #  derived quantities first, then plain columns
        if quant == 'gain_ci':
            lo, hi = f.gain_lo.median(), f.gain_hi.median()
            if not np.isfinite(lo) or not np.isfinite(hi):
                return None
            return '[%+.3f, %+.3f]' % (lo, hi)
        if quant == 'rho_range':
            v = f['rho'].dropna()
            return None if v.empty else '%+.3f to %+.3f' % (v.min(), v.max())
        if quant == 'absrho_range':
            v = f['rho'].abs().dropna()
            return None if v.empty else '%.3f to %.3f' % (v.min(), v.max())
        if quant == 'partial_range':
            v = f['partial_age_value'].dropna()
            return None if v.empty else '%+.3f to %+.3f' % (v.min(), v.max())
        if quant == 'cells_above':
            return '%d' % int(f.gain_excludes_zero_above.sum())
        if quant == 'cells_below':
            return '%d' % int(f.gain_below_zero.sum())
        if quant == 'cells':
            return '%d' % len(f)
        if quant == 'positions':
            return ', '.join(sorted(f.pos.unique()))
        if quant.endswith('%'):
            base = quant[:-1]
            if base not in f.columns:
                return None
            v = f[base].median()
            return None if not np.isfinite(v) else '%.1f%%' % (100 * v)
        if quant not in f.columns:
            return None
        v = f[quant]
        if v.dtype == object:
            vv = v.dropna()
            return None if vv.empty else str(vv.mode().iloc[0])
        v = v.median()
        if not np.isfinite(v):
            return None
        if quant in ('n', 'n_common', 'rows_all', 'rows_target'):
            return '%.0f' % v
        #  A share, a coverage or a discordant proportion cannot be negative, and printing it as
        #  '+0.2414' reads as a correlation.  Only the quantities that genuinely carry a sign get
        #  the signed format.
        return ('%+.4f' if quant in SIGNED else '%.4f') % v

    def fill(self, text):
        def sub(m):
            cid, quant, scope = m.group(1), m.group(2), m.group(3)
            got = self.value(cid, quant, scope)
            if got is None:
                self.unresolved.append(m.group(0))
                return m.group(0)
            return got
        return TOKEN.sub(sub, text)


def write(path, lines):
    doc = ('\n'.join(lines) + '\n').replace(' -- ', ' — ')
    full = os.path.join(M.EDA, path)
    with open(full, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    return full
