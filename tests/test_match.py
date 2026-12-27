"""Exercise the packaged skill's CLI using synthetic questions only."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "skills" / "xuetangx-yuketang" / "scripts" / "match.py"


def run_match(data):
    result = subprocess.run(
        [sys.executable, str(CLI)], input=json.dumps(data), text=True,
        capture_output=True, check=True, encoding="utf-8",
    )
    return json.loads(result.stdout)


class MatchTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples" / "practice.json").read_text(encoding="utf-8"))
        self.source = self.data["source"]
        self.target = self.data["target"]

    def test_example(self):
        choice, submitted, blanks, missing = run_match(self.data)
        self.assertEqual([item["action"] for item in (choice, submitted, blanks, missing)],
                         ["candidate", "skip", "candidate", "review"])
        self.assertEqual(choice["answer"], ["B", "A"])
        self.assertEqual(submitted["answer"], ["7"])
        self.assertEqual(submitted["different_aliases"], [1])
        self.assertEqual(blanks["answer"], ["一", "二"])
        self.assertNotIn("answer", missing)

    def test_unpublished(self):
        del self.source[1]["published"]
        self.assertEqual(run_match(self.data)[0]["action"], "review")

    def test_existing_or_unknown_state(self):
        self.target[0]["status"] = "draft"
        self.target[1]["status"] = "blank"  # Still has published answers.
        del self.target[2]["status"]
        self.assertTrue(all(q["action"] == "skip" for q in run_match(self.data)[:3]))

    def test_duplicates_on_either_side(self):
        self.source.append(dict(self.source[1], id=10))
        self.target.append(dict(self.target[2], id=11))
        results = run_match(self.data)
        for i in (0, 2, 4):
            self.assertEqual(results[i]["action"], "review")

    def test_conflicting_answers(self):
        self.target[0]["published"] = ["C"]
        self.target[1]["published"] = ["八"]
        for row in run_match(self.data)[:2]:
            self.assertEqual(row["action"], "review")
            self.assertNotIn("answer", row)

    def test_wrong_blank_count(self):
        self.target[2]["blanks"] = 1
        self.assertEqual(run_match(self.data)[2]["action"], "review")

    def test_order_dependent_option(self):
        self.source[1]["options"]["B"] = "以上都对"
        self.target[0]["options"]["C"] = "以上都对"
        self.assertEqual(run_match(self.data)[0]["action"], "review")

    def test_duplicate_option(self):
        self.target[0]["options"]["C"] = "4"
        self.assertEqual(run_match(self.data)[0]["action"], "review")

    def test_negation_changes_meaning(self):
        self.target[0]["stem"] = "哪些不是偶数？"
        self.assertEqual(run_match(self.data)[0]["action"], "review")


if __name__ == "__main__":
    unittest.main()
