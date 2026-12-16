"""Nuclear reaction energetics."""
from decimal import Decimal
from .constants import U_C2_MEV
from .mass import atomic_to_nuclear_mass


def _particle_nuclear_mass(atomic_mass: Decimal, Z: int) -> Decimal:
    # A photon (gamma) is represented by A=0, Z=0, mass=0 in the GUI.
    # It has zero rest mass and must not be passed through atomic mass conversion.
    if atomic_mass == 0 and Z == 0:
        return Decimal(0)
    return atomic_to_nuclear_mass(atomic_mass, Z)


def calculate_q_value(
    atomic_mass_A: Decimal, Z_A: int,
    atomic_mass_a: Decimal, Z_a: int,
    atomic_mass_B: Decimal, Z_B: int,
    atomic_mass_b: Decimal, Z_b: int,
) -> dict:
    """
    Calculate Q for A + a -> B + b from neutral-atom atomic masses.

    A massless particle such as gamma may be represented by mass=0, Z=0.
    Electron binding-energy corrections are neglected.
    """
    mA = _particle_nuclear_mass(atomic_mass_A, Z_A)
    ma = _particle_nuclear_mass(atomic_mass_a, Z_a)
    mB = _particle_nuclear_mass(atomic_mass_B, Z_B)
    mb = _particle_nuclear_mass(atomic_mass_b, Z_b)

    delta_m = (mA + ma) - (mB + mb)
    q_value = delta_m * U_C2_MEV

    return {
        "mA_nuclear": mA,
        "ma_nuclear": ma,
        "mB_nuclear": mB,
        "mb_nuclear": mb,
        "delta_m_u": delta_m,
        "q_mev": q_value,
        "delta_Z": (Z_A + Z_a) - (Z_B + Z_b),
    }
