import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
SPEC = importlib.util.spec_from_file_location("multi_agent", ROOT / "agents" / "multi_agent.py")
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)

class MultiAgentTests(unittest.TestCase):
    def test_five_distinct_workstreams_exist(self):
        self.assertEqual(len(module.AGENTS), 5)
        self.assertEqual(len({agent["id"] for agent in module.AGENTS}), 5)

    def test_each_workstream_has_queries_and_mission(self):
        for agent in module.AGENTS:
            self.assertTrue(agent["queries"])
            self.assertTrue(agent["mission"])

    def test_run_agent_deduplicates_and_never_verifies_search_result(self):
        agent={"id":"test","name":"Test Agent","mission":"Test","queries":["q1","q2"]}
        original=module.fetch_rss
        try:
            module.fetch_rss=lambda query:[{"title":"Gqeberha free business support","url":"https://example.org/item","published":"today","source":"Example","query":query}]
            result=module.run_agent(agent,{"excluded_keywords":[],"minimum_score":1})
        finally: module.fetch_rss=original
        self.assertEqual(result["signals_collected"],1)
        self.assertEqual(result["signals"][0]["verification_status"],"UNVERIFIED_SEARCH_SIGNAL")

    def test_report_discloses_limits_and_cash_status(self):
        report=module.build_report([],None,module.dt.datetime.now(module.TZ))
        self.assertIn("NOT VERIFIED",report)
        self.assertIn("No revenue or bank receipt claimed",report)
        self.assertIn("not a 24/7",report)

if __name__ == "__main__": unittest.main()
