"""Create a sample 2027 goal and print the daily plan + weekly review.

Runs fully offline against the JSON backend, so it works before Google Sheets
credentials exist.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["GOAL_TRACKER_BACKEND"] = "json"
os.environ["GOAL_TRACKER_JSON_PATH"] = str(
    Path(tempfile.gettempdir()) / "goal-tracker-demo.json"
)
Path(os.environ["GOAL_TRACKER_JSON_PATH"]).unlink(missing_ok=True)

from goal_tracker.tracker import Tracker  # noqa: E402

tracker = Tracker()
goal = tracker.add_goal(
    title="Grow happyhunterdigital to R1m ARR",
    outcome="R1m annual recurring revenue from local SEO and AI visibility clients",
    why="Hard goals earn respect and build the business I actually want",
    identity="I am someone who builds a real business, not just a tool",
    due_date="2027-12-31",
    priority="P1",
    first_step="List the 10 best-fit local businesses to contact",
    next_step="Send 10 personalised audit offers",
    focus_block="Mon-Fri 07:00-09:00",
    stretch_note="Current revenue is far below this, but the pipeline exists",
)
print("Added goal:", goal["id"], goal["title"])
tracker.add_milestone(goal["id"], "First 3 paying clients", "2027-03-31")
tracker.add_milestone(goal["id"], "R50k MRR", "2027-08-31")
tracker.log_checkin(
    goal_id=goal["id"],
    did_today="Listed 6 of the 10 target businesses",
    blockers="Kept checking WhatsApp - the early wall",
    next_step="Finish the list and send 3 offers",
    progress_after=10,
    identity_evidence="Did the hard task before checking messages",
    recovery="Cutoff at 20:00, phone outside the bedroom",
    energy=7,
)
import json  # noqa: E402

print("\nDAILY PLAN")
print(json.dumps(tracker.daily_plan(), indent=2)[:1200])
print("\nWEEKLY REVIEW (summary)")
review = tracker.weekly_review()
print(json.dumps({k: review[k] for k in ("period", "goals", "stalled_goals", "overdue")}, indent=2)[:1200])
