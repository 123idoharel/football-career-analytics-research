# -*- coding: utf-8 -*-
"""INVESTIGATION 16 (brief section 10) - the destination positional distribution, reconciled.

Section F.4 reports GK 9,613 / DEF 44,387 / MID 42,146 / FWD 29,571 = 125,717 while the datasets hold
101,284. The brief requires the two to be compared on IDENTICAL populations, with the mapping change
separated from the population change, and forbids adopting the operational mapping to reproduce the
historical counts.

Both distributions are therefore recomputed here under the approved academic mapping (section 2.5)
alone, on each candidate population in turn, so the only thing that varies is the population.

Writes investigation/out/i16_*.csv
"""
import os, sys, json, collections
import pandas as pd, numpy as np

ROOT = r"C:\Users\idoha\OneDrive\שולחן העבודה\עבודות סמסטר ד'\סדנת הכנה לפרוייקט\Full Project\Final Data"
STG  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE = os.path.join(STG, 'data', '_core')
OUT  = os.path.join(STG, 'investigation', 'out')
def P(*a): print(*a); sys.stdout.flush()
def F(n): return format(int(n), ',')

DEFS = set('CB LCB RCB LCB3 RCB3 LB RB LB5 RB5 LWB RWB'.split())
MIDS = set('DMF LDMF RDMF CMF LCMF RCMF LCMF3 RCMF3 RMF LMF AMF LAMF RAMF'.split())
FWDS = set('LW RW LWF RWF CF SS'.split())
def coarse(p):
    """the approved academic mapping, section 2.5 - unchanged"""
    if p is None or (isinstance(p, float) and np.isnan(p)): return None
    t = str(p).split(',')[0].strip()
    if t == 'GK': return 'GK'
    if t in DEFS: return 'DEF'
    if t in MIDS: return 'MID'
    if t in FWDS: return 'FWD'
    return None

A = pd.read_parquet(os.path.join(CORE, 's07_arrivals.parquet'))
E = pd.read_parquet(os.path.join(CORE, 's02_player_seasons.parquet'),
                    columns=['pid', 'season', 'pos'])
S = pd.read_parquet(os.path.join(CORE, 's01_spells.parquet'),
                    columns=['pid', 'season', 'minutes', 'pos_primary', 'pos_list'])

# position resolved two ways, both under the SAME approved mapping:
#   (a) from the eligible player-season panel - only defined where the source season is eligible
#   (b) from the spell layer directly - defined wherever the player has any in-scope spell
POS_PANEL = dict(zip(zip(E.pid, E.season), E.pos))
S = S.sort_values('minutes', ascending=False).drop_duplicates(['pid', 'season'])
S['pc'] = S.pos_primary.map(coarse).fillna(S.pos_list.map(coarse))
POS_SPELL = dict(zip(zip(S.pid, S.season), S.pc))

def dist(sub, lab, src, pub=None):
    pp = [src.get((p, s)) for p, s in zip(sub.pid, sub.season_s)]
    c = collections.Counter([x for x in pp if x])
    tot = sum(c.values())
    P("  %-44s GK %6s  DEF %7s  MID %7s  FWD %7s  resolved %8s  unresolved %6s"
      % (lab, F(c.get('GK', 0)), F(c.get('DEF', 0)), F(c.get('MID', 0)), F(c.get('FWD', 0)),
         F(tot), F(len(sub) - tot)))
    return dict(population=lab, GK=c.get('GK', 0), DEF=c.get('DEF', 0), MID=c.get('MID', 0),
                FWD=c.get('FWD', 0), resolved=tot, unresolved=len(sub) - tot,
                rows=len(sub), published_total=pub)

P("\n=== section F.4 reports GK 9,613 / DEF 44,387 / MID 42,146 / FWD 29,571 = 125,717 ===")
P("\n--- position from the ELIGIBLE PLAYER-SEASON PANEL (what the datasets use) ---")
rows = [
    dist(A[A.gap <= 1], 'gap <= 1, no eligibility requirement', POS_PANEL, 125719),
    dist(A[(A.gap <= 1) & A.src_season_eligible], 'gap <= 1 and an eligible source season',
         POS_PANEL),
    dist(A[A.in_primary_dataset], 'admitted to the datasets (reading A)', POS_PANEL, 101284),
]
P("\n--- position from the SPELL LAYER, same approved mapping ---")
rows += [
    dist(A[A.gap <= 1], 'gap <= 1, no eligibility requirement', POS_SPELL, 125719),
    dist(A[(A.gap <= 1) & A.src_season_eligible], 'gap <= 1 and an eligible source season',
         POS_SPELL),
    dist(A[A.in_primary_dataset], 'admitted to the datasets (reading A)', POS_SPELL, 101284),
]
T = pd.DataFrame(rows)
T.to_csv(os.path.join(OUT, 'i16_position_distributions.csv'), index=False, encoding='utf-8-sig')

# do the two resolutions ever disagree?
sub = A[A.gap <= 1]
pa = [POS_PANEL.get((p, s)) for p, s in zip(sub.pid, sub.season_s)]
ps = [POS_SPELL.get((p, s)) for p, s in zip(sub.pid, sub.season_s)]
both = [(a, b) for a, b in zip(pa, ps) if a and b]
P("\n  arrivals where both resolutions are defined: %s" % F(len(both)))
P("  of those, disagreeing: %s" % F(sum(1 for a, b in both if a != b)))
P("  arrivals the panel cannot position but the spell layer can: %s"
  % F(sum(1 for a, b in zip(pa, ps) if not a and b)))

# ---------------------------------------------------------------- prediction-time position
P("\n=== how the prediction-time position is determined ===")
P("  The positional dataset is chosen by the position of the SOURCE season - the last season")
P("  observed before the transfer - under the approved section 2.5 mapping. No destination-side")
P("  information takes part in the choice. Verified:")
AD = A[A.in_primary_dataset]
bad = 0
for pos in ('GK', 'DEF', 'MID', 'FWD'):
    for hist in ('single', 'multi'):
        f = os.path.join(STG, 'data', 'destination_performance', '%s_%s.parquet' % (pos, hist))
        if not os.path.exists(f): continue
        d = pd.read_parquet(f, columns=['pid', 'season_s', 'season_d'])
        got = [POS_PANEL.get((p, s)) for p, s in zip(d.pid, d.season_s)]
        n = sum(1 for g in got if g != pos)
        bad += n
        P("    %-4s %-7s rows %7s   whose SOURCE-season position is not %s: %s"
          % (pos, hist, F(len(d)), pos, F(n)))
P("  total mismatches: %s" % F(bad))
# is the target SET selected using information available at the cutoff?
P("\n  the metric set the target is measured in is the SOURCE-season position's set, so the")
P("  target's own column list is fixed by cutoff-time information alone.")
