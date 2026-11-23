"""Small deterministic unit tests for the V-03 ApproxMC runner."""
import sys
import unittest
from fractions import Fraction
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

import v03_approx_count as v03


class V03ApproxCountHelpersTest(unittest.TestCase):
    def test_public_record_removes_internal_fraction_fields(self):
        record = {
            "label": "baseline_total",
            "seed": 7,
            "_est": Fraction(10, 1),
            "_lo": Fraction(9, 1),
            "_hi": Fraction(11, 1),
        }
        self.assertEqual(
            v03.public_record(record),
            {"label": "baseline_total", "seed": 7},
        )

    def test_approxmc_hash_pair_decoding(self):
        self.assertEqual(v03.parse_count((5, 4)), Fraction(80, 1))
        self.assertEqual(v03.parse_count((5, -2)), Fraction(5, 4))
        self.assertEqual(v03.parse_count(17), Fraction(17, 1))

    def test_strengthened_theta_support_is_exact_eight_value_set(self):
        self.assertEqual(
            set(v03.THETA_SUPPORT),
            {0, 1, 2, 3, 8, 9, 10, 11},
        )
        self.assertEqual(len(v03.THETA_SUPPORT), 8)


if __name__ == "__main__":
    unittest.main()
