"""LLM narrative layer: turn deterministic results into PRD-style recommendations.

The numbers fed to the model always come from the rule-based engine, never
from the model's own arithmetic, so the narrative cannot invent metrics.
"""

_FUNNEL_PROMPT = """You are a product manager writing the recommendation section of a metrics review.

Here is the verified funnel analysis (do not change these numbers):
{readout}

Funnel detail:
{detail}

Write 2-3 PRD-style recommendations. Each: a one-line hypothesis for the drop-off,
a concrete product change to test, and the metric that would confirm it worked.
Keep it under 150 words. No preamble."""

_RETENTION_PROMPT = """You are a product manager writing the recommendation section of a metrics review.

Here is the verified cohort retention analysis (do not change these numbers):
{readout}

Write 2-3 PRD-style recommendations. Each: a one-line hypothesis for the retention pattern,
a concrete product change to test, and the metric that would confirm it worked.
Keep it under 150 words. No preamble."""


def _funnel_detail(rows) -> str:
    return "\n".join(
        f"- {r['step']}: {r['users']} users ({r['from_top']:.1%} of top, {r['from_prev']:.1%} of previous step)"
        for r in rows
    )


def recommend_funnel(provider, rows, readout: str) -> str:
    return provider(_FUNNEL_PROMPT.format(readout=readout, detail=_funnel_detail(rows)))


def recommend_retention(provider, readout: str) -> str:
    return provider(_RETENTION_PROMPT.format(readout=readout))
