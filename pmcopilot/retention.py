"""Weekly cohort retention: of the users first seen in week C, what share were active in week C+N?"""
from collections import defaultdict


def _week_start(ts):
    day = ts.date()
    return day.fromordinal(day.toordinal() - day.weekday())


def retention(events, weeks=8) -> dict:
    """{cohort_week: {"size": n, "retention": [r0, r1, ...]}} where rN is the
    share of the cohort active N weeks after their first week."""
    if not events:
        return {}
    first_seen = {}
    active_weeks = defaultdict(set)
    for e in events:
        first_seen.setdefault(e.user_id, e.ts)
        active_weeks[e.user_id].add(_week_start(e.ts))

    cohorts = defaultdict(list)
    for user, ts in first_seen.items():
        cohorts[_week_start(ts)].append(user)

    out = {}
    for week in sorted(cohorts):
        users = cohorts[week]
        row = []
        for n in range(weeks):
            retained = sum(
                1 for u in users
                if any((w - week).days // 7 == n for w in active_weeks[u])
            )
            row.append(round(retained / len(users), 4))
        out[week.isoformat()] = {"size": len(users), "retention": row}
    return out
