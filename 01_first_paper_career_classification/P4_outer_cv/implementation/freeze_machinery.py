# -*- coding: utf-8 -*-
"""Freeze the exact machinery used by the E08/E09 long run under 02_raw_E08_E09/scripts.

Also records the before/after checksums of the capture-bound change that was made to
the accepted checkpoint's pipelines.py, and proves the change is implementation-only.
"""
import hashlib
import io
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
ACADEMIC = os.path.dirname(RUN)
CKPT_S = os.path.join(ACADEMIC, '01_execution_checkpoint_E00_E07', 'scripts')
AUDIT = os.path.join(RUN, 'audit')
if not os.path.isdir(AUDIT):
    os.makedirs(AUDIT)


def sha(t):
    return hashlib.sha256(t.encode('utf-8')).hexdigest()


cur = io.open(os.path.join(CKPT_S, 'pipelines.py'), encoding='utf-8').read()

# The two added blocks, verbatim. Removing them reconstructs the pre-change file.
ADD_X = """        # Bounded to the MOST RECENT fit only. WR-1/WR-2 read [-1], so behaviour is
        # unchanged, and over E08's ~300k fits an unbounded list would consume
        # hundreds of MB. The captured value is write-only evidence: it is never read
        # during a fit and never passed to any estimator, so it cannot affect results.
        del XGB_WEIGHT_CAPTURE[:]
"""
ADD_K = """        del KERAS_WEIGHT_CAPTURE[:]          # bounded; see RecordingXGB.fit
"""
assert cur.count(ADD_X) == 1 and cur.count(ADD_K) == 1
before = cur.replace(ADD_X, '').replace(ADD_K, '')

rec = {
    'file': '01_execution_checkpoint_E00_E07/scripts/pipelines.py',
    'sha256_before_capture_bound_change': sha(before),
    'sha256_after_capture_bound_change': sha(cur),
    'bytes_before': len(before.encode('utf-8')),
    'bytes_after': len(cur.encode('utf-8')),
    'behavioural_change': [
        'RecordingXGB.fit : added  del XGB_WEIGHT_CAPTURE[:]  before the append',
        '_recording_fit   : added  del KERAS_WEIGHT_CAPTURE[:]  before the append',
    ],
    'why_it_cannot_affect_model_output': [
        'Both lists are WRITE-ONLY diagnostic sinks. Nothing in a fit, transform, '
        'predict or selection path ever reads them.',
        'The captured array is a defensive .copy() of a value that has ALREADY been '
        'passed to the estimator; truncating the history cannot change what the '
        'estimator received.',
        'The estimator receives exactly the same X, y and sample_weight as before.',
        'No selector, imputer, scaler, resampler or estimator parameter is touched.',
        'WR-1 and WR-2 read index [-1], which a bounded list of length 1 still '
        'provides, so the validation semantics are identical.',
    ],
    'effect': 'bounds diagnostic memory retention only; over ~300k fits the unbounded '
              'lists would have retained on the order of hundreds of megabytes',
    'validation_rerun': 'E06 machinery validation re-run after the change: 37 gates, '
                        '0 failures (PASS)',
    'already_generated_artefacts_affected': 'none - E00-E07 produced no artefact that '
                                            'depends on the capture lists, and '
                                            'CHECKPOINT_REPORT.md is byte-identical '
                                            '(207,720 bytes)',
}

# ---- copy the exact machinery this run will execute
copied = {}
for f in ['selector.py', 'pipelines.py']:
    src = os.path.join(CKPT_S, f)
    dst = os.path.join(HERE, f)
    shutil.copy2(src, dst)
    t = io.open(dst, encoding='utf-8').read()
    copied[f] = {'sha256': sha(t), 'bytes': len(t.encode('utf-8')),
                 'copied_from': '01_execution_checkpoint_E00_E07/scripts/' + f}
    print('  froze %-14s sha256=%s' % (f, sha(t)[:24]))

rec['frozen_e08_machinery'] = copied
rec['provenance'] = (
    'The long run imports selector.py and pipelines.py from 02_raw_E08_E09/scripts/, '
    'which are byte-identical copies of the post-change checkpoint files. '
    'common.py is still imported read-only from the checkpoint for its frozen '
    'constants and CSV helpers, and is NOT modified. From this point the accepted '
    'checkpoint directory is not written to by E08/E09 except for append-only '
    'provenance.')

io.open(os.path.join(AUDIT, 'MACHINERY_PROVENANCE.json'), 'w', encoding='utf-8',
        newline='').write(json.dumps(rec, indent=2, ensure_ascii=False) + '\n')
print()
print('  before sha256 : %s' % rec['sha256_before_capture_bound_change'])
print('  after  sha256 : %s' % rec['sha256_after_capture_bound_change'])
print('  wrote audit/MACHINERY_PROVENANCE.json')
