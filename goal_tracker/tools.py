"""ADK tool functions for the goal tracker agent.

Every tool opens the configured store (Google Sheets when configured, local
JSON otherwise), applies one Tracker operation and returns a JSON-friendly dict.
The LLM must go through these tools - it never invents or edits goals itself.
"""

from __future__ import annotations

from typing import Any

from .tracker import Tracker


def _run(action: str, fn: Any) -> dict[str, Any]:
    try:
        return {"ok": True, "action": action, "result": fn()}
    except Exception as exc:  # surface clear errors to the model/user
        return {"ok": False, "action": action, "error": str(exc)}


def add_goal(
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
    """Add a hard goal (protocol 1). Requires title and outcome.

    Args:
        title: Short goal name.
        outcome: The hard outcome actually wanted, not the safer version.
        why: Why this goal matters / why the difficulty is worth it (protocol 3).
        identity: "I am someone who ..." statement this goal proves (protocol 8).
        due_date: Target date YYYY-MM-DD, or empty if none.
        priority: P1 (highest), P2, or P3.
        first_step: The smallest useful step you can take today (protocol 5).
        next_step: The clear next action (protocol 6).
        focus_block: When the protected focus block happens (protocol 7).
        stretch_note: Why this sits in the stretch zone (protocol 4).
    """
    return _run(
        "add_goal",
        lambda: Tracker().add_goal(
            title=title,
            outcome=outcome,
            why=why,
            identity=identity,
            due_date=due_date,
            priority=priority,
            first_step=first_step,
            next_step=next_step,
            focus_block=focus_block,
            stretch_note=stretch_note,
        ),
    )


def list_goals(status: str = "active", priority: str = "") -> dict[str, Any]:
    """List goals. status: active | paused | blocked | done | archived | all. priority: P1/P2/P3 or blank."""
    return _run(
        "list_goals",
        lambda: Tracker().list_goals(status=status, priority=priority),
    )


def get_goal(goal_id: str) -> dict[str, Any]:
    """Get one goal with its milestones and check-ins (e.g. goal_id G001)."""
    return _run("get_goal", lambda: Tracker().get_goal(goal_id))


def update_goal(
    goal_id: str,
    title: str | None = None,
    outcome: str | None = None,
    why: str | None = None,
    identity: str | None = None,
    stretch_note: str | None = None,
    first_step: str | None = None,
    next_step: str | None = None,
    focus_block: str | None = None,
    priority: str | None = None,
    status: str | None = None,
    progress: int | None = None,
    due_date: str | None = None,
    notes: str | None = None,
) -> dict[str, Any]:
    """Update fields on a goal. Only pass the fields that change.

    status is active | paused | blocked | done | archived. progress is 0-100.
    due_date is YYYY-MM-DD (empty string clears it).
    """
    changes = {
        "title": title,
        "outcome": outcome,
        "why": why,
        "identity": identity,
        "stretch_note": stretch_note,
        "first_step": first_step,
        "next_step": next_step,
        "focus_block": focus_block,
        "priority": priority,
        "status": status,
        "progress": progress,
        "due_date": due_date,
        "notes": notes,
    }
    return _run(
        "update_goal",
        lambda: Tracker().update_goal(goal_id, **changes),
    )


def complete_goal(goal_id: str, outcome_summary: str = "") -> dict[str, Any]:
    """Mark a goal done (100%) and optionally record what the outcome was."""
    return _run(
        "complete_goal",
        lambda: Tracker().complete_goal(goal_id, outcome_summary=outcome_summary),
    )


def archive_goal(goal_id: str) -> dict[str, Any]:
    """Archive (soft-delete) a goal. History is kept; confirm with the user first."""
    return _run("archive_goal", lambda: Tracker().archive_goal(goal_id))


def add_milestone(goal_id: str, title: str, due_date: str = "") -> dict[str, Any]:
    """Add a milestone/stage to a goal (protocol 6). due_date is YYYY-MM-DD or blank."""
    return _run(
        "add_milestone",
        lambda: Tracker().add_milestone(goal_id, title=title, due_date=due_date),
    )


def complete_milestone(milestone_id: str, done: bool = True) -> dict[str, Any]:
    """Mark a milestone done (done=True) or reopen it (done=False)."""
    return _run(
        "complete_milestone",
        lambda: Tracker().complete_milestone(milestone_id, done=done),
    )


def update_milestone(
    milestone_id: str,
    title: str | None = None,
    due_date: str | None = None,
    order: int | None = None,
) -> dict[str, Any]:
    """Edit a milestone's title, due date (YYYY-MM-DD) and/or order. Only pass what changes."""
    return _run(
        "update_milestone",
        lambda: Tracker().update_milestone(
            milestone_id, title=title, due_date=due_date, order=order
        ),
    )


def delete_milestone(milestone_id: str) -> dict[str, Any]:
    """Permanently delete a milestone. Confirm with the user first."""
    return _run("delete_milestone", lambda: Tracker().delete_milestone(milestone_id))


def log_checkin(
    did_today: str,
    goal_id: str = "",
    blockers: str = "",
    next_step: str = "",
    progress_after: int | None = None,
    identity_evidence: str = "",
    recovery: str = "",
    energy: int | None = None,
) -> dict[str, Any]:
    """Record a daily check-in: what actually moved, blockers, next step.

    Args:
        did_today: Required - what you actually did/moved today.
        goal_id: Goal this check-in belongs to (e.g. G001), or blank for general.
        blockers: What got in the way / where the early wall showed up (protocol 2).
        next_step: The next clear step; updates the goal's next_step.
        progress_after: New progress percentage 0-100; updates the goal.
        identity_evidence: Proof today's work gives for your identity (protocol 8).
        recovery: Rest/cutoff you protected (protocol 9).
        energy: Energy 1-10 (optional).
    """
    return _run(
        "log_checkin",
        lambda: Tracker().log_checkin(
            goal_id=goal_id,
            did_today=did_today,
            blockers=blockers,
            next_step=next_step,
            progress_after=progress_after,
            identity_evidence=identity_evidence,
            recovery=recovery,
            energy=energy,
        ),
    )


def daily_plan(goal_id: str = "", day: str = "") -> dict[str, Any]:
    """Build today's protocol: the goal, two focus blocks, hardest task first, recovery cutoff.

    goal_id optional (defaults to the highest-priority active goal); day optional YYYY-MM-DD.
    """
    return _run(
        "daily_plan",
        lambda: Tracker().daily_plan(goal_id=goal_id, day=day),
    )


def weekly_review(week_start: str = "") -> dict[str, Any]:
    """Weekly review: progress, check-ins, milestones done, stalled goals, overdue, due soon, prompts.

    week_start optional YYYY-MM-DD; defaults to the last 7 days ending today.
    """
    return _run("weekly_review", lambda: Tracker().weekly_review(week_start=week_start))


def protocol_guide(number: int | None = None) -> dict[str, Any]:
    """Return the 2027 Goal Strategy protocols (1-10), or one protocol by number."""
    return _run("protocol_guide", lambda: Tracker().protocol_guide(number))


def rules_guide(number: int | None = None) -> dict[str, Any]:
    """Return the 10 business rules (Hormozi), or one rule by number."""
    return _run("rules_guide", lambda: Tracker().rules_guide(number))


ALL_TOOLS = [
    add_goal,
    list_goals,
    get_goal,
    update_goal,
    complete_goal,
    archive_goal,
    add_milestone,
    update_milestone,
    complete_milestone,
    delete_milestone,
    log_checkin,
    daily_plan,
    weekly_review,
    protocol_guide,
    rules_guide,
]
