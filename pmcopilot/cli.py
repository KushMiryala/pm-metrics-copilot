import argparse
import json

from . import anomalies as an
from . import events as ev
from . import llm, narrative
from .funnel import funnel
from .insights import funnel_readout, retention_readout
from .retention import retention


def main(argv=None):
    ap = argparse.ArgumentParser(prog="pmcopilot", description="Funnel and retention analysis with a written readout.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("funnel", help="ordered step conversion over unique users")
    f.add_argument("events", help="CSV or JSONL with user_id,event,ts")
    f.add_argument("--steps", required=True, help="comma-separated funnel steps, in order")
    r = sub.add_parser("retention", help="weekly cohort retention table")
    r.add_argument("events", help="CSV or JSONL with user_id,event,ts")
    r.add_argument("--weeks", type=int, default=8)
    a = sub.add_parser("anomalies", help="flag unusual week-over-week shifts in active users")
    a.add_argument("events", help="CSV or JSONL with user_id,event,ts")
    a.add_argument("--window", type=int, default=3, help="baseline weeks to compare against")
    a.add_argument("--threshold", type=float, default=0.25, help="min fractional change to flag")
    a.add_argument("--json", action="store_true", help="print machine-readable results only")
    for p in (f, r):
        p.add_argument("--json", action="store_true", help="print machine-readable results only")
        p.add_argument("--llm-model", help="append LLM-written PRD-style recommendations using this model")
        p.add_argument("--base-url", default="https://api.openai.com/v1")
    args = ap.parse_args(argv)

    data = ev.load(args.events)
    if args.cmd == "funnel":
        steps = args.steps.split(",")
        rows = funnel(data, steps)
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            print("| step | users | from top | from prev |")
            print("|---|---|---|---|")
            for row in rows:
                print(f"| {row['step']} | {row['users']} | {row['from_top']:.1%} | {row['from_prev']:.1%} |")
            readout = funnel_readout(rows, steps)
            print("\n" + readout)
            if args.llm_model:
                prov = llm.openai_compatible(args.llm_model, args.base_url)
                print("\n## Recommendations\n" + narrative.recommend_funnel(prov, rows, readout))
    elif args.cmd == "anomalies":
        flags = an.find_anomalies(an.weekly_active_users(data), args.window, args.threshold)
        if args.json:
            print(json.dumps(flags, indent=2))
        else:
            print("| week | active users | baseline | change |")
            print("|---|---|---|---|")
            for fl in flags:
                print(f"| {fl['week']} | {fl['value']} | {fl['baseline']} | {fl['change']:+.0%} |")
            print("\n" + an.anomaly_readout(flags))
    else:
        table = retention(data, args.weeks)
        if args.json:
            print(json.dumps(table, indent=2))
        else:
            header = ["cohort", "size"] + [f"w{n}" for n in range(args.weeks)]
            print("| " + " | ".join(header) + " |")
            print("|" + "---|" * len(header))
            for cohort in sorted(table):
                c = table[cohort]
                print(f"| {cohort} | {c['size']} | " + " | ".join(f"{v:.0%}" for v in c["retention"]) + " |")
            readout = retention_readout(table)
            print("\n" + readout)
            if args.llm_model:
                prov = llm.openai_compatible(args.llm_model, args.base_url)
                print("\n## Recommendations\n" + narrative.recommend_retention(prov, readout))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
