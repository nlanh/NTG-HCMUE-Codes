import unittest
from decimal import Decimal
from core.mass import atomic_to_nuclear_mass


class TestMassConversion(unittest.TestCase):
    def test_hydrogen_atom(self):
        mass = atomic_to_nuclear_mass(Decimal("1.00782503223"), 1)
        self.assertAlmostEqual(float(mass), 1.007276452320935, places=10)

    def test_neutron(self):
        mass = atomic_to_nuclear_mass(Decimal("1.00866491595"), 0)
        self.assertEqual(mass, Decimal("1.00866491595"))


if __name__ == "__main__":
    unittest.main()
