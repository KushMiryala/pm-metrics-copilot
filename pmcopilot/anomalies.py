"""Week-over-week anomaly detection on product activity.

Each week is compared to a rolling baseline (mean of the prior `window`
weeks); a shift beyond `threshold` (fraction) is flagged. Weeks without a
full baseline window are skipped, so new products don't cry wolf.
"""
from collections import defaultdict


def _week_start(ts):
    day = ts.date()
    return day.fromordinal(day.toordinal() - day.weekday())


def weekly_active_users(events) -> dict:
    """{week_start_date: distinct users active that week}."""
    users = defaultdict(set)
    for e in events:
        users[_week_start(e.ts)].add(e.user_id)
    return {w: len(u) for w, u in sorted(users.items())}


def find_anomalies(weekly: dict, window=3, threshold=0.25) -> list[dict]:
    """Flag weeks whose value deviates from the baseline by more than threshold."""
    weeks = sorted(weekly)
    flags = []
    for i, week in enumerate(weeks):
        if i < window:
            continue
        baseline_vals = [weekly[w] for w in weeks[i - window:i]]
        baseline = sum(baseline_vals) / len(baseline_vals)
        if baseline == 0:
            continue
        change = (weekly[week] - baseline) / baseline
        if abs(change) >= threshold:
            flags.append({
                "week": week.isoformat(),
                "value": weekly[week],
                "baseline": round(baseline, 1),
                "change": round(change, 4),
                "direction": "up" if change > 0 else "down",
            })
    return flags


def anomaly_readout(flags) -> str:
    if not flags:
        return "No unusual week-over-week shifts."
    lines = []
    for f in flags:
        lines.append(
            f"Week of {f['week']}: {f['value']} active users, {abs(f['change']):.0%} {f['direction']} "
            f"vs the prior baseline ({f['baseline']:.0f})."
        )
    worst = min(flags, key=lambda f: f["change"])
    lines.append(f"Sharpest move is the week of {worst['week']}; check releases, campaigns, or outages around it.")
    return " ".join(lines)
