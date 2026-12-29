"""Sample snapshot for ?preview=1 so the cloned dashboard can be seen populated
without writing invented goals to the user's real Google Sheet.
"""

from __future__ import annotations

from datetime import date, timedelta

from goal_tracker.tracker import RECOVERY_REMINDER
from goal_tracker.protocols import BUSINESS_RULES, PROTOCOLS, RULES_SOURCE


def preview_bootstrap() -> dict:
    today = date.today()
    today_s = today.isoformat()
    week_start = (today - timedelta(days=6)).isoformat()
    due1 = (today + timedelta(days=12)).isoformat()
    due2 = (today + timedelta(days=25)).isoformat()

    goals = [
        {
            "id": "G001", "title": "Launch side project",
            "outcome": "Ship the 2027 goal-tracking system",
            "why": "Hard goals earn respect", "identity": "I am someone who ships hard things",
            "stretch_note": "Beyond current pace", "first_step": "Write the one-page spec",
            "next_step": "Send 10 personalised audit offers", "focus_block": "Mon-Fri 07:00-09:00",
            "priority": "P1", "status": "active", "progress": 70, "due_date": due1,
            "notes": "", "created_at": today_s, "updated_at": today_s, "completed_at": "",
            "milestones_total": 10, "milestones_done": 7,
        },
        {
            "id": "G002", "title": "Read 24 books",
            "outcome": "Finish 24 books in 2027",
            "why": "Sharpen thinking", "identity": "I am someone who keeps learning",
            "stretch_note": "Two books a month", "first_step": "Pick the first 4 titles",
            "next_step": "Read 30 pages", "focus_block": "Evenings",
            "priority": "P2", "status": "active", "progress": 63, "due_date": due2,
            "notes": "", "created_at": today_s, "updated_at": today_s, "completed_at": "",
            "milestones_total": 24, "milestones_done": 15,
        },
        {
            "id": "G003", "title": "Exercise 4x/week",
            "outcome": "Four sessions every week",
            "why": "Recovery is part of the pursuit", "identity": "I am someone who protects energy",
            "stretch_note": "Add a fourth session", "first_step": "Book four slots",
            "next_step": "Complete session 4 this week", "focus_block": "06:00-07:00",
            "priority": "P3", "status": "active", "progress": 75, "due_date": "",
            "notes": "", "created_at": today_s, "updated_at": today_s, "completed_at": "",
            "milestones_total": 4, "milestones_done": 3,
        },
    ]
    milestones = [
        {"id": "M001", "goal_id": "G001", "title": "Draft Q4 content plan", "due_date": today_s, "status": "done", "order": 1, "done_at": today_s},
        {"id": "M002", "goal_id": "G001", "title": "Send invoice to client", "due_date": today_s, "status": "todo", "order": 2, "done_at": ""},
        {"id": "M003", "goal_id": "G001", "title": "Review marketing metrics", "due_date": (today + timedelta(days=2)).isoformat(), "status": "todo", "order": 3, "done_at": ""},
        {"id": "M004", "goal_id": "G002", "title": "Read 30 pages", "due_date": (today + timedelta(days=1)).isoformat(), "status": "todo", "order": 1, "done_at": ""},
    ]
    checkins = [
        {
            "id": f"C{i:03d}", "date": (today - timedelta(days=i - 1)).isoformat(),
            "goal_id": "G001" if i % 2 else "G002",
            "did_today": "Protected focus on the hard goal",
            "blockers": "", "next_step": "Keep the first block", "progress_after": "",
            "identity_evidence": "Hard task first" if i % 2 == 0 else "",
            "recovery": "Cutoff at 20:00" if i % 3 == 0 else "",
            "energy": 7, "created_at": today_s,
        }
        for i in range(1, 7)
    ]
    daily_plan = {
        "date": today_s,
        "goal": {k: goals[0][k] for k in ("id", "title", "outcome", "identity", "priority", "progress", "due_date")},
        "protocol": "10 - The daily protocol + 7 - Protected focus",
        "focus_block_1": "Deep block 1 (hardest task first): Send 10 personalised audit offers",
        "focus_block_2": "Deep block 2 (next milestone): Send invoice to client",
        "protected_focus": "Mon-Fri 07:00-09:00",
        "first_step": goals[0]["first_step"],
        "next_step": goals[0]["next_step"],
        "open_milestones": [m for m in milestones if m["status"] != "done"],
        "review_prompt": "Did you move the goal today? Record a check-in.",
        "recovery": RECOVERY_REMINDER,
    }
    weekly_review = {
        "period": {"start": week_start, "end": today_s},
        "goals": [{k: g[k] for k in ("id", "title", "status", "priority", "progress", "due_date", "next_step", "milestones_done", "milestones_total")} | {"checkins_this_period": 3, "last_checkin": today_s} for g in goals],
        "checkins": checkins,
        "milestones_done": [{"id": milestones[0]["id"], "goal_id": "G001", "title": milestones[0]["title"]}],
        "identity_evidence": [{"date": c["date"], "goal_id": c["goal_id"], "identity_evidence": c["identity_evidence"]} for c in checkins if c["identity_evidence"]],
        "recovery": [{"date": c["date"], "recovery": c["recovery"], "energy": c["energy"]} for c in checkins if c["recovery"]],
        "stalled_goals": [{"id": "G003", "title": "Exercise 4x/week", "last_checkin": ""}],
        "overdue": [],
        "due_soon": [{"type": "goal", "id": "G001", "title": "Launch side project", "due_date": due1}],
        "protocol_prompts": [
            "2. Early wall: where did doubt or resistance show up, and did you stay with it?",
            "6. Clear next steps: what is the single next step for each active goal?",
            "8. Identity shift: what is one piece of evidence that you are becoming the person who does this?",
        ],
    }
    return {
        "preview": True,
        "storage": "preview",
        "sheetTitle": "Sample preview",
        "sheetId": "",
        "dailyPlan": daily_plan,
        "weeklyReview": weekly_review,
        "goals": goals,
        "milestones": milestones,
        "protocols": list(PROTOCOLS),
        "rules": list(BUSINESS_RULES),
        "rulesSource": RULES_SOURCE,
    }
