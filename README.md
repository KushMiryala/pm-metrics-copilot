# pm-metrics-copilot

A dependency-free analytics copilot for product managers: point it at raw product events and it computes funnel conversion and weekly cohort retention, then writes the readout itself in plain language.

## Why
PMs spend hours turning event exports into the two answers every review asks for: "where does the funnel leak?" and "is retention improving?". This automates both, plus the first draft of the write-up, so the meeting starts from the insight instead of the spreadsheet.

## Usage
```bash
python -m pmcopilot.cli funnel examples/events.csv --steps signup,activate,purchase
python -m pmcopilot.cli retention examples/events.csv --weeks 8
python -m pmcopilot.cli anomalies examples/events.csv
```
Events are CSV or JSONL with `user_id`, `event`, `ts` (ISO 8601). Add `--json` for machine-readable output.

Funnel conversion is over unique users and respects event order: a user reaches a step only after completing every earlier step first. Retention is a weekly cohort triangle (weeks start Monday).

## Readouts
Each command ends with a written readout: overall conversion, the biggest drop-off step, week-1 retention trend, and the best and weakest cohorts. The text is rule-based and deterministic, so the numbers and the words never disagree.

## Anomaly flags
`anomalies` compares each week's active users to a rolling baseline (default: prior 3 weeks) and flags shifts of 25% or more, with a readout naming the sharpest move so you know where to look first. Weeks without a full baseline window are skipped.

## LLM recommendations
Add `--llm-model` to either command and an LLM appends PRD-style recommendations (hypothesis, product change to test, confirming metric):
```bash
export OPENAI_API_KEY=...
python -m pmcopilot.cli funnel examples/events.csv --steps signup,activate,purchase --llm-model gpt-4o
```
The model only sees the verified numbers from the rule-based engine and is told not to change them, so the narrative can interpret but never invent metrics.

## Tests
```bash
python -m unittest discover -s tests
```

## Roadmap
- SQL and Segment/Amplitude export importers
