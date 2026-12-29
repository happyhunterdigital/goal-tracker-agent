"""Unit tests for the goal tracker (JSON backend + workflow logic)."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path

from goal_tracker.storage import (
    CHECKIN_FIELDS,
    GOAL_FIELDS,
    MILESTONE_FIELDS,
    JsonStore,
    SheetsStore,
)
from goal_tracker.tracker import Tracker
from goal_tracker import tools


class FakeWorksheet:
    def __init__(self, title: str) -> None:
        self.title = title
        self.values: list[list[str]] = []

    def get_all_values(self) -> list[list[str]]:
        return [list(row) for row in self.values]

    def row_values(self, row: int) -> list[str]:
        return list(self.values[row - 1]) if 0 < row <= len(self.values) else []

    def update(self, values: list[list[str]]) -> None:
        if values and isinstance(values[0], str):
            # single-row update without a range is not used by the store
            raise TypeError("expected a 2D range")
        self.values = [list(map(str, row)) for row in values]

    def clear(self) -> None:
        self.values = []


class FakeSpreadsheet:
    def __init__(self) -> None:
        self.sheets: dict[str, FakeWorksheet] = {}

    def values_batch_get(self, ranges: list[str]) -> dict[str, object]:
        value_ranges: list[dict[str, object]] = []
        for rng in ranges:
            tab = rng.split("!")[0].strip("'")
            value_ranges.append({"range": rng, "values": self.sheets[tab].values})
        return {"valueRanges": value_ranges}

    def worksheet(self, title: str) -> FakeWorksheet:
        if title not in self.sheets:
            raise KeyError(title)
        return self.sheets[title]

    def add_worksheet(self, title: str, rows: int, cols: int) -> FakeWorksheet:
        ws = FakeWorksheet(title)
        self.sheets[title] = ws
        return ws


class TrackerTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "goals.json"
        self.store = JsonStore(self.path)
        self.tracker = Tracker(self.store)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _goal(self, **overrides):
        data = dict(
            title="Launch the 2027 content engine",
            outcome="A fully automated, always-on publishing pipeline",
            identity="I am someone who ships hard things",
            due_date="2027-03-31",
            priority="P1",
            first_step="Write the one-page spec",
            next_step="Record the demo video",
            focus_block="Mon-Fri 07:00-09:00",
        )
        data.update(overrides)
        return self.tracker.add_goal(**data)

    def test_add_and_list_goal(self) -> None:
        goal = self._goal()
        self.assertEqual(goal["id"], "G001")
        self.assertEqual(goal["status"], "active")
        self.assertEqual(goal["progress"], 0)
        listed = self.tracker.list_goals()
        self.assertEqual([g["id"] for g in listed], ["G001"])
        self.assertEqual(listed[0]["milestones_total"], 0)

    def test_add_goal_requires_title_and_outcome(self) -> None:
        with self.assertRaises(ValueError):
            self.tracker.add_goal(title="", outcome="x")
        with self.assertRaises(ValueError):
            self.tracker.add_goal(title="x", outcome="")

    def test_priority_sorting(self) -> None:
        self._goal(title="P3 goal", priority="P3")
        self._goal(title="P1 goal", priority="P1", due_date="2027-01-15")
        self._goal(title="P2 goal", priority="P2")
        ids = [g["id"] for g in self.tracker.list_goals()]
        self.assertEqual(ids, ["G002", "G003", "G001"])
        self.assertEqual(
            [g["title"] for g in self.tracker.list_goals()],
            ["P1 goal", "P2 goal", "P3 goal"],
        )

    def test_update_goal_and_completion(self) -> None:
        goal = self._goal()
        updated = self.tracker.update_goal(goal["id"], progress=50, next_step="Next thing")
        self.assertEqual(updated["progress"], 50)
        self.assertEqual(updated["next_step"], "Next thing")
        done = self.tracker.update_goal(goal["id"], progress=100)
        self.assertEqual(done["status"], "done")
        self.assertTrue(done["completed_at"])
        reopened = self.tracker.update_goal(goal["id"], progress=40)
        self.assertEqual(reopened["status"], "active")
        self.assertEqual(reopened["completed_at"], "")
        archived = self.tracker.archive_goal(goal["id"])
        self.assertEqual(archived["status"], "archived")

    def test_complete_goal_appends_note(self) -> None:
        goal = self._goal()
        done = self.tracker.complete_goal(goal["id"], outcome_summary="Shipped v1")
        self.assertEqual(done["status"], "done")
        self.assertIn("Shipped v1", done["notes"])

    def test_milestones(self) -> None:
        goal = self._goal()
        m1 = self.tracker.add_milestone(goal["id"], "Spec written", "2027-01-10")
        m2 = self.tracker.add_milestone(goal["id"], "Demo recorded")
        self.assertEqual(m1["id"], "M001")
        self.assertEqual(m1["order"], 1)
        self.assertEqual(m2["order"], 2)
        done = self.tracker.complete_milestone(m1["id"])
        self.assertEqual(done["status"], "done")
        reopened = self.tracker.complete_milestone(m1["id"], done=False)
        self.assertEqual(reopened["status"], "todo")
        self.assertEqual(reopened["done_at"], "")
        detail = self.tracker.get_goal(goal["id"])
        self.assertEqual(len(detail["milestones"]), 2)
        self.tracker.delete_milestone(m2["id"])
        self.assertEqual(len(self.tracker.get_goal(goal["id"])["milestones"]), 1)

    def test_checkin_updates_progress_and_next_step(self) -> None:
        goal = self._goal()
        checkin = self.tracker.log_checkin(
            goal_id=goal["id"],
            did_today="Recorded the demo video",
            blockers="The early wall: felt slow",
            next_step="Edit the video",
            progress_after=100,
            identity_evidence="Did the hard task first",
            recovery="Cutoff at 20:00",
            energy=7,
        )
        self.assertEqual(checkin["id"], "C001")
        self.assertEqual(checkin["progress_after"], 100)
        updated = self.tracker.get_goal(goal["id"])["goal"]
        self.assertEqual(updated["status"], "done")
        self.assertEqual(updated["next_step"], "Edit the video")
        self.assertEqual(updated["progress"], 100)

    def test_checkin_requires_did_today(self) -> None:
        with self.assertRaises(ValueError):
            self.tracker.log_checkin(did_today="")

    def test_daily_plan_picks_top_priority_goal(self) -> None:
        self._goal(title="Lower", priority="P2")
        top = self._goal(title="Top", priority="P1")
        self.tracker.add_milestone(top["id"], "First milestone")
        plan = self.tracker.daily_plan()
        self.assertEqual(plan["goal"]["id"], top["id"])
        self.assertIn("Deep block 1", plan["focus_block_1"])
        self.assertIn("Deep block 2", plan["focus_block_2"])
        self.assertEqual(plan["open_milestones"][0]["title"], "First milestone")
        self.assertIn("cutoff", plan["recovery"].lower())

    def test_daily_plan_without_goals(self) -> None:
        plan = self.tracker.daily_plan()
        self.assertIsNone(plan["goal"])
        self.assertIn("No active goal", plan["message"])

    def test_weekly_review(self) -> None:
        goal = self._goal(due_date="2026-01-01")  # overdue vs today
        self.tracker.add_milestone(goal["id"], "Late milestone", "2026-01-02")
        stalled_goal = self._goal(title="Stalled", priority="P3", due_date="2027-06-30")
        self.tracker.log_checkin(
            goal_id=goal["id"],
            did_today="Moved it",
            progress_after=20,
            identity_evidence="Showed up",
        )
        review = self.tracker.weekly_review()
        self.assertEqual(review["period"]["end"], review["period"]["end"])  # sanity
        self.assertEqual(len(review["checkins"]), 1)
        stalled_ids = [g["id"] for g in review["stalled_goals"]]
        self.assertIn(stalled_goal["id"], stalled_ids)
        self.assertNotIn(goal["id"], stalled_ids)
        self.assertTrue(any(o["id"] == goal["id"] for o in review["overdue"]))
        self.assertTrue(len(review["protocol_prompts"]) >= 5)

    def test_update_milestone(self) -> None:
        goal = self._goal()
        milestone = self.tracker.add_milestone(goal["id"], "Old title", "2027-01-15")
        updated = self.tracker.update_milestone(
            milestone["id"], title="New title", due_date="2027-01-22", order=3
        )
        self.assertEqual(updated["title"], "New title")
        self.assertEqual(updated["due_date"], "2027-01-22")
        self.assertEqual(updated["order"], 3)
        self.assertEqual(updated["status"], "todo")
        with self.assertRaises(ValueError):
            self.tracker.update_milestone(milestone["id"], title="  ")
        with self.assertRaises(ValueError):
            self.tracker.update_milestone(milestone["id"], due_date="not-a-date")

    def test_protocol_guide(self) -> None:
        all_protocols = self.tracker.protocol_guide()
        self.assertEqual(len(all_protocols), 10)
        one = self.tracker.protocol_guide(7)
        self.assertEqual(one[0]["name"], "Protected focus")
        with self.assertRaises(ValueError):
            self.tracker.protocol_guide(11)

    def test_rules_guide(self) -> None:
        rules = self.tracker.rules_guide()
        self.assertEqual(len(rules), 10)
        self.assertEqual(rules[0]["name"], "Sell to the rich")
        self.assertEqual(rules[-1]["name"], "Volume negates luck")
        self.assertEqual(self.tracker.rules_guide(5)[0]["name"], "Speed")
        with self.assertRaises(ValueError):
            self.tracker.rules_guide(11)


class SheetsStoreRoundTripTest(unittest.TestCase):
    def test_round_trip_through_sheets_store(self) -> None:
        sheet = FakeSpreadsheet()
        store = SheetsStore(sheet)
        data = {
            "goals": [
                {
                    "id": "G001", "title": "Goal", "outcome": "Out", "why": "", "identity": "",
                    "stretch_note": "", "first_step": "", "next_step": "", "focus_block": "",
                    "priority": "P1", "status": "active", "progress": 25, "due_date": "",
                    "notes": "", "created_at": "t", "updated_at": "t", "completed_at": "",
                }
            ],
            "milestones": [
                {"id": "M001", "goal_id": "G001", "title": "M", "due_date": "",
                 "status": "todo", "order": 1, "done_at": ""}
            ],
            "checkins": [
                {"id": "C001", "date": "2026-12-28", "goal_id": "G001", "did_today": "x",
                 "blockers": "", "next_step": "", "progress_after": 25,
                 "identity_evidence": "", "recovery": "", "energy": 8, "created_at": "t"}
            ],
        }
        store.write(data)
        self.assertEqual(sheet.sheets["Goals"].values[0], GOAL_FIELDS)
        self.assertEqual(sheet.sheets["Milestones"].values[0], MILESTONE_FIELDS)
        self.assertEqual(sheet.sheets["Checkins"].values[0], CHECKIN_FIELDS)
        self.assertEqual(sheet.sheets["Goals"].values[1][0], "G001")
        back = store.read()
        self.assertEqual(back["goals"][0]["progress"], 25)
        self.assertEqual(back["checkins"][0]["energy"], 8)
        self.assertEqual(back["milestones"][0]["order"], 1)


class ToolsTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self._old_backend = os.environ.get("GOAL_TRACKER_BACKEND")
        self._old_path = os.environ.get("GOAL_TRACKER_JSON_PATH")
        os.environ["GOAL_TRACKER_BACKEND"] = "json"
        os.environ["GOAL_TRACKER_JSON_PATH"] = str(Path(self.tmp.name) / "goals.json")

    def tearDown(self) -> None:
        if self._old_backend is None:
            os.environ.pop("GOAL_TRACKER_BACKEND", None)
        else:
            os.environ["GOAL_TRACKER_BACKEND"] = self._old_backend
        if self._old_path is None:
            os.environ.pop("GOAL_TRACKER_JSON_PATH", None)
        else:
            os.environ["GOAL_TRACKER_JSON_PATH"] = self._old_path
        self.tmp.cleanup()

    def test_tools_round_trip(self) -> None:
        added = tools.add_goal(title="Test goal", outcome="Ship it", priority="P1")
        self.assertTrue(added["ok"])
        gid = added["result"]["id"]
        listed = tools.list_goals()
        self.assertEqual(len(listed["result"]), 1)
        ms = tools.add_milestone(gid, "First step")
        self.assertTrue(ms["ok"])
        edited = tools.update_milestone(ms["result"]["id"], title="First real step", due_date="2027-01-15")
        self.assertTrue(edited["ok"])
        self.assertEqual(edited["result"]["title"], "First real step")
        self.assertEqual(edited["result"]["due_date"], "2027-01-15")
        checkin = tools.log_checkin(did_today="Did the work", goal_id=gid, progress_after=30)
        self.assertTrue(checkin["ok"])
        plan = tools.daily_plan()
        self.assertTrue(plan["ok"])
        self.assertEqual(plan["result"]["goal"]["id"], gid)
        review = tools.weekly_review()
        self.assertTrue(review["ok"])
        rules = tools.rules_guide()
        self.assertTrue(rules["ok"])
        self.assertEqual(len(rules["result"]), 10)

    def test_tool_error_is_returned_not_raised(self) -> None:
        result = tools.get_goal("G999")
        self.assertFalse(result["ok"])
        self.assertIn("not found", result["error"])


class AgentImportTest(unittest.TestCase):
    def test_agent_imports_with_all_tools(self) -> None:
        from goal_tracker.agent import root_agent

        self.assertEqual(root_agent.name, "goal_tracker")
        self.assertEqual(len(root_agent.tools), len(tools.ALL_TOOLS))


class PreviewFixtureTest(unittest.TestCase):
    def test_preview_snapshot_shape(self) -> None:
        from web.preview_data import preview_bootstrap

        data = preview_bootstrap()
        self.assertTrue(data["preview"])
        self.assertEqual(len(data["goals"]), 3)
        self.assertEqual(len(data["milestones"]), 4)
        self.assertEqual(len(data["protocols"]), 10)
        self.assertEqual(len(data["rules"]), 10)
        self.assertEqual(len(data["dailyPlan"]["goal"]["id"]), 4)


class PlanLoaderTest(unittest.TestCase):
    def test_plan_shape_and_idempotent_apply(self) -> None:
        from datetime import date

        from scripts.load_90_day_plan import PLAN, apply_plan

        self.assertEqual(len(PLAN["goals"]), 3)
        self.assertEqual([g["title"] for g in PLAN["goals"]], [
            "R50,000 gross in month 3",
            "6 new monthly retainers",
            "780 contacts in 13 weeks",
        ])
        all_milestones = [m for g in PLAN["goals"] for m in g["milestones"]]
        self.assertEqual(
            [len(g["milestones"]) for g in PLAN["goals"]], [16, 3, 4]
        )
        self.assertEqual(len(all_milestones), 23)
        self.assertEqual(len({m["title"] for m in all_milestones}), 23)
        for milestone in all_milestones:
            date.fromisoformat(milestone["due_date"])  # must be a real date
        self.assertIn("R50,000", PLAN["goals"][0]["outcome"])
        self.assertEqual(PLAN["goals"][0]["why"], "")  # owner writes their own reason

        # Revision 2 fixes are in the plan text.
        g1_notes = PLAN["goals"][0]["notes"]
        self.assertIn("R106,490", g1_notes)
        self.assertIn("R95,000", g1_notes)
        self.assertIn("R34,380 planned =", g1_notes)
        self.assertIn("R53,510 planned =", g1_notes)
        for price in ("R3,950", "R8,500", "R2,730", "R6,500", "R5,950", "R3,375"):
            self.assertIn(price, g1_notes)
        self.assertIn("WEEK 1 GATE", g1_notes)
        self.assertIn("12-16 delivery", g1_notes)
        self.assertIn("Weeks 3-4", g1_notes)
        self.assertIn("Tue/Thu (route days)", g1_notes)
        g3_notes = PLAN["goals"][2]["notes"]
        self.assertIn("Week 11 = 36", g3_notes)
        self.assertIn("Week 12 = 48", g3_notes)
        self.assertIn("Sat 20 Mar, Sat 27 Mar, Sat 3 Apr", g3_notes)
        self.assertIn("Next_Step_Due", g3_notes)

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store = JsonStore(Path(tmp.name) / "plan.json")
        dry = apply_plan(store, PLAN, dry_run=True)
        self.assertFalse(dry["applied"])
        self.assertFalse(store.path.exists())  # dry run writes nothing
        self.assertEqual(len(dry["addedGoals"]), 3)

        first = apply_plan(store, PLAN)
        self.assertEqual([g["id"] for g in first["addedGoals"]], ["G001", "G002", "G003"])
        self.assertEqual(first["milestoneCount"], 23)
        self.assertEqual(first["milestonesAdded"], 23)
        self.assertEqual(first["milestonesUpdated"], 0)
        self.assertEqual(first["updatedGoals"], [])

        second = apply_plan(store, PLAN)
        self.assertEqual(second["addedGoals"], [])
        self.assertEqual(len(second["updatedGoals"]), 3)
        self.assertTrue(all(g["changedFields"] == [] for g in second["updatedGoals"]))
        self.assertEqual(second["milestonesAdded"], 0)
        self.assertEqual(second["milestonesUpdated"], 0)
        self.assertEqual(second["milestoneCount"], 23)
        db = store.read()
        self.assertTrue(all(g["notes"] for g in db["goals"]))
        self.assertEqual(db["goals"][0]["priority"], "P1")
        # Milestones are ordered by due date.
        g3_ms = sorted(
            [m for m in db["milestones"] if m["goal_id"] == "G003"],
            key=lambda m: m["order"],
        )
        self.assertEqual([m["due_date"] for m in g3_ms], [
            "2027-02-05", "2027-03-05", "2027-04-03", "2027-04-09",
        ])

    def test_sync_updates_existing_goals_without_touching_why_or_identity(self) -> None:
        import copy

        from scripts.load_90_day_plan import PLAN, apply_plan

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store = JsonStore(Path(tmp.name) / "plan.json")
        apply_plan(store, PLAN)

        tracker = Tracker(store)
        tracker.update_goal("G001", why="My own reason", identity="I am a builder")
        first_ms = tracker.get_goal("G001")["milestones"][0]
        tracker.complete_milestone(first_ms["id"], True)

        # Simulate an older revision: G002's first milestone at the old title/date and
        # G003 missing its buffer-day milestone.
        revised = copy.deepcopy(PLAN)
        tracker.update_milestone(
            tracker.get_goal("G002")["milestones"][0]["id"],
            title="Triple 4 retainer: old wording",
            due_date="2027-02-10",
        )
        g3_buffer = next(
            m for m in tracker.get_goal("G003")["milestones"] if "Buffer days" in m["title"]
        )
        tracker.delete_milestone(g3_buffer["id"])
        revised["goals"][0]["notes"] = PLAN["goals"][0]["notes"] + "\n\nExtra note v3."

        summary = apply_plan(store, revised)
        self.assertEqual(summary["addedGoals"], [])
        self.assertEqual(summary["milestoneCount"], 23)
        self.assertEqual(summary["milestonesAdded"], 1)
        self.assertEqual(summary["milestonesUpdated"], 1)  # G002's gate restored

        goal = tracker.get_goal("G001")
        self.assertEqual(goal["goal"]["why"], "My own reason")
        self.assertEqual(goal["goal"]["identity"], "I am a builder")
        self.assertTrue(goal["goal"]["notes"].endswith("Extra note v3."))
        self.assertEqual(goal["milestones"][0]["status"], "done")  # completion kept
        g2 = tracker.get_goal("G002")
        self.assertEqual(len(g2["milestones"]), 3)
        self.assertEqual(g2["milestones"][0]["due_date"], "2027-01-15")
        self.assertIn("Week 1 gate", g2["milestones"][0]["title"])
        g3 = tracker.get_goal("G003")
        self.assertEqual([m["due_date"] for m in g3["milestones"]], [
            "2027-02-05", "2027-03-05", "2027-04-03", "2027-04-09",
        ])


class DailyPlannerCsvTest(unittest.TestCase):
    def test_csv_columns_holiday_weeks_and_buffer_days(self) -> None:
        import csv

        csv_path = Path(__file__).resolve().parent.parent / "plans" / "hhd-90-day-planner-daily.csv"
        with csv_path.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
        header = rows[0]
        self.assertEqual(
            header,
            [
                "Date",
                "Week",
                "Marketing today",
                "Also today",
                "Contacts (12)",
                "Conversations",
                "Channel",
                "Next_Step_Due",
                "Done",
            ],
        )
        data = rows[1:]
        self.assertTrue(all(len(r) == len(header) for r in data))
        self.assertTrue(all(r[header.index("Done")] == "FALSE" for r in data))
        records = [dict(zip(header, row)) for row in data]
        weeks: dict[str, list[dict[str, str]]] = {}
        for record in records:
            weeks.setdefault(record["Week"], []).append(record)
        self.assertEqual(len(weeks["11"]), 3)  # Tue 23 - Thu 25 Mar
        self.assertEqual(len(weeks["12"]), 4)  # Tue 30 Mar - Fri 2 Apr
        self.assertIn("36 contacts", weeks["11"][0]["Also today"])
        self.assertIn("48 contacts", weeks["12"][0]["Also today"])
        self.assertIn("public holiday", weeks["11"][0]["Also today"])
        buffers = [r for r in records if "Buffer day" in r["Also today"]]
        self.assertEqual([b["Date"] for b in buffers], ["Sat 20 Mar", "Sat 27 Mar", "Sat 3 Apr"])
        self.assertTrue(all("12 catch-up contacts" in b["Also today"] for b in buffers))
        self.assertEqual(len(data), 65)  # 62 working days + 3 buffer days
        # New lead-quality columns are present and empty for daily logging.
        self.assertEqual(header[-3:], ["Channel", "Next_Step_Due", "Done"])
        self.assertTrue(all(r["Channel"] == "" and r["Next_Step_Due"] == "" for r in records))


if __name__ == "__main__":
    unittest.main()
