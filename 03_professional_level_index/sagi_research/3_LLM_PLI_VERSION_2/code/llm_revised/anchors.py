"""DRAFT. Reference players that give the 0-100 scale its meaning.

Official source of scores: PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1.xlsx (112 players: 95 of the first set + 17 replacements).
Player IDs come from a private file and are used only to look up statistics and to keep references out of the evaluation.
No classical score is read. Nothing that names a player, club, competition or season is written into the prompt.
"""
import pandas as pd
from openpyxl import load_workbook

from common import C, load_population
from reference import LOW_ATT, NO_ATT, attempts
from roles import GROUP_ROLES, LABEL, LOWER_BETTER, PRIORITY, ROLE_NAME, main_role
import prompts as OLD

ROOT = C.PLI.parent
R1 = ROOT / "PL_LLM_DEVELOPMENT_STEP/3.1/RATING_R1.xlsx"
IDS = ROOT / "REFERENCE_PLAYERS_R1_PLUS_TOP16/PRIVATE/REFERENCE_SET_112.csv"
V3 = [ROOT / f"PL_EVALUATION_SAMPLE_V3/{f}.csv" for f in ("SCORING_KEYS_NO_NAMES", "BALLON_DOR_SAMPLE")]     # the second holds a few more players


def load(pop=None):
    wb = load_workbook(R1, data_only=True)
    rows = [(wb[g].cell(3, c).value, g, wb[g].cell(1, c).value) for g in GROUP_ROLES for c in range(2, wb[g].max_column + 1) if wb[g].cell(3, c).value]
    d = pd.DataFrame(rows, columns=["ref_code", "sheet", "score"])
    d["score"] = pd.to_numeric(d.score)
    assert d.ref_code.is_unique and d.score.between(0, 100).all(), "every reference player needs a score from 0 to 100"
    p = (load_population() if pop is None else pop).copy()
    p["season"] = p.season.astype(int)
    d = d.merge(pd.read_csv(IDS, encoding="utf-8-sig")[["ref_code", "pid", "season"]], on="ref_code", validate="1:1").merge(p, on=["pid", "season"], validate="1:1")
    assert len(d) == len(rows) and (d.sheet == d.position_group).all() and d.pid.is_unique
    d["role"] = [main_role(r, r["position_group"]) for r in d.to_dict("records")]
    v3 = set().union(*(pd.read_csv(f, low_memory=False).pid.dropna() for f in V3))
    assert not d.pid.isin(v3).any(), "a reference player is in V3"
    return d.sort_values(["position_group", "score", "ref_code"], ascending=[True, False, True]).reset_index(drop=True)


def age_group(a):
    return "under 21" if a < 21 else "21-24" if a < 25 else "25-29" if a < 30 else "30-33" if a < 34 else "34 or older"


def text(group, refs, ref, exclude=()):
    """All reference players of one group, highest score first, with the metrics that matter for their role."""
    d = refs[(refs.position_group == group) & ~refs.ref_code.isin(exclude)]
    L = []
    for i, r in enumerate(d.to_dict("records"), 1):
        cells = []
        for m in PRIORITY[r["role"]][0] + (PRIORITY["GK"][1] if group == "GK" else []):
            n = attempts(r, m)

            def pct(role=None):
                q = ref.pct(r, m, role)
                return "n/a" if q is None else f"{'~' if n is not None and n < LOW_ATT else ''}{q}"
            q = ("n/a" if r[m] != r[m] else "few" if n is not None and n < NO_ATT else pct() if group == "GK" else f"{pct()}/{pct(r['role'])}")
            cells.append(f"{LABEL.get(m, m)}{' (reversed)' if m in LOWER_BETTER else ''} {OLD.fmt(r[m])} ({q})")
        L.append(f"- **R{i}, score {r['score']:g}:** {ROLE_NAME[r['role']]}, tier {int(r['tier'])}, age {age_group(r['Age'])}, "
                 f"about {round(r['Minutes played'], -2):.0f} minutes. " + "; ".join(cells))
    return L
