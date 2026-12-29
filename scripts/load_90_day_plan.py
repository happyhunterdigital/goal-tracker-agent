"""Load (or sync) the Happy Hunter Digital 90-day plan into the tracker.

Revision 2 (29 December 2026) applies six scaling fixes to the plan:
* Months 1-3 total shown as R106,490 planned vs R95,000 floor, with a pricing
  key so the Month 2-3 arithmetic is auditable.
* Holiday weeks 11-12 marked as 36 and 48 contacts; three Saturday buffer days
  (20 Mar, 27 Mar, 3 Apr: 12 each) keep the 780-contact goal intact.
* Morning sales block batched: Tue/Thu in-person routes, Mon/Wed/Fri
  WhatsApp/phone/referral follow-ups, 13:00-15:00 call window protected.
* Delivery capacity moved from 8 to 12-16 hrs/week; partner projects capped;
  scope boundaries on custom builds.
* Daily planner CSV gains Channel and Next_Step_Due columns.
* Triple 4 fallback gated in Week 1: a £150 site-care fallback triggers the
  extra R3,950 audit in the Weeks 3-4 health-check cycle.

Sources:
* plans/hhd-90-day-plan-2027.pdf (original, prepared 29 Dec 2026)
* plans/hhd-90-day-plan-2027-rev2.pdf (this revision)
* plans/hhd-90-day-planner-daily.csv (daily planner)

Run a dry run (default) or sync the plan to the configured store:

    .\\.venv\\Scripts\\python.exe scripts\\load_90_day_plan.py
    .\\.venv\\Scripts\\python.exe scripts\\load_90_day_plan.py --apply

Idempotent: goals are matched by title and updated in place, milestones are
matched by due date (renamed/added as needed), and why/identity are never
overwritten so the owner's own reasons stay intact.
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

PRICING_KEY = (
    "PRICING KEY (so every month adds up)\n"
    "- Visibility Audit: R3,950 once-off.\n"
    "- Online store: R8,500 once-off.\n"
    "- WhatsApp bot: R2,730 once-off (planning price used by this plan's totals; the "
    "catalogue WhatsApp Bot Setup is from R4,950 - confirm before quoting. At R4,950 add "
    "R2,220 to Month 2 and R4,440 to Month 3).\n"
    "- WhatsApp full retainer: R6,500/month (WhatsApp Marketing Full Package).\n"
    "- AI Answers retainer: R5,950/month (AI Answers Optimization).\n"
    "- Google Business Growth retainer: R3,950/month (Google Business Growth Plan).\n"
    "- Triple 4: £300/month = R6,750; £150/month site-care fallback = R3,375; "
    "£350 balance = R7,875. FX R22.50 to the pound, rounded up to the next R25 "
    "(so Month 1 £350 + £300 = R14,650)."
)

PLAN: dict[str, Any] = {
    "name": "HHD 90-Day Plan to R50,000 a Month - Revision 2 (11 Jan - 10 Apr 2027)",
    "sources": [
        "plans/hhd-90-day-plan-2027.pdf",
        "plans/hhd-90-day-plan-2027-rev2.pdf",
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
                "Month 3 target is more than triple the month 1 floor: R15,000 in month 1, "
                "R30,000 in month 2, R50,000 in month 3. Months 1-3 planned R106,490 vs "
                "R95,000 floor."
            ),
            "first_step": (
                "Run the Triple 4 gate in Week 1: confirm the £350 balance schedule and "
                "pitch the £300/month retainer."
            ),
            "next_step": (
                "Week 1 (11-15 Jan): Triple 4 gate - confirm the £350 balance schedule and "
                "pitch the £300/month retainer; list 150 names; publish the daily posts."
            ),
            "focus_block": (
                "08:00-12:00 selling block (Mon/Wed/Fri WhatsApp/phone follow-ups; Tue/Thu "
                "in-person routes); 13:00-15:00 calls and proposals; delivery 12-16 hrs/week."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "OFFER LADDER\n"
                "Free health check -> R3,950 Visibility Audit -> monthly retainer.\n"
                "\n"
                + PRICING_KEY
                + "\n"
                "\n"
                "MONTHLY TARGETS (floor -> planned)\n"
                "Month 1 (11 Jan-10 Feb): R15,000 floor -> R18,600 planned = £350 + £300 "
                "retainer R14,650 + 1 Visibility Audit R3,950.\n"
                "Month 2 (11 Feb-10 Mar): R30,000 floor -> R34,380 planned = Triple 4 R6,750 "
                "+ WhatsApp full R6,500 + AI Answers R5,950 + Google Business Growth R3,950 "
                "+ online store R8,500 + WhatsApp bot R2,730.\n"
                "Month 3 (11 Mar-10 Apr): R50,000 floor -> R53,510 planned = Triple 4 R6,750 "
                "+ Month 2 retainers again R16,400 + one of each new R16,400 + online store "
                "R8,500 + 2 WhatsApp bots R5,460.\n"
                "Months 1-3: R95,000 floor -> R106,490 planned (+R11,490 above the floor).\n"
                "\n"
                "TRIPLE 4 - WEEK 1 GATE (decide by Fri 15 Jan)\n"
                "- Confirm the £350 balance payment schedule and pitch the £300/month retainer "
                "(3-month term) in Week 1.\n"
                "- Included: site care and fixes up to 4 hours a month, SEO and AI search "
                "visibility, monthly report. Excluded: ad spend, third-party fees, new "
                "features (quote separately).\n"
                "- If Triple 4 takes the £150/month site-care fallback (R3,375): the plan "
                "loses R3,375 a month. Trigger one extra R3,950 Visibility Audit in the "
                "Weeks 3-4 health-check cycle immediately, not in Month 3.\n"
                "  Fallback math: Month 1 = £350 + £150 R11,250 + audit R3,950 = R15,200 "
                "(R19,150 with the extra audit); Month 2 = R31,005; Month 3 = R50,135. "
                "Total R96,340 (R100,290 with the extra audit).\n"
                "- If Triple 4 says no to any retainer: Month 1 = £350 R7,875 + audit R3,950 "
                "= R11,825; Month 3 = R46,760; one extra audit (R3,950) takes Month 3 to "
                "R50,710.\n"
                "\n"
                "YEAR (gross floor targets; review months 4-12 after day 90)\n"
                "Months 1-3: R15k, R30k, R50k = R95,000 floor / R106,490 planned.\n"
                "Months 4-6: R50k, R55k, R60k = R165,000.\n"
                "Months 7-9: R60k, R65k, R70k = R195,000.\n"
                "Months 10-12: R70k, R75k, R80k = R225,000.\n"
                "Year: R680,000 floor.\n"
                "\n"
                "WEEKLY RHYTHM AND CAPACITY\n"
                "About 40-48 hours a week: 24 selling, 12-16 delivery, 4 content, 0-4 partner "
                "projects. Partner projects (Integrated Wellth Solutions, Profuse Beauty, "
                "Ludo League SA) are capped at 4 hours in total and come out of delivery "
                "slack, never out of the 08:00-12:00 selling block or the 13:00-15:00 call "
                "window.\n"
                "Delivery guardrail: 2 online stores and 3 WhatsApp bots are sold in the 60 "
                "days of Months 2-3. Scope boundaries on every custom build quote: fixed "
                "deliverables in writing; excluded items (ad spend, third-party fees, extra "
                "pages, new features) quoted separately; the delivery clock starts when "
                "content and access are received. If delivery runs past 16 hours a week for "
                "2 weeks in a row, pause new build sales and sell the R3,950 audit until "
                "delivery is back under 16 hours a week.\n"
                "\n"
                "MORNING SALES BLOCK\n"
                "- Mon/Wed/Fri (high-velocity follow-ups): 08:00 send 4 follow-ups; 08:30 make "
                "4 referral requests or warm replies; 10:00 make 4 WhatsApp or phone touches.\n"
                "- Tue/Thu (route days): 08:00 send 4 follow-ups; 08:30 make 4 referral "
                "requests or warm replies; 10:00-12:00 visit 4 businesses in person on a "
                "route set the evening before. Add a third route day only if the pipeline is "
                "behind.\n"
                "- 13:00-15:00: sales calls and send proposals. No visits or delivery in this "
                "window.\n"
                "- 15:00-16:30: client work. 16:30: log the numbers and write tomorrow's first "
                "action.\n"
                "Never miss twice: if you miss a day, do the normal 12 the next day; do not "
                "double up.\n"
                "\n"
                "HOLIDAY-ADJUSTED CONTACT WEEKS\n"
                "The 13 weeks have 62 working days in the daily planner: Week 11 (Tue 23-Thu "
                "25 Mar, 3 days) = 36 contacts; Week 12 (Tue 30 Mar-Fri 2 Apr, 4 days) = 48 "
                "contacts. Working days total 744.\n"
                "Three Saturday buffer days add 36 catch-up contacts (12 each): Sat 20 Mar, "
                "Sat 27 Mar, Sat 3 Apr. Total = 744 + 36 = 780.\n"
                "\n"
                "MARKETING\n"
                "Organic only. Post 3 times a week (one client result, one common mistake, "
                "one free health check offer); reply to every comment and message the same "
                "day. Daily planner: Mon post a client result; Tue update Google Business "
                "Profile; Wed post a common mistake; Thu WhatsApp Status quick tip; Fri post "
                "the free health check offer.\n"
                "Friday review (30 minutes): contacts made, conversations, proposals sent, "
                "money received, one thing to change next week. Log contacts and "
                "conversations in plans/hhd-90-day-planner-daily.csv; the Channel and "
                "Next_Step_Due columns record where the lead came from and the next "
                "follow-up date (every open proposal within 2 days).\n"
                "\n"
                "PROJECTS THAT PAY LATER\n"
                "Integrated Wellth Solutions, Profuse Beauty and Ludo League SA do not count "
                "towards any target. Give them 4 hours a week in total (0-4 partner hours), "
                "never more. Put each deal in writing: what you do, what they pay, when "
                "payment starts. Profuse Beauty already has a live WordPress shop: help it "
                "sell there before spending unpaid time on a rebuild.\n"
                "\n"
                "OBSTACLES\n"
                "Delivery work eats the selling time -> keep 08:00-12:00 for sales; Tue/Thu "
                "routes start only after the 08:00 and 08:30 blocks.\n"
                "Feel like building a new tool -> write it down for after day 90.\n"
                "Prospect says it is too expensive -> offer the smaller first step: the "
                "R3,950 audit.\n"
                "Week 6 has fewer than 2 retainer proposals out -> spend the next week only "
                "on follow-ups and referrals.\n"
                "Delivery runs past 16 hrs/week for 2 weeks -> pause new build sales and sell "
                "audits.\n"
                "Triple 4 takes the £150 site-care fallback -> trigger the extra R3,950 audit "
                "in Weeks 3-4, not Month 3.\n"
                "\n"
                "AFTER DAY 90\n"
                "Put 10% of monthly revenue into marketing (R5,000 at R50,000), separate from "
                "overheads of up to R5,000."
            ),
            "milestones": [
                # 13 weekly milestones from the daily planner CSV + PDF weekly goals.
                {"title": "Week 1 (11-15 Jan): Triple 4 gate - confirm £350 schedule, pitch £300/mo; list 150 names", "due_date": "2027-01-15"},
                {"title": "Week 2 (18-22 Jan): Publish 2 case studies (Triple 4, Profuse)", "due_date": "2027-01-22"},
                {"title": "Week 3 (25-29 Jan): Book and run 3 free health checks; offer R3,950 audit (+extra audit if £150 fallback)", "due_date": "2027-01-29"},
                {"title": "Week 4 (1-5 Feb): Send audit proposals; book 3 more health checks", "due_date": "2027-02-05"},
                {"title": "Week 5 (8-12 Feb): Deliver audit; offer retainer; Month 1 review", "due_date": "2027-02-12"},
                {"title": "Week 6 (15-19 Feb): Send 2 retainer proposals; run health checks; ask referrals", "due_date": "2027-02-19"},
                {"title": "Week 7 (22-26 Feb): Send and follow up proposals; onboard new clients", "due_date": "2027-02-26"},
                {"title": "Week 8 (1-5 Mar): Send client reports; ask happy clients for Google reviews", "due_date": "2027-03-05"},
                {"title": "Week 9 (8-12 Mar): Write a new case study; send proposals; Month 2 review", "due_date": "2027-03-12"},
                {"title": "Week 10 (15-19 Mar): Close open retainer proposals; ask for referrals", "due_date": "2027-03-19"},
                {"title": "Week 11 (23-25 Mar): Send and follow up proposals; weekly review (36 contacts, 3-day week)", "due_date": "2027-03-25"},
                {"title": "Week 12 (30 Mar-2 Apr): Send client reports; close open proposals; ask referrals (48 contacts, 4-day week)", "due_date": "2027-04-02"},
                {"title": "Week 13 (5-9 Apr): Close proposals; follow up unpaid invoices; set budget; draft next 90 days; 90-day review", "due_date": "2027-04-09"},
                # Month revenue targets (floor, with the plan's planned total).
                {"title": "Month 1 target: R15,000 gross floor (planned R18,600)", "due_date": "2027-02-10"},
                {"title": "Month 2 target: R30,000 gross floor (planned R34,380)", "due_date": "2027-03-10"},
                {"title": "Month 3 target: R50,000 gross floor (planned R53,510)", "due_date": "2027-04-10"},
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
                "conversations must climb from 3-4 to 6 a week. Triple 4's fallback gate is "
                "decided in Week 1."
            ),
            "first_step": (
                "Week 1 gate (by Fri 15 Jan): confirm the £350 balance schedule and pitch "
                "the £300/month retainer."
            ),
            "next_step": (
                "Week 1 gate: confirm the £350 balance schedule and pitch the £300/month "
                "retainer; if Triple 4 takes £150 site care only, book the extra R3,950 "
                "audit in Weeks 3-4."
            ),
            "focus_block": (
                "Keep 08:00-12:00 and 13:00-15:00 for selling. Follow up every open proposal "
                "within 2 days (Next_Step_Due)."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "Sales path: free health check -> R3,950 Visibility Audit -> monthly retainer.\n"
                "Target: 6 new monthly retainers by 10 April 2027.\n"
                "Month 1: 0 new retainers. Week 1 gate (decide by Fri 15 Jan): confirm the "
                "£350 balance payment schedule and pitch Triple 4 a £300/month retainer on a "
                "3-month term (R6,750; fallback £150/month site care only, R3,375).\n"
                "If Triple 4 takes the £150 site-care fallback: trigger one extra R3,950 "
                "Visibility Audit in the Weeks 3-4 health-check cycle immediately (do not "
                "wait for Month 3). The fallback still clears the three monthly floors "
                "(R15,200 / R31,005 / R50,135) but leaves almost no cushion; the extra audit "
                "adds R3,950 (Month 1 becomes R19,150).\n"
                "Month 2: 1 WhatsApp full (R6,500/month), 1 AI Answers (R5,950/month), "
                "1 Google Business Growth (R3,950/month).\n"
                "Month 3: one of each again. Month 3 counts the Month 2 retainers again plus "
                "the three new ones.\n"
                "Follow up every open proposal within 2 days (use Next_Step_Due in the daily "
                "planner CSV).\n"
                "Weekly sales conversations: weeks 1-2: 3-4; weeks 3-4: 4; weeks 5-8: 5; "
                "weeks 9-13: 6.\n"
                "If week 6 has fewer than 2 retainer proposals out, spend the next week only "
                "on follow-ups and referrals.\n"
                "Delivery capacity: 12-16 hours a week. Scope boundaries on every custom "
                "build quote (see G001 notes). If delivery runs past 16 hrs/week for 2 weeks "
                "in a row, pause new build sales and sell audits.\n"
                "Integrated Wellth Solutions, Profuse Beauty and Ludo League SA do not count "
                "towards this target."
            ),
            "milestones": [
                {"title": "Week 1 gate (by 15 Jan): confirm £350 balance schedule; pitch £300/mo retainer; if £150 site care, book +1 R3,950 audit in Weeks 3-4", "due_date": "2027-01-15"},
                {"title": "Month 2: 3 new retainers - WhatsApp full (R6,500), AI Answers (R5,950), Google Business Growth (R3,950)", "due_date": "2027-03-10"},
                {"title": "Month 3: 3 new retainers - one of each again", "due_date": "2027-04-10"},
            ],
        },
        {
            "title": "780 contacts in 13 weeks",
            "outcome": (
                "Make 780 outreach contacts in 13 weeks: 12 every working day (744 across "
                "62 working days; Weeks 11 and 12 are 36 and 48) plus 36 on three Saturday "
                "buffer days (20 Mar, 27 Mar, 3 Apr) from 11 January to 9 April 2027."
            ),
            "why": "",
            "identity": "",
            "stretch_note": (
                "13 straight weeks with two public-holiday-shortened weeks (Week 11 = 36 "
                "contacts, Week 12 = 48); three Saturday buffer days protect the 780 total."
            ),
            "first_step": (
                "List 30 names on Tuesday 12 January, then 40 a day Wednesday to Friday "
                "(150 names in week 1)."
            ),
            "next_step": (
                "Week 1: list 150 names (30 Tue 12 Jan, 40 Wed 13, 40 Thu 14, 40 Fri 15)."
            ),
            "focus_block": (
                "First 2 hours for outreach: 08:00 4 follow-ups, 08:30 4 referral requests or "
                "warm replies; 10:00 Tue/Thu in-person route (4 visits) or Mon/Wed/Fri 4 "
                "WhatsApp/phone touches."
            ),
            "priority": "P1",
            "due_date": "2027-04-10",
            "notes": (
                "Daily action: 12 outreach contacts every working day.\n"
                "Counts (holiday-adjusted): 62 working days x 12 = 744 contacts; three "
                "Saturday buffer days add 36 (12 each) = 780 total.\n"
                "Week targets: 60 contacts a week except Week 11 = 36 (Tue 23-Thu 25 Mar, "
                "3 days) and Week 12 = 48 (Tue 30 Mar-Fri 2 Apr, 4 days) on working days.\n"
                "Buffer days: Sat 20 Mar, Sat 27 Mar, Sat 3 Apr - 12 catch-up contacts each.\n"
                "Cumulative: weeks 1-4 = 240; weeks 5-8 = 480 total; weeks 9-13 working days "
                "= +264 (744 total); buffer days = +36 (780 total).\n"
                "Morning block: Mon/Wed/Fri high-velocity WhatsApp/phone/referral follow-ups "
                "(08:00 4 follow-ups, 08:30 4 referral requests or warm replies, 10:00 4 "
                "WhatsApp/phone touches); Tue/Thu route days: 08:00 4 follow-ups, 08:30 4 "
                "referral requests or warm replies, 10:00-12:00 4 in-person visits on a "
                "route set the evening before. 13:00-15:00 stays reserved for sales calls "
                "and proposals.\n"
                "Planner: plans/hhd-90-day-planner-daily.csv now has Channel and "
                "Next_Step_Due columns. Channel = WhatsApp / phone / in person / referral / "
                "email. Next_Step_Due = date of the next follow-up; every open proposal gets "
                "a follow-up within 2 days.\n"
                "Compliance: organic only. Cold electronic marketing and calls can need "
                "consent under POPIA; use past contacts carefully, referrals, replies to "
                "enquiries and in-person visits.\n"
                "Phase goals from the plan:\n"
                "Weeks 1-2: retainer talk with Triple 4 (gate in Week 1), list 150 names, "
                "publish 2 case studies with permission; 3-4 sales conversations a week.\n"
                "Weeks 3-4: free health checks that lead to paid audits (extra audit booked "
                "here if Triple 4 took the £150 site-care fallback); 4 conversations a week.\n"
                "Weeks 5-8: turn audits into retainers; ask every buyer for 2 referrals; "
                "5 conversations a week.\n"
                "Weeks 9-13: close retainers, deliver well, keep the pipeline full; "
                "6 conversations a week. Week 11 = 36 contacts (3 days), Week 12 = 48 "
                "contacts (4 days); 3 buffer days cover the 36-contact gap.\n"
                "Never miss twice: if you miss a day, do the normal 12 the next day; do not "
                "double up."
            ),
            "milestones": [
                {"title": "Weeks 1-4: 240 contacts (60 per week)", "due_date": "2027-02-05"},
                {"title": "Weeks 5-8: 240 more contacts (480 total)", "due_date": "2027-03-05"},
                {"title": "Buffer days: +36 catch-up contacts (12 each) on Sat 20 Mar, Sat 27 Mar, Sat 3 Apr", "due_date": "2027-04-03"},
                {"title": "Weeks 9-13 working days: +264 contacts (744 total; Week 11 = 36, Week 12 = 48)", "due_date": "2027-04-09"},
            ],
        },
    ],
}

GOAL_PLAN_FIELDS = (
    "outcome",
    "stretch_note",
    "first_step",
    "next_step",
    "focus_block",
    "priority",
    "due_date",
    "notes",
)


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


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


def _sync_milestones(
    tracker: Tracker,
    buffered: _BufferedStore,
    goal_id: str,
    specs: list[dict[str, Any]],
) -> dict[str, int]:
    """Match existing milestones to the plan by due date, rename/add, re-sequence."""
    existing = sorted(
        [m for m in buffered.db["milestones"] if m.get("goal_id") == goal_id],
        key=lambda m: (_clean(m.get("due_date")) or "9999-12-31", _clean(m.get("id"))),
    )
    remaining = [dict(spec) for spec in specs]
    unmatched_old: list[dict[str, Any]] = []
    matched: list[tuple[dict[str, Any], dict[str, Any]]] = []

    for old in existing:
        due = _clean(old.get("due_date"))
        index = next(
            (i for i, spec in enumerate(remaining) if _clean(spec.get("due_date")) == due),
            None,
        )
        if index is None:
            unmatched_old.append(old)
        else:
            matched.append((old, remaining.pop(index)))

    # Pair leftover old milestones with leftover new specs in order (rename in place).
    pair_count = min(len(unmatched_old), len(remaining))
    for old, spec in zip(unmatched_old[:pair_count], remaining[:pair_count]):
        matched.append((old, spec))
    remaining = remaining[pair_count:]

    added = 0
    updated = 0
    for old, spec in matched:
        new_title = _clean(spec["title"])
        new_due = _clean(spec.get("due_date", ""))
        if _clean(old.get("title")) != new_title or _clean(old.get("due_date")) != new_due:
            tracker.update_milestone(old["id"], title=new_title, due_date=new_due)
            updated += 1

    for spec in remaining:
        tracker.add_milestone(
            goal_id, _clean(spec["title"]), _clean(spec.get("due_date", ""))
        )
        added += 1

    # Keep the display order equal to the due-date order.
    current = sorted(
        [m for m in buffered.db["milestones"] if m.get("goal_id") == goal_id],
        key=lambda m: (_clean(m.get("due_date")) or "9999-12-31", _clean(m.get("id"))),
    )
    for order, milestone in enumerate(current, start=1):
        if int(milestone.get("order") or 0) != order:
            tracker.update_milestone(milestone["id"], order=order)

    return {"added": added, "updated": updated}


def apply_plan(
    store: Any, plan: dict[str, Any] = PLAN, dry_run: bool = False
) -> dict[str, Any]:
    """Create or sync the plan goals + milestones. Never touches why/identity."""
    buffered = _BufferedStore(store)
    tracker = Tracker(buffered)
    goals_by_title = {_clean(g.get("title")): g for g in buffered.db["goals"]}
    added_goals: list[dict[str, Any]] = []
    updated_goals: list[dict[str, Any]] = []
    milestones_added = 0
    milestones_updated = 0

    for item in plan["goals"]:
        title = _clean(item["title"])
        goal = goals_by_title.get(title)
        if goal is None:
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
            goals_by_title[title] = goal
            added_goals.append({"id": goal["id"], "title": goal["title"]})
        else:
            changes: dict[str, str] = {}
            for field in GOAL_PLAN_FIELDS:
                value = _clean(item.get(field, ""))
                if field == "priority":
                    value = (value or "P2").upper()
                if _clean(goal.get(field)) != value:
                    changes[field] = value
            if changes:
                goal = tracker.update_goal(goal["id"], **changes)
            updated_goals.append(
                {
                    "id": goal["id"],
                    "title": goal["title"],
                    "changedFields": sorted(changes),
                }
            )

        sync = _sync_milestones(tracker, buffered, goal["id"], item.get("milestones", []))
        milestones_added += sync["added"]
        milestones_updated += sync["updated"]

    if not dry_run:
        buffered.flush()
    return {
        "applied": not dry_run,
        "plan": plan.get("name", ""),
        "addedGoals": added_goals,
        "updatedGoals": updated_goals,
        "milestonesAdded": milestones_added,
        "milestonesUpdated": milestones_updated,
        "goalCount": len(buffered.db["goals"]),
        "milestoneCount": len(buffered.db["milestones"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Load or sync the HHD 90-day plan into the goal tracker.")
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
    print(f"Plan: {summary['plan']}")
    print(
        "Mode: "
        + ("APPLY (written)" if args.apply else "DRY RUN (nothing written; add --apply)")
    )
    for g in summary["addedGoals"]:
        print(f"  + added {g['id']} {g['title']}")
    for g in summary["updatedGoals"]:
        changed = ", ".join(g["changedFields"]) or "no field changes"
        print(f"  = synced {g['id']} {g['title']} ({changed})")
    print(
        f"Milestones: +{summary['milestonesAdded']} added, "
        f"{summary['milestonesUpdated']} updated."
    )
    print(
        f"Store now has {summary['goalCount']} goals and "
        f"{summary['milestoneCount']} milestones."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
