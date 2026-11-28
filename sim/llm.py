"""The one place the program talks to an AI model (spec §13, §17).
This is the plain call used by tests; the batch version for full runs comes with the AI agents (step 4)."""
import json
import os
from pathlib import Path

import anthropic

import config as C


_CLIENT = None


def client():
    """One client for the whole run: a throwaway client can close its connection while results are still downloading."""
    global _CLIENT
    if _CLIENT is None:
        _CLIENT = anthropic.Anthropic(timeout=120.0)   # 27 Nov 2026: a call with no limit hung for 2.5 h after its batch ended
    return _CLIENT


def load_env():
    """ANTHROPIC_API_KEY and BUDGET_USD from the environment, else from the git-ignored .env file."""
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            key, _, value = line.partition("=")
            if key.strip() and not key.startswith("#"):
                os.environ.setdefault(key.strip(), value.strip())
    return float(os.environ.get("BUDGET_USD", C.BUDGET_USD_DEFAULT))


def ask(system, user, schema, model=C.MODEL, max_tokens=300, effort=None):
    """One normal (non-batch) request; returns (parsed JSON or None if refused, usage).
    effort (the referee): thinking on at that effort; without it, thinking is off.
    schema None: no enforced format (the caller checks the JSON), for answers too large for the API's grammar."""
    response = client().messages.create(**params(system, user, schema, max_tokens, model, effort))
    if response.stop_reason in ("refusal", "max_tokens"):     # refused, or cut off: the caller falls back
        return None, response.usage
    try:
        return obj(next(b.text for b in response.content if b.type == "text")), response.usage
    except (StopIteration, ValueError):
        return None, response.usage


def cost(usage, prices=C.PRICE_PER_MTOK):
    """$ for one answer; cache reads at a tenth of the input price (Haiku 5.5 rate per the docs: about 0.1×)."""
    u = usage if isinstance(usage, dict) else usage.model_dump()
    cached = u.get("cache_read_input_tokens") or 0
    written = u.get("cache_creation_input_tokens") or 0
    return (u["input_tokens"] * prices["in"] + written * prices["in"] * 1.25 + cached * prices["in"] * 0.1
            + u["output_tokens"] * prices["out"]) / 1e6


# ---- Message Batches (spec §13): one batch per simulated year ----------------------------------
def params(system, user, schema, max_tokens, model=C.MODEL, effort=None):
    """effort (the referee): thinking on at that effort; without it, thinking is off (spec §13: it would eat the short
    max_tokens). schema None: no enforced format (the caller checks the JSON), for answers too large for the API's grammar."""
    out = ({"format": {"type": "json_schema", "schema": schema}} if schema else {}) | ({"effort": effort} if effort else {})
    return {"model": model, "max_tokens": max_tokens, "system": system, "output_config": out,
            **({} if effort else {"thinking": {"type": "disabled"}}), "messages": [{"role": "user", "content": user}]}


def obj(text):
    """The first JSON object in an answer; without an enforced format the model may wrap it in a code fence or add a
    stray closing brace after it. Raises ValueError if there is none."""
    return json.JSONDecoder().raw_decode(text, text.index("{"))[0]


def submit(requests):
    """requests: {custom_id: params}. Returns the batch id."""
    from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
    from anthropic.types.messages.batch_create_params import Request
    batch = client().messages.batches.create(
        requests=[Request(custom_id=cid, params=MessageCreateParamsNonStreaming(**p)) for cid, p in requests.items()])
    return batch.id


def wait(batch_id, poll_seconds=60):
    import time
    while True:
        try:
            b = client().messages.batches.retrieve(batch_id)
        except (anthropic.APIConnectionError, anthropic.InternalServerError, anthropic.RateLimitError) as e:   # the batch keeps running meanwhile
            print(f"  batch {batch_id}: {type(e).__name__}, retrying")
            time.sleep(poll_seconds)
            continue
        if b.processing_status == "ended":
            return
        print(f"  batch {batch_id}: {b.request_counts.processing} still processing")
        time.sleep(poll_seconds)


def results(batch_id, tries=3):
    """{custom_id: {"answer": dict | None, "usage": dict | None, "error": str | None}}, matched by id, never by position.
    A dropped download starts again (pilot 10: a read timeout halfway through a large referee batch)."""
    import httpx2
    for t in range(tries):
        try:
            return _results(batch_id)
        except (anthropic.APIConnectionError, httpx2.TransportError) as e:
            if t == tries - 1:
                raise
            print(f"  batch {batch_id}: download failed ({type(e).__name__}), starting again")


def _results(batch_id):
    out = {}
    for r in client().messages.batches.results(batch_id):
        res = r.result
        if res.type != "succeeded":
            out[r.custom_id] = {"answer": None, "usage": None, "error": res.type}
            continue
        msg = res.message
        usage = msg.usage.model_dump()
        if msg.stop_reason == "refusal":
            out[r.custom_id] = {"answer": None, "usage": usage, "error": "refusal"}
            continue
        try:
            text = next(b.text for b in msg.content if b.type == "text")
            out[r.custom_id] = {"answer": obj(text), "usage": usage, "error": None}
        except (StopIteration, ValueError):
            out[r.custom_id] = {"answer": None, "usage": usage, "error": f"unreadable ({msg.stop_reason})"}
    return out
