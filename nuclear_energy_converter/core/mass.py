"""Atomic-mass and nuclear-mass conversions."""
from decimal import Decimal
from .constants import ELECTRON_MASS_U


def atomic_to_nuclear_mass(atomic_mass_u: Decimal, atomic_number: int) -> Decimal:
    """
    Convert neutral-atom atomic mass to nuclear mass.

    Electron binding energy is neglected:
        m_nucleus = M_atom - Z * m_e
    """
    if atomic_mass_u <= 0:
        raise ValueError("Atomic mass must be positive.")
    if not isinstance(atomic_number, int) or atomic_number < 0:
        raise ValueError("Atomic number Z must be a non-negative integer.")

    nuclear_mass = atomic_mass_u - Decimal(atomic_number) * ELECTRON_MASS_U
    if nuclear_mass <= 0:
        raise ValueError("Calculated nuclear mass must be positive.")
    return nuclear_mass
