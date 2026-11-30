from pathlib import Path
import unittest
from fastapi.testclient import TestClient
from app import app, ROOT


class ApiTests(unittest.TestCase):
    def test_wrong_schema_reports_measurement_columns(self):
        name = "review_wrong_schema_test.csv"
        p = ROOT / name
        try:
            p.write_text(
                "Cycle_Index,RUL\n" + "".join(f"{n},{100-n}\n" for n in range(80))
            )
            r = TestClient(app).post("/jobs", json={"input_csv": name})
            self.assertEqual(r.status_code, 400)
            for word in [
                "current_a",
                "voltage_v",
                "temperature_c",
                "sample_battery.csv",
            ]:
                self.assertIn(word, r.text)
        finally:
            p.unlink(missing_ok=True)

    def test_outside_demo_folder_rejected(self):
        r = TestClient(app).post("/jobs", json={"input_csv": "../README.md"})
        self.assertEqual(r.status_code, 400)


if __name__ == "__main__":
    unittest.main()
