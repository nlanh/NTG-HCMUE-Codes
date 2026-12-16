import unittest
from decimal import Decimal
from core.reaction import calculate_q_value


class TestQValue(unittest.TestCase):
    def test_photon_ejectile(self):
        # 12C + p -> 13N + gamma
        result = calculate_q_value(
            Decimal("12.00000000000"), 6,
            Decimal("1.00782503223"), 1,
            Decimal("13.005738609"), 7,
            Decimal("0"), 0,
        )
        self.assertEqual(result["mb_nuclear"], Decimal(0))
        self.assertEqual(result["delta_Z"], 0)
        self.assertAlmostEqual(float(result["q_mev"]), 1.943, places=2)


if __name__ == "__main__":
    unittest.main()
