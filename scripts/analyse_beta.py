"""Turn a beta responses CSV into the beta report (Markdown).

Practice now:   python scripts/analyse_beta.py docs/08_beta/08_SYNTHETIC_beta_responses_v1.csv
Real beta:      python scripts/analyse_beta.py docs/08_beta/08_beta_responses_v1.csv
The real responses CSV must use the same columns as the synthetic one (see 08_survey_v1.md).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

TARGETS = {"activated": 40, "week2_return_pct": 30, "sean_ellis_very_pct": 40}


def pct(x: float) -> str:
    return f"{x:.0f}%"


def analyse(path: Path) -> str:
    df = pd.read_csv(path)
    synthetic = "data_label" in df and (df["data_label"] == "SYNTHETIC").any()
    act = df[df["activated"]]
    n, n_act = len(df), len(act)
    week2 = act["active_week2"].mean() * 100 if n_act else 0
    weekly_active = [df[f"active_week{w}"].sum() for w in range(1, 5)]
    survey = act.dropna(subset=["nps_0_10"])
    nps = ((survey["nps_0_10"] >= 9).mean() - (survey["nps_0_10"] <= 6).mean()) * 100 if len(survey) else 0
    ellis_base = act[act["sean_ellis"] != "did not use"]
    very = (ellis_base["sean_ellis"] == "very disappointed").mean() * 100 if len(ellis_base) else 0
    changed = (act["changed_purchase_timing"] == "yes").mean() * 100 if n_act else 0

    seg = df.groupby("segment").agg(
        invited=("response_id", "count"),
        activated=("activated", "mean"),
        week2=("active_week2", "mean"),
        changed_timing=("changed_purchase_timing", lambda s: (s == "yes").mean()),
        avg_nps_score=("nps_0_10", "mean"),
        median_wtp_rs=("willingness_to_pay_rs_month", "median"),
    )
    for col in ("activated", "week2", "changed_timing"):
        seg[col] = (seg[col] * 100).round(0).astype(int).astype(str) + "%"
    seg["avg_nps_score"] = seg["avg_nps_score"].round(1)

    def status(value: float, target: float) -> str:
        return "✅ met" if value >= target else "❌ missed"

    lines = []
    if synthetic:
        lines += [
            "> **SYNTHETIC PRACTICE REPORT.** Generated from 100 simulated responses "
            "(`08_SYNTHETIC_beta_responses_v1.csv`). These are not real users. Use this only to rehearse the "
            "analysis; never quote these numbers as results.",
            "",
        ]
    lines += [
        f"# 08 Beta report{' (SYNTHETIC practice)' if synthetic else ''}",
        "",
        f"Source: `{path.name}` · {n} invited · {n_act} activated",
        "",
        "## Scorecard vs PRD targets",
        "| Metric | Result | Target | Status |",
        "| --- | --- | --- | --- |",
        f"| Activated users | {n_act} of {n} | {TARGETS['activated']} | {status(n_act, TARGETS['activated'])} |",
        f"| Week-2 return (of activated) | {pct(week2)} | {TARGETS['week2_return_pct']}% | "
        f"{status(week2, TARGETS['week2_return_pct'])} |",
        f"| 'Very disappointed' (Sean Ellis) | {pct(very)} | {TARGETS['sean_ellis_very_pct']}% | "
        f"{status(very, TARGETS['sean_ellis_very_pct'])} |",
        f"| Changed purchase timing (North Star) | {pct(changed)} of activated | n/a | tracked |",
        f"| NPS | {nps:.0f} | n/a | tracked |",
        "",
        "## Weekly active users",
        "| Week 1 | Week 2 | Week 3 | Week 4 |",
        "| --- | --- | --- | --- |",
        "| " + " | ".join(str(int(v)) for v in weekly_active) + " |",
        "",
        "## By segment",
        seg.to_markdown(),
        "",
        "## Top requests",
        act["top_request"].value_counts().head(5).to_frame("users").to_markdown(),
        "",
        "## Willingness to pay (Rs/month, activated users)",
        act["willingness_to_pay_rs_month"].value_counts().sort_index().to_frame("users").to_markdown(),
        "",
        "## Sample comments",
        *[f"- \"{c}\"" for c in act["comment"].dropna().drop_duplicates().head(6)],
        "",
        "## What to decide from this (fill in)",
        "- Which segment shows the strongest pull?",
        "- Which request appears most often, and is it in scope for v1.1?",
        "- Is there a paying segment, or should PJ01 stay free?",
    ]
    return "\n".join(lines)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/08_beta/08_SYNTHETIC_beta_responses_v1.csv"
    report = analyse(path)
    name = "08_beta_report_SYNTHETIC_v1.md" if "SYNTHETIC" in path.name else "08_beta_report_v1.md"
    out = ROOT / "docs" / "08_beta" / name
    out.write_text(report, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
