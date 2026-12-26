import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dora_metrics import Incident, PullRequest, Release, compute, to_markdown  # noqa: E402

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def at(days: float = 0, hours: float = 0) -> datetime:
    return T0 + timedelta(days=days, hours=hours)


def pr(opened, merged, title="feature", labels=()):
    return PullRequest(title, opened, merged, frozenset(labels))


class ComputeTests(unittest.TestCase):
    def test_deployment_frequency_counts_releases_per_week(self):
        releases = [Release(at(d)) for d in (1, 3, 8, 10)]
        m = compute([], releases, [], since=at(0), until=at(14))
        self.assertAlmostEqual(m.deployments_per_week, 2.0)
        self.assertEqual(m.release_count, 4)

    def test_lead_time_is_median_open_to_merge(self):
        prs = [pr(at(0), at(0, 2)), pr(at(1), at(1, 10)), pr(at(2), at(4))]
        m = compute(prs, [], [], since=at(0), until=at(10))
        self.assertEqual(m.lead_time_p50_hours, 10)

    def test_change_failure_counts_releases_followed_by_a_fix(self):
        releases = [Release(at(1)), Release(at(5)), Release(at(20))]
        prs = [
            pr(at(1), at(2), title="Revert \"add cache\""),     # fixes the day-1 release
            pr(at(21), at(22), labels={"hotfix"}),              # fixes the day-20 release
            pr(at(6), at(7)),                                   # ordinary change
        ]
        m = compute(prs, releases, [], since=at(0), until=at(30))
        self.assertEqual(m.failed_deploys, 2)
        self.assertAlmostEqual(m.change_failure_rate, 2 / 3)

    def test_fix_after_the_next_release_blames_the_next_release(self):
        releases = [Release(at(1)), Release(at(2))]
        prs = [pr(at(2), at(3), labels={"hotfix"})]
        m = compute(prs, releases, [], since=at(0), until=at(10))
        self.assertEqual(m.failed_deploys, 1)

    def test_time_to_restore_uses_closed_incidents_only(self):
        incidents = [Incident(at(1), at(1, 4)), Incident(at(2), at(2, 2)), Incident(at(3), None)]
        m = compute([], [], incidents, since=at(0), until=at(10))
        self.assertEqual(m.incident_count, 2)
        self.assertEqual(m.time_to_restore_p50_hours, 3)

    def test_empty_repo_reports_not_available(self):
        m = compute([], [], [], since=at(0), until=at(7))
        self.assertIsNone(m.change_failure_rate)
        table = to_markdown(m)
        self.assertIn("n/a", table)
        self.assertEqual(len(table.splitlines()), 6)

    def test_items_outside_the_window_are_ignored(self):
        prs = [pr(at(-10), at(-9)), pr(at(1), at(1, 1))]
        m = compute(prs, [Release(at(-3))], [], since=at(0), until=at(7))
        self.assertEqual(m.merged_pr_count, 1)
        self.assertEqual(m.release_count, 0)


if __name__ == "__main__":
    unittest.main()
