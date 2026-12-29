"""Load the Happy Hunter Digital 90-day plan (11 Jan - 10 Apr 2027) into the tracker.

Sources (copied into plans/):
* plans/hhd-90-day-plan-2027.pdf - "Happy Hunter Digital: 90-Day Plan to
  R50,000 a Month" (prepared for Thabo Motsumi, 29 December 2026).
* plans/hhd-90-day-planner-daily.csv - "HHD 90-Day Organic Marketing Planner -
  Daily" (Mon 11 Jan - Fri 9 Apr 2027).

Run a dry run (default) or write the plan to the configured store (Google Sheet):

    .\\.venv\\Scripts\\python.exe scripts\\load_90_day_plan.py
    .\\.venv\\Scripts\\python.exe scripts\\load_90_day_plan.py --apply

Idempotent: a goal whose title already exists in the store is skipped together
with its milestones, so re-running never duplicates goals.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from goal_tracker.storage import get_store  # noqa: E402
from goal_tracker.tracker import Tracker  # noqa: E402

PLAN: dict[str, Any] = {
    "name": "HHD 90-Day Plan to R50,000 a Month (11 Jan - 10 Apr 2027)",
    "sources": [
        "plans/hhd-90-day-plan-2027.pdf",
        "plans/hhd-90-day-planner-daily.csv",
    ],
    "goals": [
        {
            "title": "R50,000 gross in month 3",
            "outcome": (
                "R50,000 gross revenue in month 3 (11 March - 10 April 2027) "
                "for Happy Hunter Digital."
            ),
            # The plan leaves "Because: (write your own reason here)" blank, so
            # why and identity stay empty until the owner writes them.
            "why": "",
            "identity": "",
            "stretch_note": (
                "Month 3 target is more than triple the month 1 minimum: "
                "R15,000 in month 1, R30,000 in month 2, R50,000 in month 3."
            ),
            "first_step": "Raise the retainer with Triple 4 in week 1 (11-15 January 2027).",
            "next_step": (
                "Week 1 (11-15 Jan): raise the retainer with Triple 4, "
                "list 150 names and publish the daily posts."
            ),
            "focus_block": (
                "08:00-12:00 selling block (about 24 selling hours a week); "
                "block the first 2 hours for outreach."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "OFFER LADDER\n"
                "Free health check -> R3,950 Visibility Audit -> monthly retainer.\n"
                "Triple 4: offer £300 a month (about R6,750 at roughly R22.50 to the pound) on a "
                "3-month term. Included: site care and fixes up to 4 hours a month, SEO and AI "
                "search visibility, monthly report. Excluded: ad spend, third-party fees, new "
                "features (quote separately). Fallback: £150 a month site care only. Collect the "
                "£350 still owing when it falls due.\n"
                "\n"
                "MONTHLY TARGETS (minimum -> planned)\n"
                "Month 1 (11 Jan-10 Feb): R15,000 -> R18,600. Triple 4 £350 + £300 retainer "
                "(R14,650), retainer R6,750, 0 new retainers, 1 Visibility Audit.\n"
                "Month 2 (11 Feb-10 Mar): R30,000 -> R34,380. Retainer R6,750, 3 new retainers "
                "(1 WhatsApp full, 1 AI Answers, 1 Google Business Growth), 1 online store, "
                "1 WhatsApp bot.\n"
                "Month 3 (11 Mar-10 Apr): R50,000 -> R53,510. Retainer R6,750, 3 new retainers "
                "(one of each again), 1 online store, 2 WhatsApp bots.\n"
                "If Triple 4 says no to the retainer: month 3 drops to R46,760 and one more audit "
                "(R3,950) is needed to pass R50,000; month 1 would be R11,850.\n"
                "\n"
                "YEAR (gross; review months 4-12 after day 90)\n"
                "Months 1-3: R15k, R30k, R50k = R95,000.\n"
                "Months 4-6: R50k, R55k, R60k = R165,000.\n"
                "Months 7-9: R60k, R65k, R70k = R195,000.\n"
                "Months 10-12: R70k, R75k, R80k = R225,000.\n"
                "Year: R680,000.\n"
                "\n"
                "WEEKLY RHYTHM\n"
                "About 40 hours a week: 24 selling, 8 delivery, 4 content, 4 partner projects.\n"
                "Daily routine: 07:45 read the goals and pick the one task that matters most; "
                "08:00 send 4 follow-ups; 08:30 make 4 referral requests or warm replies; "
                "10:00 visit 4 businesses in person; 13:00 sales calls and send proposals; "
                "15:00 client work; 16:30 log the numbers and write tomorrow's first action. "
                "Never miss twice: if you miss a day, do the normal 12 the next day; do not "
                "double up.\n"
                "Marketing: organic only. Post 3 times a week (one client result, one common "
                "mistake, one free health check offer); reply to every comment and message the "
                "same day. Daily planner: Mon post a client result; Tue update Google Business "
                "Profile; Wed post a common mistake; Thu WhatsApp Status quick tip; Fri post the "
                "free health check offer.\n"
                "Friday review (30 minutes): contacts made, conversations, proposals sent, money "
                "received, one thing to change next week.\n"
                "\n"
                "PROJECTS THAT PAY LATER\n"
                "Integrated Wellth Solutions, Profuse Beauty and Ludo League SA do not count "
                "towards any target. Give them 4 hours a week in total. Put each deal in writing: "
                "what you do, what they pay, when payment starts. Profuse Beauty already has a "
                "live WordPress shop: help it sell there before spending unpaid time on a rebuild.\n"
                "\n"
                "OBSTACLES\n"
                "Delivery work eats selling time -> keep 08:00-12:00 for sales.\n"
                "Feel like building a new tool -> write it down for after day 90.\n"
                "Prospect says it is too expensive -> offer the smaller first step: the R3,950 audit.\n"
                "Week 6 has fewer than 2 retainer proposals out -> spend the next week only on "
                "follow-ups and referrals.\n"
                "\n"
                "AFTER DAY 90\n"
                "Put 10% of monthly revenue into marketing (R5,000 at R50,000), separate from "
                "overheads of up to R5,000."
            ),
            "milestones": [
                # 13 weekly milestones from the daily planner CSV + PDF weekly goals.
                {"title": "Week 1 (11-15 Jan): Raise Triple 4 retainer; list 150 names", "due_date": "2027-01-15"},
                {"title": "Week 2 (18-22 Jan): Publish 2 case studies (Triple 4, Profuse)", "due_date": "2027-01-22"},
                {"title": "Week 3 (25-29 Jan): Book and run 3 free health checks; offer R3,950 audit", "due_date": "2027-01-29"},
                {"title": "Week 4 (1-5 Feb): Send audit proposals; book 3 more health checks", "due_date": "2027-02-05"},
                {"title": "Week 5 (8-12 Feb): Deliver audit; offer retainer; Month 1 review", "due_date": "2027-02-12"},
                {"title": "Week 6 (15-19 Feb): Send 2 retainer proposals; run health checks; ask referrals", "due_date": "2027-02-19"},
                {"title": "Week 7 (22-26 Feb): Send and follow up proposals; onboard new clients", "due_date": "2027-02-26"},
                {"title": "Week 8 (1-5 Mar): Send client reports; ask happy clients for Google reviews", "due_date": "2027-03-05"},
                {"title": "Week 9 (8-12 Mar): Write a new case study; send proposals; Month 2 review", "due_date": "2027-03-12"},
                {"title": "Week 10 (15-19 Mar): Close open retainer proposals; ask for referrals", "due_date": "2027-03-19"},
                {"title": "Week 11 (23-25 Mar): Send and follow up proposals; weekly review", "due_date": "2027-03-25"},
                {"title": "Week 12 (30 Mar-2 Apr): Send client reports; close open proposals; ask referrals", "due_date": "2027-04-02"},
                {"title": "Week 13 (5-9 Apr): Close proposals; follow up unpaid invoices; set budget; draft next 90 days; 90-day review", "due_date": "2027-04-09"},
                # Month revenue targets (minimum, with the plan's planned total).
                {"title": "Month 1 target: R15,000 gross (planned R18,600)", "due_date": "2027-02-10"},
                {"title": "Month 2 target: R30,000 gross (planned R34,380)", "due_date": "2027-03-10"},
                {"title": "Month 3 target: R50,000 gross (planned R53,510)", "due_date": "2027-04-10"},
            ],
        },
        {
            "title": "6 new monthly retainers",
            "outcome": (
                "Sign 6 new monthly retainers by 10 April 2027 (3 in month 2, "
                "3 in month 3) alongside the Triple 4 retainer."
            ),
            "why": "",
            "identity": "",
            "stretch_note": (
                "Zero new retainers in month 1, then 3 in month 2 and 3 in month 3; "
                "conversations must climb from 3-4 to 6 a week."
            ),
            "first_step": "Raise the retainer with Triple 4 in week 1 (11-15 January 2027).",
            "next_step": (
                "Week 1: raise the Triple 4 retainer to £300/month on a 3-month term "
                "(fallback £150/month site care)."
            ),
            "focus_block": (
                "Keep 08:00-12:00 for selling. Follow up every open proposal within 2 days."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "Sales path: free health check -> R3,950 Visibility Audit -> monthly retainer.\n"
                "Target: 6 new monthly retainers by 10 April 2027.\n"
                "Month 1: 0 new retainers; Triple 4 to a £300/month retainer on a 3-month term "
                "(about R6,750; fallback £150/month site care only) plus the £350 still owing "
                "(R14,650 total).\n"
                "Month 2: 1 WhatsApp full, 1 AI Answers, 1 Google Business Growth.\n"
                "Month 3: 1 of each again.\n"
                "Follow up every open proposal within 2 days. Weekly sales conversations: "
                "weeks 1-2: 3-4; weeks 3-4: 4; weeks 5-8: 5; weeks 9-13: 6.\n"
                "If week 6 has fewer than 2 retainer proposals out, spend the next week only on "
                "follow-ups and referrals.\n"
                "Integrated Wellth Solutions, Profuse Beauty and Ludo League SA do not count "
                "towards this target."
            ),
            "milestones": [
                {"title": "Triple 4 retainer: £300/month (fallback £150 site care); collect £350 owed", "due_date": "2027-02-10"},
                {"title": "Month 2: 3 new retainers - WhatsApp full, AI Answers, Google Business Growth", "due_date": "2027-03-10"},
                {"title": "Month 3: 3 new retainers - one of each again", "due_date": "2027-04-10"},
            ],
        },
        {
            "title": "780 contacts in 13 weeks",
            "outcome": (
                "Make 780 outreach contacts in 13 weeks (60 per week, 12 every "
                "working day) from 11 January to 9 April 2027."
            ),
            "why": "",
            "identity": "",
            "stretch_note": "13 straight weeks at 60 contacts a week, 12 every working day.",
            "first_step": (
                "List 30 names on Tuesday 12 January, then 40 a day Wednesday to Friday "
                "(150 names in week 1)."
            ),
            "next_step": (
                "Week 1: list 150 names (30 Tue 12 Jan, 40 Wed 13, 40 Thu 14, 40 Fri 15)."
            ),
            "focus_block": (
                "First 2 hours for outreach: 08:00 4 follow-ups, 08:30 4 referral requests or "
                "warm replies, 10:00 visit 4 businesses in person."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "Daily action: 12 outreach contacts every working day (60 a week, 780 in 13 weeks). "
                "Block the first 2 hours for outreach.\n"
                "Counts: weeks 1-4 = 240 contacts; weeks 5-8 = 240 more (480 total); weeks 9-13 = "
                "300 more (780 total). Track contacts and conversations in the daily planner CSV "
                "(plans/hhd-90-day-planner-daily.csv).\n"
                "Compliance: organic only. Cold electronic marketing and calls can need consent "
                "under POPIA; use past contacts carefully, referrals, replies to enquiries and "
                "in-person visits.\n"
                "Phase goals from the plan:\n"
                "Weeks 1-2: retainer talk with Triple 4, list 150 names, publish 2 case studies "
                "with permission; 3-4 sales conversations a week.\n"
                "Weeks 3-4: free health checks that lead to paid audits; 4 conversations a week.\n"
                "Weeks 5-8: turn audits into retainers; ask every buyer for 2 referrals; "
                "5 conversations a week.\n"
                "Weeks 9-13: close retainers, deliver well, keep the pipeline full; "
                "6 conversations a week.\n"
                "Never miss twice: if you miss a day, do the normal 12 the next day; do not double up."
            ),
            "milestones": [
                {"title": "Weeks 1-4: 240 contacts (60 per week)", "due_date": "2027-02-05"},
                {"title": "Weeks 5-8: 240 more contacts (480 total)", "due_date": "2027-03-05"},
                {"title": "Weeks 9-13: 300 more contacts (780 total)", "due_date": "2027-04-09"},
            ],
        },
    ],
}


class _BufferedStore:
    """Read the store once, buffer every write in memory, flush once at the end."""

    def __init__(self, store: Any) -> None:
        self.store = store
        self.db = store.read()
        self.dirty = False

    def read(self) -> dict[str, list[dict[str, Any]]]:
        return self.db

    def write(self, db: dict[str, list[dict[str, Any]]]) -> None:
        self.db = db
        self.dirty = True

    def flush(self) -> None:
        if self.dirty:
            self.store.write(self.db)
            self.dirty = False


def apply_plan(store: Any, plan: dict[str, Any] = PLAN, dry_run: bool = False) -> dict[str, Any]:
    """Add missing plan goals + milestones to the store. Skips goals already present."""
    buffered = _BufferedStore(store)
    tracker = Tracker(buffered)
    existing_titles = {str(g.get("title", "")).strip() for g in buffered.db["goals"]}
    added_goals: list[dict[str, Any]] = []
    skipped_goals: list[str] = []

    for item in plan["goals"]:
        title = str(item["title"]).strip()
        if title in existing_titles:
            skipped_goals.append(title)
            continue
        goal = tracker.add_goal(
            title=title,
            outcome=item["outcome"],
            why=item.get("why", ""),
            identity=item.get("identity", ""),
            due_date=item.get("due_date", ""),
            priority=item.get("priority", "P2"),
            first_step=item.get("first_step", ""),
            next_step=item.get("next_step", ""),
            focus_block=item.get("focus_block", ""),
            stretch_note=item.get("stretch_note", ""),
        )
        if item.get("notes"):
            goal = tracker.update_goal(goal["id"], notes=item["notes"])
        milestone_ids: list[str] = []
        for milestone in item.get("milestones", []):
            created = tracker.add_milestone(
                goal["id"], milestone["title"], milestone.get("due_date", "")
            )
            milestone_ids.append(created["id"])
        existing_titles.add(title)
        added_goals.append(
            {"id": goal["id"], "title": goal["title"], "milestones": milestone_ids}
        )

    if not dry_run:
        buffered.flush()
    return {
        "applied": not dry_run,
        "plan": plan.get("name", ""),
        "addedGoals": added_goals,
        "skippedGoals": skipped_goals,
        "goalCount": len(buffered.db["goals"]),
        "milestoneCount": len(buffered.db["milestones"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Load the HHD 90-day plan into the goal tracker.")
    parser.add_argument(
        "--apply", action="store_true", help="Write to the configured store (default is a dry run)"
    )
    parser.add_argument("--json", action="store_true", help="Print the summary as JSON")
    args = parser.parse_args()

    store = get_store()
    backend = "google sheets" if hasattr(store, "spreadsheet") else "json"
    summary = apply_plan(store, PLAN, dry_run=not args.apply)

    if args.json:
        print(json.dumps({"backend": backend, **summary}, ensure_ascii=False, indent=2))
        return 0

    print(f"Backend: {backend}")
    print(f"Mode: {'APPLY (written)' if args.apply else 'DRY RUN (nothing written; add --apply)'}")
    for g in summary["addedGoals"]:
        print(f"  + {g['id']} {g['title']} ({len(g['milestones'])} milestones)")
    for title in summary["skippedGoals"]:
        print(f"  = skipped (already exists): {title}")
    print(
        f"Store now has {summary['goalCount']} goals and "
        f"{summary['milestoneCount']} milestones."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
