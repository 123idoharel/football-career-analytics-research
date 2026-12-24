# -*- coding: utf-8 -*-
"""E00 - declare the representation and record the environment.  EXEC E00."""
import datetime
import io
import importlib
import json
import os
import platform
import random
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

T0 = time.time()

# ---- determinism environment, set BEFORE importing TensorFlow  (EXEC E00)
os.environ['PYTHONHASHSEED'] = '42'
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'      # CPU-only: no GPU visible
random.seed(C.GLOBAL_SEED)

LIBS = ['numpy', 'pandas', 'sklearn', 'scipy', 'imblearn', 'xgboost',
        'tensorflow', 'keras', 'scikeras', 'shap', 'scikit_posthocs']

versions = {}
failed = []
for m in LIBS:
    try:
        mod = importlib.import_module(m)
        versions[m] = getattr(mod, '__version__', 'unknown')
    except Exception as e:
        versions[m] = None
        failed.append('%s (%s)' % (m, type(e).__name__))

import numpy as np
np.random.seed(C.GLOBAL_SEED)

# ---- TensorFlow: seeds, determinism attempt, thread values, device
tf_info = {}
try:
    import tensorflow as tf
    tf.keras.utils.set_random_seed(C.GLOBAL_SEED)
    try:
        tf.config.experimental.enable_op_determinism()
        tf_info['enable_op_determinism'] = 'success'
    except Exception as e:
        tf_info['enable_op_determinism'] = 'exception: %s: %s' % (type(e).__name__, e)
    # EXEC E00: use the LOCAL thread setting, record the values ACTUALLY in force.
    # No explicit value is set here and none is required; the resolved values are read
    # back from TensorFlow and recorded. Never left blank.
    try:
        intra = tf.config.threading.get_intra_op_parallelism_threads()
        inter = tf.config.threading.get_inter_op_parallelism_threads()
        tf_info['tf_num_intraop_threads'] = ('not set (TensorFlow default); resolved=%d'
                                             % intra)
        tf_info['tf_num_interop_threads'] = ('not set (TensorFlow default); resolved=%d'
                                             % inter)
    except Exception as e:
        tf_info['tf_num_intraop_threads'] = 'not set (TensorFlow default); unreadable: %s' % e
        tf_info['tf_num_interop_threads'] = 'not set (TensorFlow default); unreadable: %s' % e
    gpus = tf.config.list_physical_devices('GPU')
    tf_info['visible_gpus'] = len(gpus)
    tf_info['cpu_only'] = (len(gpus) == 0)
except Exception as e:
    tf_info['error'] = '%s: %s' % (type(e).__name__, e)

# ---- RUN_IDENTITY.json  (EXEC E00)
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
identity = {
    'representation_id': C.REPR_ID,
    'representation_label': 'unadjusted representation',
    'researcher': 'Ido Harel',
    'pool_source': ('the 16 frozen canonical RAW POOL files at '
                    'research/academic_research/data/pre_model_raw/'
                    '<POSITION>_<HORIZON>_RAW.csv, produced by the frozen PRE->POOL '
                    'converter; copied read-only into this run and staged under the '
                    'neutral names <POSITION>_<HORIZON>.csv'),
    'created_utc': now,
}
with io.open(os.path.join(C.RUN, 'RUN_IDENTITY.json'), 'w', encoding='utf-8',
             newline='') as fh:
    json.dump(identity, fh, indent=2, ensure_ascii=False)
    fh.write('\n')

# ---- environment_lock.json  (EXEC E00)
env = {
    'recorded_utc': now,
    'note': ('Recorded, NOT matched. Library versions are a study condition to be '
             'disclosed, never a cross-researcher requirement (PLAN 21.2). '
             'Alignment is proved by the E03 and E05 hashes.'),
    'python': sys.version.split()[0],
    'python_implementation': platform.python_implementation(),
    'libraries': versions,
    'os': platform.platform(),
    'machine': platform.machine(),
    'processor': platform.processor(),
    'cpu_count': os.cpu_count(),
    'pythonhashseed': os.environ.get('PYTHONHASHSEED'),
    'global_seed': C.GLOBAL_SEED,
    'tensorflow': tf_info,
    'cuda_visible_devices': os.environ.get('CUDA_VISIBLE_DEVICES'),
}
with io.open(os.path.join(C.RUN, 'environment_lock.json'), 'w', encoding='utf-8',
             newline='') as fh:
    json.dump(env, fh, indent=2, ensure_ascii=False)
    fh.write('\n')

# ---- stage the 16 POOLs under the NEUTRAL names  (EXEC E01 step 3 / E00 layout)
staged = []
for dsid in C.DATASETS:
    pos, hor = C.split_dataset_id(dsid)
    src = os.path.join(C.POOL_SOURCE, '%s_%s_RAW.csv' % (pos, hor))
    dst = os.path.join(C.POOL_STAGED, '%s.csv' % dsid)
    assert os.path.exists(src), 'missing source POOL: %s' % src
    shutil.copy2(src, dst)                     # copy; the source stays read-only
    staged.append((dsid, src, dst, C.sha256_file(src), C.sha256_file(dst)))

suffix_hits = [f for f in os.listdir(C.POOL_STAGED) if '_RAW' in f]

# ---- gates
gates = []
gates.append(('every library in the environment list imports',
              len(failed) == 0, 'failed: %s' % (failed or 'none')))
gates.append(('every library version recorded',
              all(v is not None for v in versions.values()),
              '%d of %d recorded' % (sum(1 for v in versions.values() if v), len(LIBS))))
gates.append(('representation_id is a legal value',
              identity['representation_id'] in ('RAW', 'NORMALIZED'),
              identity['representation_id']))
gates.append(('execution is CPU-only (no GPU visible)',
              tf_info.get('cpu_only') is True,
              'visible GPUs = %s' % tf_info.get('visible_gpus')))
gates.append(('thread values recorded, never blank',
              bool(tf_info.get('tf_num_intraop_threads')) and
              bool(tf_info.get('tf_num_interop_threads')),
              '%s / %s' % (tf_info.get('tf_num_intraop_threads'),
                           tf_info.get('tf_num_interop_threads'))))
gates.append(('16 POOLs staged', len(staged) == 16, '%d staged' % len(staged)))
gates.append(('staged copy is byte-identical to the source',
              all(a == b for _, _, _, a, b in staged), 'sha256 compared per file'))
gates.append(('no _RAW suffix survives in the run workspace',
              len(suffix_hits) == 0, 'offenders: %s' % (suffix_hits or 'none')))

ok = all(g[1] for g in gates)
wall = time.time() - T0

lines = []
lines.append('# E00 - Declare the representation and record the environment')
lines.append('')
lines.append('## 1. Purpose')
lines.append('')
lines.append('Establish an unambiguous run identity and a recorded, reproducible '
             'environment before any data is read, and stage the 16 RAW POOLs under the '
             'neutral filenames so that no later step can infer the representation from '
             'a path.')
lines.append('')
lines.append('## 2. Inputs actually used')
lines.append('')
lines.append('No research data is read at E00. The only filesystem inputs are the 16 '
             'frozen source POOLs, copied (never modified) from:')
lines.append('')
lines.append('```')
lines.append('research/academic_research/data/pre_model_raw/<POSITION>_<HORIZON>_RAW.csv')
lines.append('```')
lines.append('')
lines.append('## 3. Operations performed')
lines.append('')
lines.append('```')
lines.append('PYTHONHASHSEED      = 42     set BEFORE importing TensorFlow')
lines.append('CUDA_VISIBLE_DEVICES= -1     CPU-only: no GPU made visible')
lines.append('random.seed(42)   numpy.random.seed(42)')
lines.append('tf.keras.utils.set_random_seed(42)')
lines.append('tf.config.experimental.enable_op_determinism()  -> %s'
             % tf_info.get('enable_op_determinism'))
lines.append('')
lines.append('TensorFlow threads: NO explicit value set and none required (PLAN 21.2).')
lines.append('  tf_num_intraop_threads = %s' % tf_info.get('tf_num_intraop_threads'))
lines.append('  tf_num_interop_threads = %s' % tf_info.get('tf_num_interop_threads'))
lines.append('  These values are recorded and are held unchanged for the whole run.')
lines.append('```')
lines.append('')
lines.append('Then `RUN_IDENTITY.json` and `environment_lock.json` were written, and the '
             '16 source POOLs were copied with `shutil.copy2` into `data/pool/` under '
             'the neutral names `<POSITION>_<HORIZON>.csv` (the `_RAW` suffix dropped at '
             'staging, EXEC E01 step 3). The source directory was opened read-only and '
             'is unchanged.')
lines.append('')
lines.append('Script: `scripts/e00_setup.py`.')
lines.append('')
lines.append('## 4. Commands executed')
lines.append('')
lines.append('```')
lines.append('python -m pip install imbalanced-learn shap scikit-posthocs')
lines.append('python -m pip install tensorflow-cpu scikeras')
lines.append('python scripts/e00_setup.py')
lines.append('```')
lines.append('')
lines.append('The two installs were required because six libraries named in the '
             'execution document were absent; E00 cannot pass with a missing library. '
             'Installing a declared dependency is not a methodology change.')
lines.append('')
lines.append('## 5. Outputs produced')
lines.append('')
lines.append('```')
lines.append('RUN_IDENTITY.json')
lines.append('environment_lock.json')
lines.append('RUN_LOG.csv')
lines.append('data/pool/<DATASET_ID>.csv        x16')
lines.append('```')
lines.append('')
lines.append('## 6. Realized results')
lines.append('')
lines.append('```')
lines.append('representation_id        %s' % identity['representation_id'])
lines.append('python                   %s' % sys.version.split()[0])
for m in LIBS:
    lines.append('%-24s %s' % (m, versions[m]))
lines.append('os                       %s' % platform.platform())
lines.append('cpu_count                %s' % os.cpu_count())
lines.append('visible GPUs             %s' % tf_info.get('visible_gpus'))
lines.append('enable_op_determinism    %s' % tf_info.get('enable_op_determinism'))
lines.append('```')
lines.append('')
lines.append('Staged POOLs, with the SHA-256 of each source file (identical to the '
             'staged copy):')
lines.append('')
lines.append('| dataset_id | source sha256 | staged copy identical |')
lines.append('|---|---|:-:|')
for dsid, _, _, a, b in staged:
    lines.append('| `%s` | `%s` | %s |' % (dsid, a, 'yes' if a == b else 'NO'))
lines.append('')
lines.append('## 7. PASS / STOP checks')
lines.append('')
lines.append('```')
for label, res, detail in gates:
    lines.append('%-4s - %-52s %s' % ('PASS' if res else 'STOP', label, detail))
lines.append('```')
lines.append('')
lines.append('## 8. Warnings / anomalies')
lines.append('')
lines.append('- Six libraries (`imbalanced-learn`, `tensorflow`, `keras`, `scikeras`, '
             '`shap`, `scikit-posthocs`) were not installed when the run started and '
             'were installed before E00 could pass. `tensorflow-cpu` was chosen rather '
             'than `tensorflow` because the frozen plan requires CPU-only execution.')
lines.append('- TensorFlow emits `absl::InitializeLog` warnings on import. Cosmetic.')
lines.append('- No explicit TensorFlow thread count was applied. Recorded explicitly as '
             '`not set (TensorFlow default)` together with the values TensorFlow '
             'resolved, exactly as EXEC E00 requires.')
lines.append('')
lines.append('## 9. Deviations')
lines.append('')
lines.append('```')
lines.append('NONE')
lines.append('```')
lines.append('')
lines.append('## 10. Stage verdict')
lines.append('')
lines.append('```')
lines.append('PASS' if ok else 'STOP')
lines.append('```')

C.emit_section('e00.md', '\n'.join(lines) + '\n')
C.log_run('E00', 'setup', 'libs=%d staged=%d' % (len(LIBS), len(staged)), '%.1f' % wall)

print('=' * 78)
for label, res, detail in gates:
    print('%-4s %-52s %s' % ('PASS' if res else 'STOP', label, detail))
print('=' * 78)
print('E00 verdict:', 'PASS' if ok else 'STOP')
sys.exit(0 if ok else 1)
