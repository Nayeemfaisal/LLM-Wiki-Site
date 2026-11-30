"""Meaningful software, method-recovery and provenance tests, not physical validation."""

from pathlib import Path
import importlib.util, tempfile, unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("calb_run", ROOT / "run.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class ReproductionTests(unittest.TestCase):
    def test_two_rc_truth_reconstruction(self):
        tau, w, D = m.grid()
        resistances = np.array([0.0003, 0.0006])
        truth_tau = np.array([3.0, 30.0])
        f = np.geomspace(0.001, 1000, 80)
        omega = 2 * np.pi * f
        z = 0.0007 + sum(
            R / (1 + 1j * omega * T) for R, T in zip(resistances, truth_tau)
        )
        t = np.geomspace(1, 600, 500)
        ip = -10.0
        duration = 60.0
        v = 3.9 + ip * sum(
            R * (1 - np.exp(-duration / T)) * np.exp(-t / T)
            for R, T in zip(resistances, truth_tau)
        )
        # Near-unregularized fit for noiseless known truth; not the CALB setting.
        ge, pe, me = m.fit_eis(f, z, tau, w, D, 1e-9)
        gt, pt, mt = m.fit_ts(t, v, ip, duration, tau, w, D, 1e-9)
        self.assertLess(me["complex_rmse_ohm"], 3e-6)
        self.assertLess(mt["voltage_rmse_v"], 3e-5)
        for g in [ge, gt]:
            self.assertTrue(np.all(g >= 0))
            for lower, upper, truth in [(1.0, 10.0, 0.0003), (10.0, 100.0, 0.0006)]:
                select = (tau >= lower) & (tau <= upper)
                area = np.trapezoid(g[select], np.log(tau[select]))
                self.assertLess(abs(area - truth) / truth, 0.25)

    def test_changed_source_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p = root / "bad.xlsx"
            p.write_bytes(b"not the verified workbook")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                m.extract(p, 0, root)

    def test_reference_complete(self):
        for name in [
            "drt_curves.csv",
            "summary.json",
            "pair_metadata.json",
            "lin_kk_summary.json",
        ]:
            self.assertTrue((ROOT / "reference" / name).is_file(), name)


if __name__ == "__main__":
    unittest.main()
