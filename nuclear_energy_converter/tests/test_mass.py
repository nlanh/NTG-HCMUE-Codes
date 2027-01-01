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


class TestAME2020Lookup(unittest.TestCase):
    def test_helium4_lookup(self):
        from core.mass import get_atomic_mass
        self.assertEqual(get_atomic_mass(4, 2), Decimal("4.00260325413"))

    def test_lithium6_lookup(self):
        from core.mass import get_atomic_mass
        self.assertEqual(get_atomic_mass(6, 3), Decimal("6.01512288742"))

    def test_beryllium7_lookup(self):
        from core.mass import get_atomic_mass
        self.assertEqual(get_atomic_mass(7, 4), Decimal("7.016928714"))

    def test_missing_nuclide(self):
        from core.mass import get_atomic_mass
        with self.assertRaises(ValueError):
            get_atomic_mass(1, 2)
