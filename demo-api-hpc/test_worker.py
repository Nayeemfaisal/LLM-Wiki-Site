"""Regression tests for the supervisor's 80-row wrong-schema import case."""

import csv, json, math, subprocess, sys, tempfile, unittest
from pathlib import Path
from worker import summarize

ROOT = Path(__file__).resolve().parent


class ImportTests(unittest.TestCase):
    def test_reference_file(self):
        r = summarize(ROOT / "sample_battery.csv")
        self.assertEqual(r["rows"], 6)
        self.assertAlmostEqual(r["current_a"]["mean"], -0.75)
        self.assertAlmostEqual(r["voltage_v"]["mean"], 3.6666666666666665)
        self.assertAlmostEqual(r["temperature_c"]["mean"], 25.11666666666667)

    def test_reviewers_wrong_schema_80_rows_fails_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cycle_features.csv"
            out = Path(tmp) / "result.json"
            with p.open("w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["Cycle_Index", "RUL"])
                w.writerows((n, 100 - n) for n in range(80))
            run = subprocess.run(
                [sys.executable, str(ROOT / "worker.py"), str(p), str(out)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(run.returncode, 0)
            r = json.loads(out.read_text())
            self.assertEqual(r["status"], "failed")
            for name in [
                "current_a",
                "voltage_v",
                "temperature_c",
                "sample_battery.csv",
            ]:
                self.assertIn(name, r["error"])
            self.assertNotIn("rows", r)

    def test_nonfinite_values_fail(self):
        for value in ["nan", "inf", "", "not-a-number"]:
            with self.subTest(value=value), tempfile.TemporaryDirectory() as tmp:
                p = Path(tmp) / "bad.csv"
                p.write_text(
                    "current_a,voltage_v,temperature_c\n" + value + ",3.7,25\n"
                )
                with self.assertRaisesRegex(ValueError, "current_a"):
                    summarize(p)


if __name__ == "__main__":
    unittest.main()
