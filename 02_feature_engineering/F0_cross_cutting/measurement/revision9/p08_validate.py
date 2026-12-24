# -*- coding: utf-8 -*-
"""Parse the published §7.3 tables back out of FEATURE_ENGINEERING_REVIEW.md and assert
they are exactly the approved sets. Also check the document carries no withdrawn figure."""
import io, os, re, json, sys
SCR = os.path.dirname(os.path.abspath(__file__))
DOC = ("C:/Users/idoha/OneDrive/\u05e9\u05d5\u05dc\u05d7\u05df \u05d4\u05e2\u05d1\u05d5\u05d3\u05d4/"
       "\u05e2\u05d1\u05d5\u05d3\u05d5\u05ea \u05e1\u05de\u05e1\u05d8\u05e8 \u05d3'/"
       "\u05e1\u05d3\u05e0\u05ea \u05d4\u05db\u05e0\u05d4 \u05dc\u05e4\u05e8\u05d5\u05d9\u05d9\u05e7\u05d8/"
       "Full Project/Final Data/research/academic_research/full_research/"
       "feature_engineering/FEATURE_ENGINEERING_REVIEW.md")
T = io.open(DOC, encoding='utf-8').read()
J = json.load(io.open(os.path.join(SCR, 'p04_sets.json'), encoding='utf-8'))
def P(*a): print(*a); sys.stdout.flush()

def block(start, end):
    i = T.index(start); j = T.index(end, i); return T[i:j]

def names(b):
    return [m.group(1) for m in re.finditer(r'\|\s*\**`([^`]+)`\**\s*\|', b)]

gk = names(block('#### The goalkeeper set', '#### The common outfield base'))
ba = names(block('#### The common outfield base', '#### DEF and MID'))
dm = names(block('#### DEF and MID', '#### FWD —'))
fw = names(block('#### FWD —', '### 7.4'))
P("parsed: GK %d | base %d | DEF/MID extra %d | FWD extra %d" % (len(gk), len(ba), len(dm), len(fw)))
assert len(gk) == 21 and len(ba) == 66 and len(dm) == 5 and len(fw) == 2

D = {'GK': set(gk), 'DEF': set(ba) | set(dm), 'MID': set(ba) | set(dm), 'FWD': set(ba) | set(fw)}
for p in ('GK', 'DEF', 'MID', 'FWD'):
    ok = D[p] == set(J['SET'][p])
    P("%-4s published %2d  approved %2d  %s"
      % (p, len(D[p]), len(J['SET'][p]), 'MATCH' if ok else 'MISMATCH ' + str(
          D[p] ^ set(J['SET'][p]))))
    assert ok, p
P("assignments %d | distinct %d"
  % (sum(len(D[p]) for p in D), len(set().union(*D.values()))))
assert sum(len(D[p]) for p in D) == 231
assert len(set().union(*D.values())) == 81

P("\nwithdrawn figures still present?")
BAD = ['427,989', '112,610', '96,000', '960 model', '240 downstream', 'Logistic Regression',
       'Random Forest', 'Multilayer Perceptron', '= 225 slots', '19 / 70 / 70 / 66',
       'aggregation-only columns of \u00a77.8']
for b in BAD:
    n = T.count(b)
    ctx = ''
    if n:
        k = T.index(b)
        ctx = '   ...' + T[max(0, k - 60):k + 40].replace('\n', ' ')
    P("   %-34s %d%s" % (b, n, ctx))
P("\ndocument: %d chars, %d lines" % (len(T), T.count('\n') + 1))
