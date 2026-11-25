"""The one place the program talks to an AI model (spec §13, §17).
This is the plain call used by tests; the batch version for full runs comes with the AI agents (step 4)."""
import json
import os
from pathlib import Path

import anthropic

import config as C


def load_env():
    """ANTHROPIC_API_KEY and BUDGET_USD from the environment, else from the git-ignored .env file."""
    env = Path(__file__).resolve().parent.parent / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            key, _, value = line.partition("=")
            if key.strip() and not key.startswith("#"):
                os.environ.setdefault(key.strip(), value.strip())
    return float(os.environ.get("BUDGET_USD", C.BUDGET_USD_DEFAULT))


def ask(system, user, schema, model=C.MODEL, max_tokens=300):
    """One normal (non-batch) request; returns (parsed JSON or None if refused, usage)."""
    response = anthropic.Anthropic().messages.create(
        model=model, max_tokens=max_tokens, system=system,
        thinking={"type": "disabled"},                        # spec §13: thinking would eat the short max_tokens
        output_config={"format": {"type": "json_schema", "schema": schema}},
        messages=[{"role": "user", "content": user}],
    )
    if response.stop_reason == "refusal":                     # Haiku 5.5 has no fallback model: caller decides
        return None, response.usage
    text = next(b.text for b in response.content if b.type == "text")
    return json.loads(text), response.usage


def cost(usage, prices=C.PRICE_PER_MTOK):
    return (usage.input_tokens * prices["in"] + usage.output_tokens * prices["out"]) / 1e6
