import unittest
from datetime import date

from study_planner.models import StudyRequest, Subject
from study_planner.planner import build_offline_plan, split_hours, validate_plan

TODAY = date(2026, 11, 25)


def make_request(exam=date(2026, 12, 20), hours=4):
    subjects = [Subject("ML", ["A", "B", "C", "D"], 4), Subject("DV", ["X", "Y"], 2)]
    return StudyRequest(subjects, exam, hours, today=TODAY)


class PlannerTests(unittest.TestCase):
    def test_days_left(self):
        self.assertEqual(make_request().days_left, 25)

    def test_split_hours_uses_every_hour_and_favours_harder_subject(self):
        alloc = split_hours(make_request(), 80)
        self.assertEqual(sum(alloc.values()), 80)
        self.assertGreater(alloc["ML"], alloc["DV"])

    def test_plan_respects_daily_hours_and_covers_all_days(self):
        req = make_request()
        plan = build_offline_plan(req)
        validate_plan(plan, req)
        self.assertEqual({r["Day"] for r in plan}, set(range(1, 26)))
        self.assertEqual(sum(r["Hours"] for r in plan), 25 * 4)

    def test_last_days_are_revision(self):
        plan = build_offline_plan(make_request())
        self.assertEqual(plan[-1]["Type"], "Revision")

    def test_every_topic_is_scheduled(self):
        topics = {t for r in build_offline_plan(make_request()) for t in [r["Topics"]]}
        for t in "ABCDXY":
            self.assertIn(t, topics)

    def test_past_exam_date_rejected(self):
        with self.assertRaises(ValueError):
            build_offline_plan(make_request(exam=date(2026, 11, 20)))

    def test_validate_rejects_overbooked_day(self):
        bad = [{"Day": 1, "Date": "x", "Subject": "ML", "Topics": "A", "Hours": 9, "Type": "Study"}]
        with self.assertRaises(ValueError):
            validate_plan(bad, make_request())


if __name__ == "__main__":
    unittest.main()
