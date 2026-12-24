# -*- coding: utf-8 -*-
"""Shared constants and helpers for the RAW execution checkpoint E00-E07.

Every value here is quoted from the two frozen documents:
  COMPLETE_RESEARCH_PLAN.md   (PLAN)
  EXECUTION_FROM_POOLS.md     (EXEC)
Nothing is invented. Section references are given per constant.
"""
import csv
import hashlib
import io
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# ----------------------------------------------------------------- paths
RUN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACADEMIC = os.path.dirname(RUN)
POOL_SOURCE = os.path.join(ACADEMIC, 'data', 'pre_model_raw')   # read-only
POOL_STAGED = os.path.join(RUN, 'data', 'pool')
SECTIONS = os.path.join(RUN, 'report_sections')


def stage_dir(name):
    d = os.path.join(RUN, name)
    if not os.path.isdir(d):
        os.makedirs(d)
    return d


# ----------------------------------------------------------------- frozen tokens  (EXEC 0.4)
POSITIONS = ['GK', 'DEF', 'MID', 'FWD']
HORIZONS = ['RS1', 'RS1_2', 'RS1_3', 'RS1_5']
ALGOS = ['LOGREG', 'RF', 'XGB', 'MLP']
CLASSES = ['Regular', 'Elite', 'Superstar']
CLASS_ENCODING = {'Regular': 0, 'Elite': 1, 'Superstar': 2}      # PLAN 4.3, frozen
REPR_ID = 'RAW'

# the frozen dataset order: position outer, horizon inner  (EXEC 0.4)
DATASETS = ['%s_%s' % (p, h) for p in POSITIONS for h in HORIZONS]

# ----------------------------------------------------------------- frozen constants
GLOBAL_SEED = 42                 # PLAN 8.1 / Appendix B
TEST_FRACTION = 0.20             # PLAN 8.1  (float, never an integer)
INNER_VAL_FRACTION = 0.20        # PLAN 8.3
ANOVA_F_THRESHOLD = 0.4          # PLAN 9.1  strict >
CORR_THRESHOLD = 0.90            # PLAN 9.2  strict >
K_MAX = 10                       # PLAN 8.2
SMOTE_K_DEFAULT = 5              # PLAN 11.1

# ----------------------------------------------------------------- the audit block  (PLAN 6)
AUDIT_BASE = ['wyscout_id', 'player', 'pos_horizon', 'pos_dominant_share',
              'pos_label_mismatch', 'mv_observed_horizon', 'rs1_calendar_year']
AUDIT_EXTRA = {'RS1': [],
               'RS1_2': ['rs2_calendar_year'],
               'RS1_3': ['rs2_calendar_year', 'rs3_calendar_year'],
               'RS1_5': ['rs2_calendar_year', 'rs3_calendar_year',
                         'rs4_calendar_year', 'rs5_calendar_year']}
AUDIT_WIDTH = {'RS1': 7, 'RS1_2': 8, 'RS1_3': 9, 'RS1_5': 11}
TARGET = 'final_class'
INVARIANTS = ['wyscout_id', 'pos_horizon', 'final_class']        # PLAN 7.2

# expected candidate counts per position  (PLAN 6)
CANDIDATE_COUNT = {'GK': 30, 'DEF': 40, 'MID': 41, 'FWD': 39}

# expected frozen population  (PLAN 4.3)
EXPECTED_N = 2101
EXPECTED_CLASS_N = {'Regular': 1653, 'Elite': 374, 'Superstar': 74}


def audit_block(horizon):
    return AUDIT_BASE + AUDIT_EXTRA[horizon]


def split_dataset_id(dsid):
    """'DEF_RS1_3' -> ('DEF', 'RS1_3')"""
    pos, rest = dsid.split('_', 1)
    return pos, rest


# ----------------------------------------------------------------- IO
def read_pool(path):
    """Read a POOL csv with a REAL csv parser (EXEC E01).

    Candidate feature names contain commas - e.g. 'Accurate passes, %' - so a
    manual split on ',' would shatter them. csv.DictReader is used throughout.
    Returns (header_list, list_of_dict_rows).
    """
    with io.open(path, encoding='utf-8-sig', newline='') as fh:
        rdr = csv.reader(fh)
        header = next(rdr)
        rows = [dict(zip(header, r)) for r in rdr]
    return header, rows


def write_csv(path, header, rows):
    """rows is a list of dicts or a list of lists."""
    with io.open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(header)
        for r in rows:
            if isinstance(r, dict):
                w.writerow([r.get(c, '') for c in header])
            else:
                w.writerow(r)


# ----------------------------------------------------------------- canonical order (EXEC E02a)
def canonical_sort(rows):
    """Ascending by wyscout_id as a SIGNED INTEGER, stable.

    wyscout_id MAY BE NEGATIVE, so a text sort would differ. Verified in EXEC E02a.
    """
    return sorted(rows, key=lambda r: int(r['wyscout_id']))


def canonical_ids(ids):
    return sorted(ids, key=lambda v: int(v))


# ----------------------------------------------------------------- hashing (EXEC E03, E05)
def sha256_text(payload):
    """UTF-8, no trailing newline added here - caller controls the exact payload."""
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with io.open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def join_lines(lines):
    """Rows joined by \\n with NO trailing newline (EXEC E03 serialization)."""
    return '\n'.join(lines)


# ----------------------------------------------------------------- numeric helpers
def to_float(v):
    if v is None:
        return None
    v = v.strip()
    if v == '' or v.upper() in ('NA', 'NAN', 'NONE', 'NULL'):
        return None
    try:
        return float(v)
    except ValueError:
        return None


def mean(xs):
    return sum(xs) / float(len(xs)) if xs else None


def median(xs):
    if not xs:
        return None
    s = sorted(xs)
    n = len(s)
    m = n // 2
    return s[m] if n % 2 else (s[m - 1] + s[m]) / 2.0


def sd(xs):
    """Sample standard deviation, ddof=1 (EXEC E01 field 8)."""
    n = len(xs)
    if n < 2:
        return None
    mu = mean(xs)
    return (sum((x - mu) ** 2 for x in xs) / float(n - 1)) ** 0.5


# ----------------------------------------------------------------- report sections
def emit_section(name, text):
    if not os.path.isdir(SECTIONS):
        os.makedirs(SECTIONS)
    p = os.path.join(SECTIONS, name)
    with io.open(p, 'w', encoding='utf-8', newline='') as fh:
        fh.write(text)
    print('[section] %s' % p)


def log_run(step, action, detail, wall=''):
    """Append to RUN_LOG.csv (EXEC E00)."""
    import datetime
    p = os.path.join(RUN, 'RUN_LOG.csv')
    new = not os.path.exists(p)
    with io.open(p, 'a', encoding='utf-8', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        if new:
            w.writerow(['utc', 'step', 'action', 'detail', 'wall_seconds'])
        w.writerow([datetime.datetime.now(datetime.timezone.utc)
                    .strftime('%Y-%m-%dT%H:%M:%SZ'), step, action, detail, wall])
