# -*- coding: utf-8 -*-
"""Replace the §7.3 list block of FEATURE_ENGINEERING_REVIEW.md with the freshly
generated tables. Fails loudly rather than writing a damaged file."""
import io, os, sys
SCR = os.path.dirname(os.path.abspath(__file__))
DOC = (r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט"
       r"\Full Project\Final Data\research\academic_research\full_research"
       r"\feature_engineering\FEATURE_ENGINEERING_REVIEW.md")
T = io.open(DOC, encoding='utf-8').read()
NEW = io.open(os.path.join(SCR, 'fe_lists.md'), encoding='utf-8').read().rstrip('\n')

START = '#### The goalkeeper set — 19 metrics'
END = '\n### 7.4 '
i = T.index(START)
j = T.index(END, i)
old = T[i:j]
print('replacing %d chars with %d' % (len(old), len(NEW)))
assert '| `Penalty conversion, %` |' in old
T2 = T[:i] + NEW + '\n' + T[j:]
io.open(DOC, 'w', encoding='utf-8', newline='\n').write(T2)
print('document now %d chars, %d lines' % (len(T2), T2.count('\n') + 1))
