"""Step 3.1f — put the researcher's raw reference ratings on the §7.1 scale (decision L23).

One linear map for all 96 ratings, fixed by two anchors:
    median raw rating -> 52.5   (middle of the 45–60 band, "typical senior professional"; every reference player
                                 is a regular and the set is balanced over tiers)
    highest raw rating -> itself (the researcher's top judgement already sits in the 75–90 elite band)
Tier, slot, statistics and Claude's earlier scores are not used. Results are rounded to whole numbers.

Reads  3.1/REFERENCE_KEY_completed.csv (raw ratings, never modified)
Writes 3.1/RATING_R1_NORMALIZED.csv (raw and normalised side by side) and the SCORE row of 3.1/RATING_R1.xlsx
"""
import numpy as np
import pandas as pd
from openpyxl import load_workbook

from common import ROOT, POSITIONS

OUT = ROOT / "3.1"
TYPICAL = 52.5


def main():
    k = pd.read_csv(OUT / "REFERENCE_KEY_completed.csv", encoding="utf-8-sig")
    raw = k.rating.astype(float)
    assert len(k) == 96 and k.ref_code.is_unique and raw.between(0, 100).all()
    med, top = raw.median(), raw.max()
    slope = (top - TYPICAL) / (top - med)
    k["score_raw"] = raw
    k["score_normalized"] = np.floor(TYPICAL + slope * (raw - med) + 0.5).astype(int)
    assert k.score_normalized.between(0, 100).all()
    new, old = k.set_index("ref_code").score_normalized, k.set_index("ref_code").score_raw

    book = OUT / "RATING_R1.xlsx"
    wb, done = load_workbook(book), set()
    for pos in POSITIONS:
        ws = wb[pos]
        for j in range(2, ws.max_column + 1):
            code = ws.cell(3, j).value
            if code:
                assert ws.cell(1, j).value in (old[code], new[code]), f"{code}: score in the workbook is not the raw one"
                ws.cell(1, j).value = int(new[code])
                done.add(code)
    assert done == set(new.index)
    wb.save(book)
    k[["ref_code", "position_group", "tier", "competition", "season", "score_raw", "score_normalized"]].to_csv(
        OUT / "RATING_R1_NORMALIZED.csv", index=False, encoding="utf-8-sig")
    print(f"normalised = {TYPICAL} + {slope:.4f} x (raw - {med})")


if __name__ == "__main__":
    main()
