import tempfile
import unittest
from pathlib import Path

import numpy as np

from gyrate import compute_stats, load_xvg, moving_average


class TestGyrate(unittest.TestCase):
    def test_load_xvg_skips_comments_and_parses_data(self):
        content = (
            "# comment line\n"
            "@ legend on\n"
            "  0.000  1.016  0.736  0.854  0.892\n"
            "  2.000  1.019  0.731  0.859  0.898\n"
            "invalid line\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            xvg_path = Path(tmpdir) / "sample.xvg"
            xvg_path.write_text(content, encoding="utf-8")

            time, rg, rg_x, rg_y, rg_z = load_xvg(xvg_path)
            np.testing.assert_allclose(time, [0.0, 2.0])
            np.testing.assert_allclose(rg, [1.016, 1.019])
            np.testing.assert_allclose(rg_x, [0.736, 0.731])
            np.testing.assert_allclose(rg_y, [0.854, 0.859])
            np.testing.assert_allclose(rg_z, [0.892, 0.898])

    def test_load_xvg_missing_file_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_xvg("/nonexistent/path/gyrate.xvg")

    def test_load_xvg_empty_data_raises(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            xvg_path = Path(tmpdir) / "empty.xvg"
            xvg_path.write_text("# only comments\n@TYPE xy\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_xvg(xvg_path)

    def test_compute_stats(self):
        arr = np.array([1.0, 2.0, 3.0, 4.0])
        stats = compute_stats(arr)
        self.assertAlmostEqual(stats["mean"], 2.5)
        self.assertAlmostEqual(stats["min"], 1.0)
        self.assertAlmostEqual(stats["max"], 4.0)
        self.assertAlmostEqual(stats["std"], float(np.std(arr)))

    def test_moving_average(self):
        arr = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        ma = moving_average(arr, 3)
        np.testing.assert_allclose(ma, [2.0, 3.0, 4.0])


if __name__ == "__main__":
    unittest.main()
