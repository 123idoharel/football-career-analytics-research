# -*- coding: utf-8 -*-
"""
gtax -- the professional-metric taxonomy used to report retention by category.

Kept in a module of its own so the sensitivity scripts share one definition and none of
them has to execute another as an import side effect.  The rules are ORDERED: the first
match wins, so the specific patterns precede the general ones.  Callers assert that every
metric matches exactly one category rather than letting an "other" bucket absorb what the
taxonomy failed to classify.
"""
import re


PRO_RULES = [
    ('goalkeeping', r'conceded goals|prevented goals|save rate|shots against|xg against|'
                    r'exits per|clean_sheet|received as gk'),
    ('discipline', r'fouls|yellow card|red card'),
    ('finishing', r'^shots per|shots on target|^goals per|non-penalty goals|head goals|'
                  r'goal conversion|^xg per|touches in box|penalt'),
    ('chance creation', r'assist|^xa per|key passes|deep complet|cross|smart pass|through pass|'
                        r'passes to penalty area|goalie box'),
    ('progression and carrying', r'progressive|dribble|acceleration|offensive duels|'
                                 r'successful attacking actions'),
    ('defending', r'interception|sliding tackle|shots blocked|defensive duels|'
                  r'successful defensive actions'),
    ('duels and aerial', r'^duels|aerial duels'),
    ('passing', r'pass'),
]


def pro_category(metric):
    m = str(metric).lower()
    for name, pat in PRO_RULES:
        if re.search(pat, m):
            return name
    return None


