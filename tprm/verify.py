"""Checks on the model's answers that do not depend on the model, and the split between accept and human review."""
import re

from .standard import IDS, STATUSES


def problems(answer, contract_id):
    """Reasons to reject an answer outright. An empty list means it is complete and well formed."""
    if answer.get("contract_id") != contract_id:
        return ["wrong contract id"]
    ids = [c.get("id") for c in answer.get("checks", [])]
    out = [] if ids == IDS else [f"expected one check for each requirement, got {ids}"]
    out += [f"{c.get('id')}: unknown status {c.get('status')!r}" for c in answer["checks"] if c.get("status") not in STATUSES]
    return out


def _plain(text):
    text = text.translate(str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"'}))
    return re.sub(r"\s+", " ", text).strip().lower()


def quote_found(quote, contract):
    """True if the quoted words appear in the agreement, ignoring case, spacing and curly quotes."""
    return len(_plain(quote)) >= 20 and _plain(quote) in _plain(contract)


def clause_of(quote, contract):
    """Number of the main-body clause that contains the quote, worked out from the text and not from the model."""
    main = contract.split("SCHEDULE 1:")[0]
    for block in re.split(r"\n\n(?=\d+\. )", main)[1:]:
        if _plain(quote) in _plain(block):
            return block.split(".")[0]
    return None


def changed_elsewhere(quote, contract):
    """True if another part of the agreement refers to the quoted clause by number, so it may alter it."""
    number = clause_of(quote, contract)
    return bool(number) and bool(re.search(rf"\bclause {number}\b", contract, re.I))


def route(check, contract):
    """('accept' or 'review', why). Only a clean, well-evidenced 'met' skips the human reviewer."""
    if check["status"] != "met":
        return "review", "gap reported"
    if not quote_found(check["quote"], contract):
        return "review", "quote not found in the agreement"
    if changed_elsewhere(check["quote"], contract):
        return "review", "clause is referred to elsewhere"
    if check["confidence"] != "high":
        return "review", "model not certain"
    return "accept", ""
