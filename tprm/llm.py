"""Two ways to get a review: call the Claude API, or replay answers saved by an earlier run.

The report is always built from saved answers, so it can be rebuilt and audited without a key or a new charge.
"""
import json
from pathlib import Path

from .prompt import SCHEMA, SYSTEM, user_message

DEFAULT_MODEL = "claude-opus-5-5"
# If one of these models declines a request, the API retries it on a model it picks. The model that answered is saved.
WITH_FALLBACK = {"claude-opus-5-5", "claude-sonnet-5-5"}


class ReviewFailed(Exception):
    """The model gave no usable answer: the agreement goes to a person."""


def review(client, contract_id, text, model=DEFAULT_MODEL, effort="medium"):
    """One agreement, one API request. The system prompt is cached because it is the same for all of them."""
    extra = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"} if model in WITH_FALLBACK else {}
    response = client.beta.messages.create(
        model=model,
        max_tokens=16000,
        system=[{"type": "text", "text": SYSTEM, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user_message(contract_id, text)}],
        output_config={"effort": effort, "format": {"type": "json_schema", "schema": SCHEMA}},
        **extra)
    if response.stop_reason != "end_turn":
        raise ReviewFailed(f"{contract_id}: stopped with {response.stop_reason}")
    answer = json.loads(next(b.text for b in response.content if b.type == "text"))
    usage = {"model": response.model, "input_tokens": response.usage.input_tokens,
             "output_tokens": response.usage.output_tokens}
    return answer, usage


def run_live(contracts, out, model=DEFAULT_MODEL, client=None):
    """Review every agreement and save each answer. Needs `pip install anthropic` and Anthropic credentials."""
    if client is None:
        import anthropic
        client = anthropic.Anthropic()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    log = {}
    for cid, text in contracts.items():
        try:
            answer, log[cid] = review(client, cid, text, model)
            (out / f"{cid}.json").write_text(json.dumps(answer, indent=1) + "\n")
        except ReviewFailed as e:
            log[cid] = {"failed": str(e)}
    meta = {"label": model, "model_requested": model, "how": "Claude API, one request per agreement", "calls": log}
    (out / "meta.json").write_text(json.dumps(meta, indent=1) + "\n")


def load_run(folder):
    """Saved answers by contract, and how they were produced."""
    folder = Path(folder)
    answers = {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob("C*.json"))}
    return answers, json.loads((folder / "meta.json").read_text())
