import unittest
from datetime import datetime, timezone
from check_freshness import freshness
from build_rss import collection_status, status_html

NOW = datetime(2026, 10, 26, 18, tzinfo=timezone.utc)

class FreshnessTests(unittest.TestCase):
    def test_stale_publications(self):
        state = {"posts": {"1": {"published_at": "2026-10-14T17:56:17Z"}}}
        result = freshness(state, NOW)
        self.assertTrue(result["stale"])
        self.assertEqual(result["published_last_7_days"], 0)

    def test_recent_publication(self):
        state = {"posts": {"1": {"published_at": "2026-10-25T12:00:00Z"}}}
        result = freshness(state, NOW)
        self.assertFalse(result["stale"])
        self.assertEqual(result["published_last_7_days"], 1)

    def test_placeholder_not_counted(self):
        state = {"posts": {"1": {"published_at": "", "placeholder": True}}}
        self.assertEqual(freshness(state, NOW)["total_posts"], 0)

    def test_collection_recent_but_publications_old(self):
        state = {"posts": {"1": {"published_at": "2026-10-14T17:56:17Z"}},
                 "runs": {"run": {"finished_at": "2026-10-26T07:00:00Z",
                                  "items_read": 20, "posts_added": 0, "comments_added": 0}}}
        report = collection_status(state, NOW)
        self.assertTrue(report["stale"])
        self.assertFalse(report["run_stale"])
        self.assertEqual(report["items_7d"], 20)
        self.assertEqual(report["new_posts_7d"], 0)
        self.assertIn("potentiellement obsolètes", status_html(report))

    def test_missing_source_run(self):
        report = collection_status({"posts": {}, "runs": {}}, NOW)
        self.assertTrue(report["run_stale"])
        self.assertIn("Collecte source absente", status_html(report))

if __name__ == "__main__":
    unittest.main()
