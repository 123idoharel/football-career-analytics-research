# -*- coding: utf-8 -*-
"""The eight frozen pipelines and the ONE fit entry point.  PLAN 10, 11.3."""
import os

os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL', '3')
os.environ.setdefault('CUDA_VISIBLE_DEVICES', '-1')

import numpy as np
from imblearn.over_sampling import SMOTE
from imblearn.pipeline import Pipeline as ImbPipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.utils.class_weight import compute_sample_weight
from xgboost import XGBClassifier

from selector import AnovaCorrSelector

SEED = 42
# WR-1 evidence hook: records what the final XGB estimator was actually fitted with.
XGB_WEIGHT_CAPTURE = []
# WR-2 evidence hook: records the sample_weight the underlying Keras model received.
KERAS_WEIGHT_CAPTURE = []


class RecordingXGB(XGBClassifier):
    """Identical to XGBClassifier, but records the sample_weight it is fitted with.

    Used so WR-1 can assert on the weights the estimator ACTUALLY received rather
    than on the weights we believe we routed.
    """

    def fit(self, X, y, **kw):
        # Bounded to the MOST RECENT fit only. WR-1/WR-2 read [-1], so behaviour is
        # unchanged, and over E08's ~300k fits an unbounded list would consume
        # hundreds of MB. The captured value is write-only evidence: it is never read
        # during a fit and never passed to any estimator, so it cannot affect results.
        del XGB_WEIGHT_CAPTURE[:]
        XGB_WEIGHT_CAPTURE.append(
            None if kw.get('sample_weight') is None
            else np.asarray(kw['sample_weight'], dtype=float).copy())
        return super().fit(X, y, **kw)


def _keras_model(meta, hidden_layers, activation):
    """create_model of nnet.ipynb, verbatim.  PLAN 12.4."""
    import keras
    n_in = meta['n_features_in_']
    m = keras.Sequential()
    m.add(keras.layers.Input(shape=(n_in,)))
    for i, u in enumerate(hidden_layers):
        m.add(keras.layers.Dense(u, activation=activation))
    m.add(keras.layers.Dense(3, activation='softmax'))
    m.compile(loss='sparse_categorical_crossentropy', optimizer='adam',
              metrics=['accuracy'])
    _orig = m.fit

    def _recording_fit(*a, **k):
        del KERAS_WEIGHT_CAPTURE[:]          # bounded; see RecordingXGB.fit
        KERAS_WEIGHT_CAPTURE.append(
            None if k.get('sample_weight') is None
            else np.asarray(k['sample_weight'], dtype=float).copy())
        return _orig(*a, **k)

    m.fit = _recording_fit
    return m


def make_estimator(algo, cfg, weighting):
    if algo == 'LOGREG':
        return LogisticRegression(
            C=cfg['C'], penalty='l2', solver='lbfgs', max_iter=1000,
            random_state=SEED,
            class_weight='balanced' if weighting else None)
    if algo == 'RF':
        return RandomForestClassifier(
            n_estimators=cfg['n_estimators'], max_depth=cfg['max_depth'],
            min_samples_split=cfg['min_samples_split'],
            min_samples_leaf=cfg['min_samples_leaf'],
            max_leaf_nodes=cfg['max_leaf_nodes'],
            criterion='gini', bootstrap=True, max_features='sqrt',
            random_state=SEED, n_jobs=-1,
            class_weight='balanced' if weighting else None)
    if algo == 'XGB':
        # no class_weight exists; the weighting arm injects model__sample_weight
        return RecordingXGB(
            n_estimators=cfg['n_estimators'], learning_rate=cfg['learning_rate'],
            max_depth=cfg['max_depth'], subsample=cfg['subsample'],
            eval_metric='mlogloss', random_state=SEED, n_jobs=-1)
    if algo == 'MLP':
        from scikeras.wrappers import KerasClassifier
        return KerasClassifier(
            model=_keras_model,
            hidden_layers=cfg['hidden_layers'], activation=cfg['activation'],
            batch_size=cfg['batch_size'], epochs=cfg['epochs'], verbose=0,
            random_state=SEED,
            # PLAN 11.3: class_weight is a CONSTRUCTOR argument, never a fit kwarg.
            class_weight='balanced' if weighting else None)
    raise ValueError(algo)


def build_pipeline(algo, cfg, imbalance, k_neighbors, feature_names):
    """The eight frozen step lists.  PLAN 10.  Step name 'model' is frozen,
    because the XGB routing key model__sample_weight depends on it."""
    weighting = (imbalance == 'weight')
    steps = [('impute', SimpleImputer(strategy='median', keep_empty_features=True)),
             ('select', AnovaCorrSelector(feature_names=feature_names))]
    if imbalance == 'smote':
        steps.append(('smote', SMOTE(random_state=SEED, k_neighbors=k_neighbors)))
    if algo in ('LOGREG', 'MLP'):
        steps.append(('scale', StandardScaler()))      # trees are NOT scaled
    steps.append(('model', make_estimator(algo, cfg, weighting)))
    return ImbPipeline(steps)


def fit_pipeline(pipe, X_fit, y_fit, algo, imbalance):
    """The ONE fit entry point.  PLAN 11.3.  pipe.fit is never called elsewhere."""
    if imbalance == 'smote':
        return pipe.fit(X_fit, y_fit)                  # no weights, ever
    if algo == 'XGB':
        w = compute_sample_weight('balanced', y_fit)   # from THIS fit subset only
        return pipe.fit(X_fit, y_fit, model__sample_weight=w)
    # LOGREG / RF / MLP: 'balanced' is already on the estimator and the library
    # recomputes it from the y it receives, so no routing is required.
    return pipe.fit(X_fit, y_fit)


def transform_preprocessing(pipe, X):
    """Apply the fitted DETERMINISTIC preprocessing steps in pipeline order,
    SKIPPING the resampler.  PLAN 17.1.

    `pipe[:-1].transform(X)` CANNOT be used: a resampler is not a transformer, so a
    slice containing SMOTE exposes no `transform` and raises AttributeError. imblearn
    inactivates resamplers inside `Pipeline.transform`, but only on the full pipeline,
    not on an arbitrary slice.  This helper is what PLAN 17.1 actually describes:
    imputer -> selector -> scaler, with the resampler skipped.
    """
    Z = X
    for name, step in pipe.steps[:-1]:
        if hasattr(step, 'fit_resample'):      # a sampler - inert at transform time
            continue
        Z = step.transform(Z)
    return Z


# one cheap-but-faithful configuration per algorithm, for MACHINERY TESTING ONLY.
# No grid is searched at E06 and no research result is produced.
TEST_CFG = {
    'LOGREG': {'C': 1.0},
    'RF': {'n_estimators': 100, 'max_depth': 10, 'min_samples_split': 2,
           'min_samples_leaf': 1, 'max_leaf_nodes': 10},
    'XGB': {'n_estimators': 100, 'learning_rate': 0.1, 'max_depth': 3,
            'subsample': 0.8},
    'MLP': {'hidden_layers': [64], 'activation': 'relu', 'batch_size': 32,
            'epochs': 100},
}
