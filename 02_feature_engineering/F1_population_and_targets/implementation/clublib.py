# -*- coding: utf-8 -*-
"""CLUBLIB - the conservative club-identity matcher (brief section 7 / D5).

One definition, imported by both the investigation scripts and the destination rebuild, so the
reported figures and the built datasets cannot diverge.

Design, following the brief:
  - identifiers and adjudicated crosswalks first, then historically valid mappings, then conservative
    normalisation;
  - a first team, its reserve side and its youth sides are DISTINCT entities and are never collapsed;
  - reserve sides competing in approved senior leagues stay eligible - they are identified, not excluded;
  - no permissive fuzzy matching. Two labels match only on an exact normalised key.

The team-level token is read as a SUFFIX, which is what the sources actually write ("Porto II",
"Getafe B", "Aldosivi Res."). Reading it anywhere in the string misreads clubs whose own name begins
with such a letter - the Danish club "B 93" is the clear case, and an earlier draft of this matcher
reduced it to "93" at reserve level.
"""
import re, unicodedata

# the team-level suffixes the sources write, longest first so "Reserves" wins over "Res"
_SUFFIX = [
    (r'RESERVES?', 'reserve'), (r'RES\.?', 'reserve'), (r'II', 'reserve'), (r'B', 'reserve'),
    (r'III', 'third'), (r'C', 'third'),
    (r'U\s?-?(\d{2})', 'U%s'), (r'SUB\s?-?(\d{2})', 'U%s'),
    (r'YOUTH', 'youth'), (r'JUVENIL', 'youth'), (r'JUNIORES', 'youth'),
]
_SUFFIX_RE = [(re.compile(r'\s' + p + r'\s*$', re.I), lab) for p, lab in _SUFFIX]
# legal-form tokens that carry no identity
_LEGAL = {'fc', 'cf', 'sc', 'ac', 'afc', 'cfc', 'cd', 'ad', 'ca', 'club', 'the', 'sv', 'tsv',
          'vfl', 'vfb', 'bsc', 'ssc', 'us', 'as', 'ss', 'as', 'nk', 'hk', 'if', 'if.', 'bk'}


def _ascii(s):
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode('ascii')


def split_level(name):
    """return (base label, team level) - level is 'first' when the label declares none"""
    s = _ascii(name).strip()
    for rx, lab in _SUFFIX_RE:
        m = rx.search(s)
        if m:
            lvl = lab % m.group(1) if '%s' in lab else lab
            return s[:m.start()].strip(), lvl
    return s, 'first'


def team_level(name):
    return split_level(name)[1]


def base_name(name):
    """the club's identity, with its team-level suffix and legal form removed"""
    s, _ = split_level(name)
    s = re.sub(r'\(.*?\)', ' ', s).lower()
    s = re.sub(r'[^a-z0-9 ]', ' ', s)
    toks = [t for t in s.split() if t not in _LEGAL]
    return ' '.join(toks) if toks else re.sub(r'[^a-z0-9]', '', s)


def club_key(name):
    """the matching key: identity PLUS declared team level, so a reserve side stays distinct"""
    lv = team_level(name)
    return base_name(name) + ('' if lv == 'first' else '|' + lv)


def same_family(a, b):
    """do two labels name teams of the same club, at any level?"""
    return base_name(a) == base_name(b)
