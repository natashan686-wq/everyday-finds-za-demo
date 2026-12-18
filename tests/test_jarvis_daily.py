import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("jarvis_daily", Path(__file__).parents[1] / "agents" / "jarvis_daily.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)

class JarvisDailyTests(unittest.TestCase):
    def test_cost_flags_reduce_score(self):
        clean, _, clean_flags = module.score_item({"title":"Free small business training Gqeberha","query":""}, [])
        risky, _, risky_flags = module.score_item({"title":"Free small business training Gqeberha application fee","query":""}, [])
        self.assertGreater(clean, risky)
        self.assertFalse(clean_flags)
        self.assertTrue(risky_flags)

    def test_feedback_exclusion(self):
        score, positive, flags = module.score_item({"title":"Crypto investment grant","query":""}, ["crypto investment"])
        self.assertEqual(score, 0)
        self.assertEqual(positive, [])
        self.assertTrue(flags)

    def test_report_discloses_limits(self):
        report = module.build_report([], {"minimum_score":2}, None, [], module.dt.datetime.now(module.TZ))
        self.assertIn("No revenue is claimed", report)
        self.assertIn("nothing has been sent", report)
        self.assertIn("RULE-BASED TRIAGE ONLY", report)

    def test_missing_feedback_defaults(self):
        feedback = module.load_feedback(Path("nonexistent-jarvis-feedback.json"))
        self.assertEqual(feedback["minimum_score"], 2)

if __name__ == "__main__":
    unittest.main()
