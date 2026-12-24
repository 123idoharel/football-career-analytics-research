import json, os, re
BASE = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
FE = os.path.join(BASE, 'research', 'academic_research', 'full_research', 'feature_engineering')
SETS = json.load(open(os.path.join(FE, 'measurement', 'revision9', 'p04_sets.json'),
                      encoding='utf-8'))['SET']
NEW = {k: set(SETS[k]) for k in ('GK', 'DEF', 'MID', 'FWD')}

src = open(os.path.join(BASE, 'research', 'academic_research', 'scripts',
                        'build_pre_model_raw_datasets.py'), encoding='utf-8').read()
ns = {}
blk = src[src.index('POOLS = {'):src.index("# --- frozen professional development sets")]
exec(blk, ns)
OLD = {k: set(v) for k, v in ns['POOLS'].items()}

print('=' * 92)
print('ORIGINAL (preliminary study) vs CURRENT (Stage 1 approved) professional metric sets')
print('=' * 92)
for p in ('GK', 'DEF', 'MID', 'FWD'):
    o, n = OLD[p], NEW[p]
    print('\n%s   original %d -> current %d   (+%d)' % (p, len(o), len(n), len(n) - len(o)))
    kept = sorted(o & n); gone = sorted(o - n); add = sorted(n - o)
    print('  carried over verbatim : %d' % len(kept))
    print('  original NOT in current: %d  %s' % (len(gone), gone))
    print('  new in current         : %d' % len(add))
print('\n' + '=' * 92)
print('EVERY original metric that is NOT in the current set, per position')
print('=' * 92)
allnew = set().union(*NEW.values())
for p in ('GK', 'DEF', 'MID', 'FWD'):
    for m in sorted(OLD[p] - NEW[p]):
        where = [q for q in NEW if m in NEW[q]]
        print('  %-4s %-42s present in current sets for: %s' % (p, m, where or 'NONE'))
print('\n' + '=' * 92)
print('THE NEW METRICS, per position')
print('=' * 92)
for p in ('GK', 'DEF', 'MID', 'FWD'):
    add = sorted(NEW[p] - OLD[p])
    print('\n--- %s  (+%d) ---' % (p, len(add)))
    for i in range(0, len(add), 2):
        print('    ' + '   |   '.join('%-40s' % x for x in add[i:i + 2]))
print('\n' + '=' * 92)
print('distinct names: original %d, current %d' % (len(set().union(*OLD.values())), len(allnew)))
