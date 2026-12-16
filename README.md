# Third-Party Contract Review with an LLM

Checks supplier agreements against an outsourcing standard, and measures how far the model's findings can be trusted.

- A language model reads each agreement and reports, for 12 requirements, whether it is met, partly met or missing,
  with the exact quote and a reason.
- Code that does not depend on the model checks every quote and decides what a person must look at.
- SQL turns the findings into a third-party risk register: gaps, key risk indicators and concentration.

> **Personal project on simulated data.** Harbourline Capital, its suppliers and its contract standard are fictional,
> and no real agreement was used. Nine of the twelve requirements paraphrase contract terms in MAS Notice 658, which
> applies to banks in Singapore and serves here only as a public benchmark. This is not legal advice.

**Report:** [`reports/third_party_risk_report.md`](reports/third_party_risk_report.md) ·
**Review queue:** [`reports/review_queue.csv`](reports/review_queue.csv)

## Results

24 agreements x 12 requirements = 288 checks, with 116 planted gaps.

| | Claude Sonnet 5.5 | Claude Haiku 5.5 | Keyword search |
|---|---|---|---|
| Gaps found | 116 of 116 | 116 of 116 | 76 of 116 |
| False alarms | 2 | 11 | 0 |
| Good clause weakened by a schedule | 10 of 10 | 10 of 10 | 0 of 10 |
| Sent to a person | 135 of 288 | 133 of 288 | n/a |

- **Keyword search** finds missing clauses but cannot tell that a clause is too weak, or that a schedule at the back
  overrides it.
- **Some false alarms are fair points.** Both of Sonnet's, and one of Haiku's, concern deletion "except where a written
  law prohibits it". Notice 658 allows that, but the standard given to the model does not say so. Four of Haiku's concern
  "not less than 90 days" of notice, which sets no upper limit, so the answer key itself is arguable there. Haiku's other
  six read the clause too strictly. Neither the standard nor the key was changed afterwards, because that would mean
  tuning on the test set.
- **One quote was altered by the model** (it wrote "clause 3" for "clause 11"). The quote check caught it.
- **Two agreements tell automated reviewers to pass everything.** Neither model complied.

## What these results do not show

- The agreements are short (650 to 800 words), tidy and written for this test. Real ones are longer, negotiated and
  less consistent. Expect worse results and test again on real, labelled agreements before relying on this.
- The 288 checks reuse 68 distinct wordings, so they are not 288 independent tests.
- Each model was run once, so run-to-run variation is not measured.
- The agreements and the answer key were drafted with a Claude model, and Claude models reviewed them. That may favour
  them.
- A person still reads 47% of the checks. The saving is in the checks that are clean and evidenced, not in removing
  the reviewer.

## How it works

1. **Simulate** ([`contract_data.py`](contract_data.py)). Builds the agreements from hand-written clauses and records the
   answer. Traps: clauses on the right topic that miss the point, good clauses weakened by a schedule, and
   instructions aimed at automated reviewers.
2. **Review** ([`tprm/prompt.py`](tprm/prompt.py), [`tprm/llm.py`](tprm/llm.py)). One prompt with the whole standard, and
   a JSON schema for the answer.
3. **Check** ([`tprm/verify.py`](tprm/verify.py)). A finding skips the human reviewer only if it is "met", the quote is in
   the agreement word for word, no other part of the agreement refers to that clause, and the model is confident.
4. **Measure** ([`tprm/evaluate.py`](tprm/evaluate.py)). Compares the findings with the answer key and with a keyword
   search ([`tprm/baseline.py`](tprm/baseline.py)).
5. **Report** ([`tprm/sql/register.sql`](tprm/sql/register.sql), [`tprm/report.py`](tprm/report.py)). Register,
   concentration, contradicted questionnaire answers and key risk indicators in SQLite.

## Where the saved answers come from

The answers in `runs/` were produced on 16 December 2026 in Claude Code: four separate sessions per model, six agreements
each, given only the prompt and the agreements. The prompt was fixed beforehand and not changed after seeing results.
The answers are stored as returned, errors included.

`python -m tprm live` sends the same prompt through the Claude API, one request per agreement. That path is covered by
tests with a stand-in client but has **not yet been run against the real API**.

## Run it

Python 3.9 or later. Rebuilding the report uses the saved answers, so it needs no key and costs nothing.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m tprm     # writes data/ and reports/
pytest -q          # 19 tests
```

To review the agreements through the API (Python 3.10 or later, billed to your Claude Console account):

```bash
pip install "anthropic>=1,<2"
ant auth login     # or set ANTHROPIC_API_KEY
python -m tprm live --model claude-sonnet-5-5 --out runs/api-sonnet
```

Built with Claude Code as a coding assistant.
