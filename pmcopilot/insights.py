"""Rule-based readout of funnel and retention results, in the voice of a PM update."""


def funnel_readout(rows, steps) -> str:
    if not rows:
        return "No funnel data."
    drops = [(rows[i]["step"], 1 - rows[i]["from_prev"]) for i in range(1, len(rows))]
    worst_step, worst_drop = max(drops, key=lambda d: d[1]) if drops else (None, 0)
    overall = rows[-1]["from_top"]
    lines = [
        f"Funnel ({' -> '.join(steps)}): {rows[0]['users']} users entered, "
        f"{rows[-1]['users']} finished ({overall:.1%} overall conversion).",
    ]
    if worst_step:
        lines.append(
            f"Biggest drop-off is at '{worst_step}', losing {worst_drop:.1%} of the users who reached it. "
            f"That is the first place to investigate."
        )
    return " ".join(lines)


def retention_readout(table) -> str:
    if not table:
        return "No retention data."
    cohorts = sorted(table)
    week1 = [(c, table[c]["retention"][1]) for c in cohorts if len(table[c]["retention"]) > 1]
    if not week1:
        return "Cohorts too young to read week-1 retention."
    best, worst = max(week1, key=lambda x: x[1]), min(week1, key=lambda x: x[1])
    trend = "improving" if week1[-1][1] >= week1[0][1] else "declining"
    return (
        f"Week-1 retention is {trend} across {len(week1)} cohorts: earliest {week1[0][1]:.1%} "
        f"({week1[0][0]}), latest {week1[-1][1]:.1%} ({week1[-1][0]}). "
        f"Best cohort: {best[0]} at {best[1]:.1%}; weakest: {worst[0]} at {worst[1]:.1%}."
    )
