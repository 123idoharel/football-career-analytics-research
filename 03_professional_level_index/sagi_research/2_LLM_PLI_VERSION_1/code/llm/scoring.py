"""Item construction and result collection shared by steps 3.3–3.6."""
import pandas as pd

import prompts as P
from obs import obs_id


def items(df, config, tag, rep, refs=None, n_refs=24, model=P.MODEL):
    out = []
    for _, r in df.iterrows():
        r = r.to_dict()
        p = P.build_params(r, config, refs=refs, pct=r, n_refs=n_refs, model=model)
        P.gate(p, r)
        out.append((f"{tag}-{obs_id(r)}-{rep}", p))
    return out


def probe_items(df, tag):
    out = []
    for _, r in df.iterrows():
        r = r.to_dict()
        p = P.probe_params(r)
        P.gate(p, r)
        out.append((f"{tag}-{obs_id(r)}-0", p))
    return out


def collect(res, tag=None):
    rows = []
    for cid, rec in res.items():
        parts = cid.split("-")
        t, oid, rep = parts[0], "-".join(parts[1:-1]), int(parts[-1])
        if tag and t != tag:
            continue
        o = rec.get("output") or {}
        u = rec.get("usage", {})
        rows.append(dict(tag=t, obs=oid, rep=rep, status=rec.get("status"), stop_reason=rec.get("stop_reason"),
                         schema_ok=rec.get("schema_ok"), retried=rec.get("retried", False),
                         score=o.get("overall_score"), confidence=o.get("confidence"), reasoning=o.get("reasoning"),
                         limiting_factor=o.get("limiting_factor"), believes_recognises=o.get("believes_recognises"),
                         guessed_name=o.get("guessed_name"), certainty=o.get("certainty"),
                         input_tokens=u.get("input_tokens", 0), cache_write=u.get("cache_creation_input_tokens", 0),
                         cache_read=u.get("cache_read_input_tokens", 0), output_tokens=u.get("output_tokens", 0),
                         cost_usd=rec.get("cost_usd", 0.0), model=rec.get("model")))
    d = pd.DataFrame(rows)
    if len(d):
        d["score"] = pd.to_numeric(d.score, errors="coerce")
        d["econ_leak"] = [P.econ_leak(a, b) for a, b in zip(d.reasoning, d.limiting_factor)]
    return d


def wide(d, tag):
    """obs x rep matrix of scores for one tag."""
    return d[d.tag == tag].pivot_table(index="obs", columns="rep", values="score")
