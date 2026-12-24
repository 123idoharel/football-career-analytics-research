# -*- coding: utf-8 -*-
"""The frozen AnovaCorrSelector.  PLAN 9.1 - 9.3, EXEC E07.

fit() is only ever given inner-train, outer-train, or the full 80%.
"""
import warnings

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_selection import f_classif
from sklearn.impute import SimpleImputer

F_THRESHOLD = 0.4        # strict >        PLAN 9.1
CORR_THRESHOLD = 0.90    # strict >        PLAN 9.2
# PLAN 9.2: the pre-registered concept-preference table is EMPTY at freeze.
CONCEPT_PAIRS = {}


class AnovaCorrSelector(BaseEstimator, TransformerMixin):
    def __init__(self, feature_names=None, f_threshold=F_THRESHOLD,
                 corr_threshold=CORR_THRESHOLD):
        self.feature_names = feature_names
        self.f_threshold = f_threshold
        self.corr_threshold = corr_threshold

    # ------------------------------------------------------------------ fit
    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y)
        n_feat = X.shape[1]
        names = (list(self.feature_names) if self.feature_names is not None
                 else ['f%03d' % j for j in range(n_feat)])

        # ---- 1. median imputation, fitted on THESE rows only.
        # keep_empty_features=True is REQUIRED: the default silently DROPS an
        # all-missing column, which would change the matrix width and desynchronise
        # the feature names.  PLAN 9.1 / 9.3.
        self.imputer_ = SimpleImputer(strategy='median', keep_empty_features=True)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            Ximp = self.imputer_.fit_transform(X)
        assert Ximp.shape[1] == n_feat, 'imputer changed the matrix width'
        assert np.all(np.isfinite(Ximp)), 'imputer produced non-finite output'
        self.n_features_in_ = n_feat

        # ---- 2. ANOVA F-test on the IMPUTED matrix
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            F, p = f_classif(Ximp, y)
        self.f_scores_ = F
        self.p_values_ = p

        self.unscoreable_ = []
        keep = []
        for j in range(n_feat):
            col = Ximp[:, j]
            if np.nanstd(col) == 0 or len(np.unique(col)) == 1:
                self.unscoreable_.append((names[j], 'unscoreable_constant'))
                continue
            if not np.isfinite(F[j]):
                self.unscoreable_.append((names[j], 'unscoreable_nonfinite'))
                continue
            if F[j] > self.f_threshold:            # STRICT >
                keep.append(j)

        self.anova_kept_ = list(keep)
        self.dropped_by_anova_ = [names[j] for j in range(n_feat)
                                  if j not in keep
                                  and names[j] not in [u[0] for u in self.unscoreable_]]

        # ---- 3. correlation pruning on the ANOVA survivors
        self.corr_log_ = []
        surv = list(keep)
        step = 0
        while len(surv) > 1:
            sub = Ximp[:, surv]
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                R = np.corrcoef(sub, rowvar=False)
            R = np.abs(np.asarray(R, dtype=float))
            np.fill_diagonal(R, 0.0)
            R[~np.isfinite(R)] = 0.0

            # enumerate the upper triangle in (idx_a, idx_b) order, then sort by
            # (-abs_r, idx_a, idx_b) so the walk is a pure function of the matrix
            # even when two pairs share an identical |r|.  EXEC E07.
            pairs = [(R[a, b], surv[a], surv[b])
                     for a in range(len(surv)) for b in range(a + 1, len(surv))]
            if not pairs:
                break
            pairs.sort(key=lambda t: (-t[0], t[1], t[2]))
            r, ja, jb = pairs[0]
            if not (r > self.corr_threshold):      # STRICT >
                break

            step += 1
            na, nb = names[ja], names[jb]
            # resolution order: CONCEPT (table empty) -> higher F -> lexicographic
            if (na, nb) in CONCEPT_PAIRS or (nb, na) in CONCEPT_PAIRS:
                raise AssertionError('concept table is empty at freeze')
            if F[ja] != F[jb]:
                reason = 'anova_higher_F'
                keep_j, drop_j = (ja, jb) if F[ja] > F[jb] else (jb, ja)
            else:
                reason = 'tie_lexicographic'
                keep_j, drop_j = (ja, jb) if na < nb else (jb, ja)

            self.corr_log_.append({
                'step': step, 'feature_a': na, 'feature_b': nb, 'abs_r': float(r),
                'F_a': float(F[ja]), 'F_b': float(F[jb]),
                'retained': names[keep_j], 'removed': names[drop_j],
                'reason_code': reason})
            surv.remove(drop_j)                     # then RECOMPUTE R, next iteration

        self.selected_idx_ = sorted(surv)           # ORIGINAL POOL column order
        self.selected_ = [names[j] for j in self.selected_idx_]
        self.dropped_by_corr_ = [d['removed'] for d in self.corr_log_]
        return self

    # ------------------------------------------------------------- transform
    def transform(self, X):
        X = np.asarray(X, dtype=float)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            Ximp = self.imputer_.transform(X)       # the STORED medians
        return Ximp[:, self.selected_idx_]

    def get_feature_names_out(self, input_features=None):
        return np.asarray(self.selected_, dtype=object)
