"""Batch runner for the LLM index (decision L11). Every request and response is logged in pli/llm_calls/<run>/.

run_batch(run, items) where items = [(custom_id, params), ...]:
  * resumes: if results.jsonl exists it is returned; if batch ids are recorded, polling continues;
  * submits in chunks of <= 4,000 requests through the Message Batches API;
  * returns {custom_id: parsed record} with JSON output, stop reason, usage and cost.
The API key is read from PLI_ANTHROPIC_API_KEY or the key file; it is never printed or logged.
"""
import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import anthropic
from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
from anthropic.types.messages.batch_create_params import Request

from common import PLI

CALLS = PLI / "llm_calls"
KEY_FILES = [PLI.parent / ".pli_api_key.txt.txt", PLI.parent / ".pli_api_key.txt", Path.home() / ".pli_api_key.txt"]
PRICE = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}    # $/MTok input, output
BATCH_DISCOUNT = 0.5
CHUNK = 4000


def client():
    key = os.environ.get("PLI_ANTHROPIC_API_KEY")
    if not key:
        for f in KEY_FILES:
            if f.exists():
                key = f.read_text(encoding="utf-8-sig").strip()
                break
    assert key, "No API key: set PLI_ANTHROPIC_API_KEY or create .pli_api_key.txt"
    return anthropic.Anthropic(api_key=key, max_retries=5)


def cost(model, u):
    pin, pout = PRICE[model]
    c = (u.get("input_tokens", 0) * pin + u.get("cache_creation_input_tokens", 0) * pin * 1.25
         + u.get("cache_read_input_tokens", 0) * pin * 0.1 + u.get("output_tokens", 0) * pout) / 1e6
    return c * BATCH_DISCOUNT


def parse(result, model):
    rec = dict(status=result.result.type)
    if result.result.type == "succeeded":
        m = result.result.message
        u = m.usage.to_dict() if hasattr(m.usage, "to_dict") else dict(m.usage)
        u = {k: v for k, v in u.items() if isinstance(v, (int, float))}
        rec.update(stop_reason=m.stop_reason, usage=u, cost_usd=cost(model, u), model=m.model)
        text = next((b.text for b in m.content if b.type == "text"), None)
        rec["raw_text"] = text
        try:
            rec["output"] = json.loads(text) if text else None
            rec["schema_ok"] = rec["output"] is not None
        except json.JSONDecodeError:
            rec["output"], rec["schema_ok"] = None, False
    else:
        err = getattr(result.result, "error", None)
        rec["error"] = str(err)[:500] if err else None
        rec["schema_ok"] = False
    return rec


def submit(cli, chunk, known, log=print):
    """Create one batch. After a dropped connection, adopt the batch if the server did receive it (no double billing)."""
    t0 = datetime.now(timezone.utc) - timedelta(minutes=2)
    reqs = [Request(custom_id=cid, params=MessageCreateParamsNonStreaming(**p)) for cid, p in chunk]
    for attempt in range(6):
        try:
            return cli.with_options(max_retries=0).messages.batches.create(requests=reqs).id
        except (anthropic.APIConnectionError, anthropic.InternalServerError) as e:
            log(f"submission interrupted ({type(e).__name__}); checking whether the batch was received")
            time.sleep(30)
            for b in patient(lambda: cli.messages.batches.list(limit=20).data, log):
                c = b.request_counts
                n = c.processing + c.succeeded + c.errored + c.canceled + c.expired
                if b.created_at >= t0 and b.id not in known and n == len(chunk):
                    return b.id
    raise RuntimeError("batch could not be submitted after 6 attempts")


def patient(fn, log=print, tries=60):
    """Read-only API call that survives network drops (up to about 30 minutes)."""
    for k in range(tries):
        try:
            return fn()
        except (anthropic.APIConnectionError, anthropic.InternalServerError) as e:
            if k == tries - 1:
                raise
            log(f"network problem ({type(e).__name__}); retrying")
            time.sleep(30)


def run_batch(run, items, poll=30, log=print):
    d = CALLS / run
    d.mkdir(parents=True, exist_ok=True)
    res_path = d / "results.jsonl"
    if res_path.exists():
        out = {}
        for line in res_path.open(encoding="utf-8"):
            r = json.loads(line)
            out[r["custom_id"]] = r
        if len(out) >= len(items):
            return out
    cli = client()
    ids_path = d / "batch_ids.json"
    if not (d / "requests.jsonl").exists():
        with (d / "requests.jsonl").open("w", encoding="utf-8") as f:
            for cid, p in items:
                f.write(json.dumps({"custom_id": cid, "params": p}, ensure_ascii=False) + "\n")
    ids = json.loads(ids_path.read_text()) if ids_path.exists() else []
    for i in range(len(ids) * CHUNK, len(items), CHUNK):        # resumes after the last recorded chunk
        chunk = items[i:i + CHUNK]
        ids.append(submit(cli, chunk, ids, log))
        ids_path.write_text(json.dumps(ids))
        log(f"[{run}] submitted batch {ids[-1]} ({len(chunk)} requests)")
    t0 = time.time()
    while True:
        st = patient(lambda: [cli.messages.batches.retrieve(i) for i in ids], log)
        if all(b.processing_status == "ended" for b in st):
            break
        done = sum(b.request_counts.succeeded + b.request_counts.errored for b in st)
        log(f"[{run}] {done}/{len(items)} done after {int(time.time() - t0)}s")
        time.sleep(poll)
    model = {cid: p["model"] for cid, p in items}
    out = {}
    with res_path.open("w", encoding="utf-8") as f:
        for i in ids:
            for r in patient(lambda: list(cli.messages.batches.results(i)), log):
                rec = dict(custom_id=r.custom_id, batch_id=i, **parse(r, model[r.custom_id]))
                out[r.custom_id] = rec
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    n_ok = sum(r["schema_ok"] for r in out.values())
    log(f"[{run}] ended: {n_ok}/{len(items)} schema-valid; cost ${sum(r.get('cost_usd', 0) for r in out.values()):.4f}")
    return out


def retry_failed(run, items, out, attempt=1, log=print):
    """Re-submit failed / invalid items once as a separate logged run (first-attempt validity stays recorded)."""
    bad = [(cid, p) for cid, p in items if not out.get(cid, {}).get("schema_ok")]
    if not bad:
        return out
    log(f"[{run}] retrying {len(bad)} failed items")
    again = run_batch(f"{run}__retry{attempt}", bad, log=log)
    merged = dict(out)
    for cid, r in again.items():
        if r.get("schema_ok"):
            merged[cid] = dict(r, retried=True)
    return merged
