"""Goal tracker domain logic (framework-agnostic, pure Python).

Implements the 2027 Goal Strategy protocols as concrete fields and reviews:
goals carry outcome, why, identity, stretch note, first step, next step and
focus block; milestones break goals down; check-ins record evidence, affected
progress and recovery; daily_plan / weekly_review turn the sheet into coaching.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from typing import Any

from .protocols import BUSINESS_RULES, PROTOCOLS
from .storage import get_store

# South Africa Standard Time is a fixed UTC+2 with no daylight saving, so a
# fixed offset avoids the Windows IANA tzdata dependency.
TZ = timezone(timedelta(hours=2))
PRIORITIES = ("P1", "P2", "P3")
STATUSES = ("active", "paused", "blocked", "done", "archived")
GOAL_EDITABLE = (
    "title",
    "outcome",
    "why",
    "identity",
    "stretch_note",
    "first_step",
    "next_step",
    "focus_block",
    "priority",
    "status",
    "progress",
    "due_date",
    "notes",
)

RECOVERY_REMINDER = (
    "Recovery is part of the pursuit: set a daily cutoff, step away this evening "
    "and protect your sleep so you return sharper."
)


def _today() -> date:
    return datetime.now(TZ).date()


def _now_iso() -> str:
    return datetime.now(TZ).isoformat(timespec="seconds")


def _clean(value: Any) -> str:
    return "" if value is None else str(value).strip()


def _parse_date(value: Any, field: str = "date", allow_empty: bool = True) -> str:
    text = _clean(value)
    if not text:
        if allow_empty:
            return ""
        raise ValueError(f"{field} is required (YYYY-MM-DD).")
    try:
        return date.fromisoformat(text).isoformat()
    except ValueError as exc:
        raise ValueError(f"{field} must be YYYY-MM-DD, got {text!r}.") from exc


def _next_id(records: list[dict[str, Any]], prefix: str) -> str:
    highest = 0
    for record in records:
        rid = _clean(record.get("id"))
        if rid.startswith(prefix):
            tail = rid[len(prefix):]
            if tail.isdigit():
                highest = max(highest, int(tail))
    return f"{prefix}{highest + 1:03d}"


def _priority_rank(priority: str) -> int:
    try:
        return PRIORITIES.index(priority)
    except ValueError:
        return len(PRIORITIES)


def _goal_sort_key(goal: dict[str, Any]) -> tuple[int, str, int]:
    return (
        _priority_rank(_clean(goal.get("priority"))),
        _clean(goal.get("due_date")) or "9999-12-31",
        int(goal.get("progress") or 0),
    )


def _find(records: list[dict[str, Any]], rid: str, label: str) -> dict[str, Any]:
    rid = _clean(rid).upper()
    for record in records:
        if _clean(record.get("id")).upper() == rid:
            return record
    raise ValueError(f"{label} {rid!r} was not found.")


def _goal_id(goal_id: str, goals: list[dict[str, Any]]) -> dict[str, Any]:
    return _find(goals, goal_id, "Goal")


class Tracker:
    """Read-modify-write goal operations on a store (JSON file or Google Sheet)."""

    def __init__(self, store: Any | None = None) -> None:
        self.store = store if store is not None else get_store()

    # ------------------------------------------------------------------ read
    def _read(self) -> dict[str, list[dict[str, Any]]]:
        return self.store.read()

    def _write(self, db: dict[str, list[dict[str, Any]]]) -> None:
        self.store.write(db)

    # ---------------------------------------------------------------- goals
    def add_goal(
        self,
        title: str,
        outcome: str,
        why: str = "",
        identity: str = "",
        due_date: str = "",
        priority: str = "P2",
        first_step: str = "",
        next_step: str = "",
        focus_block: str = "",
        stretch_note: str = "",
    ) -> dict[str, Any]:
        title = _clean(title)
        outcome = _clean(outcome)
        if not title:
            raise ValueError("title is required.")
        if not outcome:
            raise ValueError("outcome is required (the hard outcome you actually want).")
        priority = _clean(priority).upper() or "P2"
        if priority not in PRIORITIES:
            raise ValueError(f"priority must be one of {PRIORITIES}, got {priority!r}.")
        due_date = _parse_date(due_date, "due_date")
        db = self._read()
        now = _now_iso()
        goal = {
            "id": _next_id(db["goals"], "G"),
            "title": title,
            "outcome": outcome,
            "why": _clean(why),
            "identity": _clean(identity),
            "stretch_note": _clean(stretch_note),
            "first_step": _clean(first_step),
            "next_step": _clean(next_step),
            "focus_block": _clean(focus_block),
            "priority": priority,
            "status": "active",
            "progress": 0,
            "due_date": due_date,
            "notes": "",
            "created_at": now,
            "updated_at": now,
            "completed_at": "",
        }
        db["goals"].append(goal)
        self._write(db)
        return goal

    def list_goals(self, status: str = "active", priority: str = "") -> list[dict[str, Any]]:
        db = self._read()
        status = _clean(status).lower()
        priority = _clean(priority).upper()
        results: list[dict[str, Any]] = []
        for goal in db["goals"]:
            if status and status != "all" and _clean(goal.get("status")).lower() != status:
                continue
            if priority and _clean(goal.get("priority")).upper() != priority:
                continue
            item = dict(goal)
            ms = [m for m in db["milestones"] if m.get("goal_id") == goal["id"]]
            item["milestones_total"] = len(ms)
            item["milestones_done"] = sum(1 for m in ms if m.get("status") == "done")
            results.append(item)
        results.sort(key=_goal_sort_key)
        return results

    def get_goal(self, goal_id: str) -> dict[str, Any]:
        db = self._read()
        goal = _goal_id(goal_id, db["goals"])
        milestones = [m for m in db["milestones"] if m.get("goal_id") == goal["id"]]
        milestones.sort(key=lambda m: (int(m.get("order") or 0), _clean(m.get("id"))))
        checkins = [c for c in db["checkins"] if c.get("goal_id") == goal["id"]]
        checkins.sort(key=lambda c: (_clean(c.get("date")), _clean(c.get("id"))))
        return {"goal": goal, "milestones": milestones, "checkins": checkins}

    def update_goal(self, goal_id: str, **changes: Any) -> dict[str, Any]:
        db = self._read()
        goal = _goal_id(goal_id, db["goals"])
        updates: dict[str, Any] = {}
        for field, value in changes.items():
            if field not in GOAL_EDITABLE or value is None:
                continue
            if field == "priority":
                value = _clean(value).upper()
                if value not in PRIORITIES:
                    raise ValueError(f"priority must be one of {PRIORITIES}.")
            elif field == "status":
                value = _clean(value).lower()
                if value not in STATUSES:
                    raise ValueError(f"status must be one of {STATUSES}.")
            elif field == "progress":
                try:
                    value = int(value)
                except (TypeError, ValueError) as exc:
                    raise ValueError("progress must be an integer 0-100.") from exc
                value = max(0, min(100, value))
            elif field == "due_date":
                value = _parse_date(value, "due_date")
            else:
                value = _clean(value)
            updates[field] = value

        status_before = _clean(goal.get("status"))
        goal.update(updates)
        now = _now_iso()

        status = _clean(goal.get("status"))
        if "progress" in updates and "status" not in updates:
            if updates["progress"] == 100 and status == "active":
                goal["status"] = "done"
            elif updates["progress"] < 100 and status == "done":
                goal["status"] = "active"
        final_status = _clean(goal.get("status"))
        if final_status == "done":
            if status_before != "done" or not goal.get("completed_at"):
                goal["completed_at"] = goal.get("completed_at") or now
            goal["progress"] = 100
        else:
            goal["completed_at"] = ""

        goal["updated_at"] = now
        self._write(db)
        return goal

    def complete_goal(self, goal_id: str, outcome_summary: str = "") -> dict[str, Any]:
        db = self._read()
        goal = _goal_id(goal_id, db["goals"])
        now = _now_iso()
        goal["status"] = "done"
        goal["progress"] = 100
        goal["completed_at"] = now
        goal["updated_at"] = now
        summary = _clean(outcome_summary)
        if summary:
            notes = _clean(goal.get("notes"))
            goal["notes"] = f"{notes}\n[{_today().isoformat()}] Completed: {summary}".strip()
        self._write(db)
        return goal

    def archive_goal(self, goal_id: str) -> dict[str, Any]:
        """Archives (soft-deletes) a goal so history is never lost by accident."""
        db = self._read()
        goal = _goal_id(goal_id, db["goals"])
        goal["status"] = "archived"
        goal["updated_at"] = _now_iso()
        self._write(db)
        return goal

    # ----------------------------------------------------------- milestones
    def add_milestone(self, goal_id: str, title: str, due_date: str = "") -> dict[str, Any]:
        title = _clean(title)
        if not title:
            raise ValueError("title is required.")
        db = self._read()
        goal = _goal_id(goal_id, db["goals"])
        due_date = _parse_date(due_date, "due_date")
        siblings = [m for m in db["milestones"] if m.get("goal_id") == goal["id"]]
        milestone = {
            "id": _next_id(db["milestones"], "M"),
            "goal_id": goal["id"],
            "title": title,
            "due_date": due_date,
            "status": "todo",
            "order": len(siblings) + 1,
            "done_at": "",
        }
        db["milestones"].append(milestone)
        self._write(db)
        return milestone

    def complete_milestone(self, milestone_id: str, done: bool = True) -> dict[str, Any]:
        db = self._read()
        milestone = _find(db["milestones"], milestone_id, "Milestone")
        milestone["status"] = "done" if done else "todo"
        milestone["done_at"] = _now_iso() if done else ""
        self._write(db)
        return milestone

    def update_milestone(
        self,
        milestone_id: str,
        title: str | None = None,
        due_date: str | None = None,
        order: int | None = None,
    ) -> dict[str, Any]:
        """Edit a milestone's title, due date and/or display order."""
        db = self._read()
        milestone = _find(db["milestones"], milestone_id, "Milestone")
        if title is not None:
            title = _clean(title)
            if not title:
                raise ValueError("title is required.")
            milestone["title"] = title
        if due_date is not None:
            milestone["due_date"] = _parse_date(due_date, "due_date")
        if order is not None:
            try:
                milestone["order"] = int(order)
            except (TypeError, ValueError) as exc:
                raise ValueError("order must be an integer.") from exc
        self._write(db)
        return milestone

    def delete_milestone(self, milestone_id: str) -> dict[str, Any]:
        db = self._read()
        milestone = _find(db["milestones"], milestone_id, "Milestone")
        db["milestones"].remove(milestone)
        self._write(db)
        return milestone

    # ------------------------------------------------------------- checkins
    def log_checkin(
        self,
        goal_id: str = "",
        did_today: str = "",
        blockers: str = "",
        next_step: str = "",
        progress_after: int | None = None,
        identity_evidence: str = "",
        recovery: str = "",
        energy: int | None = None,
    ) -> dict[str, Any]:
        did_today = _clean(did_today)
        if not did_today:
            raise ValueError("did_today is required - record what you actually moved.")
        db = self._read()
        now = _now_iso()
        goal: dict[str, Any] | None = None
        if _clean(goal_id):
            goal = _goal_id(goal_id, db["goals"])
        if progress_after is not None:
            try:
                progress_after = max(0, min(100, int(progress_after)))
            except (TypeError, ValueError) as exc:
                raise ValueError("progress_after must be an integer 0-100.") from exc
        if energy is not None:
            try:
                energy = max(1, min(10, int(energy)))
            except (TypeError, ValueError) as exc:
                raise ValueError("energy must be an integer 1-10.") from exc

        checkin = {
            "id": _next_id(db["checkins"], "C"),
            "date": _today().isoformat(),
            "goal_id": goal["id"] if goal else "",
            "did_today": did_today,
            "blockers": _clean(blockers),
            "next_step": _clean(next_step),
            "progress_after": "" if progress_after is None else progress_after,
            "identity_evidence": _clean(identity_evidence),
            "recovery": _clean(recovery),
            "energy": "" if energy is None else energy,
            "created_at": now,
        }
        db["checkins"].append(checkin)

        if goal is not None:
            if progress_after is not None:
                goal["progress"] = progress_after
                if progress_after == 100 and _clean(goal.get("status")) == "active":
                    goal["status"] = "done"
                    goal["completed_at"] = now
                elif progress_after < 100 and _clean(goal.get("status")) == "done":
                    goal["status"] = "active"
                    goal["completed_at"] = ""
            if _clean(next_step):
                goal["next_step"] = _clean(next_step)
            goal["updated_at"] = now
        self._write(db)
        return checkin

    # --------------------------------------------------------------- review
    def _pick_goal(self, db: dict[str, list[dict[str, Any]]], goal_id: str = "") -> dict[str, Any] | None:
        if _clean(goal_id):
            return _goal_id(goal_id, db["goals"])
        active = [g for g in db["goals"] if _clean(g.get("status")) == "active"]
        if not active:
            return None
        active.sort(key=_goal_sort_key)
        return active[0]

    def daily_plan(self, goal_id: str = "", day: str = "") -> dict[str, Any]:
        target = _parse_date(day, "day") or _today().isoformat()
        db = self._read()
        goal = self._pick_goal(db, goal_id)
        if goal is None:
            return {
                "date": target,
                "goal": None,
                "message": "No active goal. Add a hard goal first (add_goal).",
                "recovery": RECOVERY_REMINDER,
            }
        milestones = [
            m for m in db["milestones"]
            if m.get("goal_id") == goal["id"] and m.get("status") != "done"
        ]
        milestones.sort(key=lambda m: (int(m.get("order") or 0), _clean(m.get("id"))))
        hardest = _clean(goal.get("next_step")) or _clean(goal.get("first_step")) or (
            _clean(milestones[0].get("title")) if milestones else "Choose the next small step."
        )
        second = (
            _clean(milestones[0].get("title")) if milestones
            else "Advance the next milestone by one small step."
        )
        return {
            "date": target,
            "goal": {
                "id": goal.get("id"),
                "title": goal.get("title"),
                "outcome": goal.get("outcome"),
                "identity": goal.get("identity"),
                "priority": goal.get("priority"),
                "progress": goal.get("progress"),
                "due_date": goal.get("due_date"),
            },
            "protocol": "10 - The daily protocol + 7 - Protected focus",
            "focus_block_1": f"Deep block 1 (hardest task first): {hardest}",
            "focus_block_2": f"Deep block 2 (next milestone): {second}",
            "protected_focus": _clean(goal.get("focus_block")) or (
                "Keep your phone and notifications out of reach during the blocks."
            ),
            "first_step": _clean(goal.get("first_step")),
            "next_step": _clean(goal.get("next_step")),
            "open_milestones": milestones,
            "review_prompt": "Did you move the goal today? Record a check-in with log_checkin.",
            "recovery": RECOVERY_REMINDER,
        }

    def weekly_review(self, week_start: str = "") -> dict[str, Any]:
        today = _today()
        if _clean(week_start):
            start = date.fromisoformat(_parse_date(week_start, "week_start"))
            end = start + timedelta(days=6)
        else:
            start = today - timedelta(days=6)
            end = today
        start_s, end_s, today_s = start.isoformat(), end.isoformat(), today.isoformat()
        db = self._read()

        in_window = [c for c in db["checkins"] if start_s <= _clean(c.get("date")) <= end_s]
        checkins_by_goal: dict[str, list[dict[str, Any]]] = {}
        for checkin in in_window:
            checkins_by_goal.setdefault(_clean(checkin.get("goal_id")), []).append(checkin)

        goals_summary: list[dict[str, Any]] = []
        stalled: list[dict[str, Any]] = []
        overdue: list[dict[str, Any]] = []
        due_soon: list[dict[str, Any]] = []
        active = [g for g in db["goals"] if _clean(g.get("status")) == "active"]
        active.sort(key=_goal_sort_key)
        horizon = (today + timedelta(days=7)).isoformat()

        for goal in active:
            gid = _clean(goal.get("id"))
            g_checks = checkins_by_goal.get(gid, [])
            all_dates = sorted(
                _clean(c.get("date")) for c in db["checkins"] if c.get("goal_id") == gid
            )
            last = all_dates[-1] if all_dates else ""
            ms = [m for m in db["milestones"] if m.get("goal_id") == gid]
            done = [m for m in ms if m.get("status") == "done"]
            goals_summary.append(
                {
                    "id": gid,
                    "title": goal.get("title"),
                    "status": goal.get("status"),
                    "priority": goal.get("priority"),
                    "progress": goal.get("progress"),
                    "due_date": goal.get("due_date"),
                    "next_step": goal.get("next_step"),
                    "checkins_this_period": len(g_checks),
                    "last_checkin": last,
                    "milestones_done": len(done),
                    "milestones_total": len(ms),
                }
            )
            if not g_checks:
                stalled.append({"id": gid, "title": goal.get("title"), "last_checkin": last})
            due = _clean(goal.get("due_date"))
            if due and due < today_s:
                overdue.append({"type": "goal", "id": gid, "title": goal.get("title"), "due_date": due})
            elif due and due <= horizon:
                due_soon.append({"type": "goal", "id": gid, "title": goal.get("title"), "due_date": due})
            for m in ms:
                if m.get("status") == "done":
                    continue
                mdue = _clean(m.get("due_date"))
                if mdue and mdue < today_s:
                    overdue.append(
                        {"type": "milestone", "id": m.get("id"), "goal_id": gid,
                         "title": m.get("title"), "due_date": mdue}
                    )
                elif mdue and mdue <= horizon:
                    due_soon.append(
                        {"type": "milestone", "id": m.get("id"), "goal_id": gid,
                         "title": m.get("title"), "due_date": mdue}
                    )

        milestones_done = [
            m for m in db["milestones"]
            if m.get("status") == "done"
            and start_s <= _clean(m.get("done_at"))[:10] <= end_s
        ]
        evidence = [
            {"date": c.get("date"), "goal_id": c.get("goal_id"),
             "identity_evidence": c.get("identity_evidence")}
            for c in in_window if _clean(c.get("identity_evidence"))
        ]
        recovery_notes = [
            {"date": c.get("date"), "recovery": c.get("recovery"), "energy": c.get("energy")}
            for c in in_window if _clean(c.get("recovery")) or _clean(str(c.get("energy")))
        ]

        return {
            "period": {"start": start_s, "end": end_s},
            "goals": goals_summary,
            "checkins": in_window,
            "milestones_done": [
                {"id": m.get("id"), "goal_id": m.get("goal_id"), "title": m.get("title")}
                for m in milestones_done
            ],
            "identity_evidence": evidence,
            "recovery": recovery_notes,
            "stalled_goals": stalled,
            "overdue": overdue,
            "due_soon": due_soon,
            "protocol_prompts": [
                "2. Early wall: where did doubt or resistance show up, and did you stay with it?",
                "3. Value of difficulty: what strain did you overcome, and what proof did it give you?",
                "4. Stretch zone: is any goal too safe or too far out of reach? Adjust the goal, keep the goal.",
                "6. Clear next steps: what is the single next step for each active goal?",
                "7. Protected focus: what gets your first protected block tomorrow?",
                "8. Identity shift: what is one piece of evidence that you are becoming the person who does this?",
                "9. Recovery: what is your cutoff tonight, and what rest will you protect?",
            ],
        }

    def protocol_guide(self, number: int | None = None) -> list[dict[str, Any]]:
        if number is None:
            return list(PROTOCOLS)
        for protocol in PROTOCOLS:
            if int(protocol["number"]) == int(number):
                return [protocol]
        raise ValueError(f"Protocol number must be 1-{len(PROTOCOLS)}.")

    def rules_guide(self, number: int | None = None) -> list[dict[str, Any]]:
        """The 10 business rules (Hormozi) the user supplied as operating rules."""
        if number is None:
            return list(BUSINESS_RULES)
        for rule in BUSINESS_RULES:
            if int(rule["number"]) == int(number):
                return [rule]
        raise ValueError(f"Rule number must be 1-{len(BUSINESS_RULES)}.")
