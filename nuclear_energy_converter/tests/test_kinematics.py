import unittest
from decimal import Decimal
from core.kinematics import lab_to_cm, cm_to_lab


class TestKinematics(unittest.TestCase):
    def test_nonrelativistic_round_trip(self):
        mp = Decimal("1.0")
        mt = Decimal("13.0")
        lab = Decimal("2.5")
        cm = lab_to_cm(lab, mp, mt)
        recovered = cm_to_lab(cm, mp, mt)
        self.assertAlmostEqual(float(recovered), float(lab), places=12)

    def test_relativistic_round_trip(self):
        mp = Decimal("1.0")
        mt = Decimal("13.0")
        lab = Decimal("25.0")
        cm = lab_to_cm(lab, mp, mt, relativistic=True)
        recovered = cm_to_lab(cm, mp, mt, relativistic=True)
        self.assertAlmostEqual(float(recovered), float(lab), places=10)


if __name__ == "__main__":
    unittest.main()
