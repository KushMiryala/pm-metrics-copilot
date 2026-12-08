"""Ordered funnel conversion over unique users."""


def funnel(events, steps) -> list[dict]:
    """One row per step: users who completed steps 1..k in timestamp order.

    A user reaches step k only if their events contain steps[0..k] with
    non-decreasing timestamps, so "purchase before signup" never counts.
    """
    positions = {s: i for i, s in enumerate(steps)}
    per_user = {}
    for e in events:
        if e.event in positions:
            per_user.setdefault(e.user_id, []).append((positions[e.event], e.ts))

    reached = [0] * len(steps)
    for _, seq in per_user.items():
        progress = 0
        for pos, _ts in seq:  # events already sorted by ts
            if pos == progress:
                progress += 1
        for k in range(progress):
            reached[k] += 1

    rows = []
    prev = None
    total = reached[0] if reached else 0
    for step, count in zip(steps, reached):
        rows.append({
            "step": step,
            "users": count,
            "from_top": round(count / total, 4) if total else 0.0,
            "from_prev": round(count / prev, 4) if prev else 1.0,
        })
        prev = count
    return rows
