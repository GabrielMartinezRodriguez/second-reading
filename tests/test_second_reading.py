import json, subprocess, sys, tempfile, unittest
from pathlib import Path

TOOL = Path(__file__).parents[1] / "skills/second-reading/scripts/second_reading.py"
CODE = "def mean(xs):\n    return sum(xs) / (len(xs) - 1)\n"
CHECK = "import json\nfrom a import mean\nv = mean([2, 4])\nprint(json.dumps({'expected': 3, 'observed': v, 'ok': v == 3}))\n"
FIX = [{"file": "a.py", "old": "(len(xs) - 1)", "new": "len(xs)"}]


def finding(**changes):
    return {"title": "Wrong <mean>", "plain": "p", "basis": "b", "basis_type": "rule", "affects_current_result": True, "where": "a.py:2", "check": CHECK, "fix": FIX, **changes}


class Gate(unittest.TestCase):
    def run_one(self, code=CODE, **changes):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "code").mkdir()
            (root / "code/a.py").write_text(code)
            (root / "r.json").write_text(json.dumps({"intent": "i", "findings": [finding(**changes)]}))
            subprocess.run([sys.executable, TOOL, root / "code", root / "r.json", "--out", root / "o", "--python", sys.executable], check=True, capture_output=True)
            self.assertEqual((root / "code/a.py").read_text(), code)
            self.assertEqual([p.name for p in (root / "code").iterdir()], ["a.py"])
            self.page = (root / "o/page.html").read_text()
            return json.loads((root / "o/result.json").read_text())["findings"][0]["status"]

    def test_real_fault_is_demonstrated_and_escaped(self):
        self.assertEqual(self.run_one(), "demonstrated")
        self.assertIn("Wrong &lt;mean&gt;", self.page)

    def test_claim_against_correct_code_is_dismissed(self):
        self.assertEqual(self.run_one(code=CODE.replace("(len(xs) - 1)", "len(xs)")), "dismissed")

    def test_fix_that_does_not_help_is_a_doubt(self):
        self.assertEqual(self.run_one(fix=[{**FIX[0], "new": "(len(xs) + 1)"}]), "doubt")

    def test_broken_check_is_a_doubt(self):
        self.assertEqual(self.run_one(check="raise SystemExit(1)"), "doubt")

    def test_no_check_is_a_doubt(self):
        self.assertEqual(self.run_one(check=""), "doubt")

    def test_expected_value_without_outside_source_is_a_doubt(self):
        self.assertEqual(self.run_one(basis_type="code"), "doubt")

    def test_fault_that_does_not_change_the_result_is_latent(self):
        self.assertEqual(self.run_one(affects_current_result=False), "latent")
        self.assertIn("Would go wrong with other data", self.page)

    def test_disagreement_between_models_is_a_doubt(self):
        self.assertEqual(self.run_one(disputed="the second model rejects the rule"), "doubt")
        self.assertIn("two AI models disagree", self.page)

    def test_fix_cannot_leave_the_copy(self):
        self.assertEqual(self.run_one(fix=[{**FIX[0], "file": "../../x"}]), "doubt")


if __name__ == "__main__":
    unittest.main()
