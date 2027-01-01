"""AME2020 atomic-mass lookup and atomic-to-nuclear mass conversion."""
from decimal import Decimal
from pathlib import Path
import csv
from .constants import ELECTRON_MASS_U

_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "ame2020_atomic_masses.csv"
_MASS_TABLE = None


def _load_mass_table():
    global _MASS_TABLE
    if _MASS_TABLE is None:
        table = {}
        with _DATA_PATH.open("r", encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                key = (int(row["A"]), int(row["Z"]))
                table[key] = {
                    "element": row["element"],
                    "atomic_mass_u": Decimal(row["atomic_mass_u"]),
                    "uncertainty_u": Decimal(row["uncertainty_u"]) if row["uncertainty_u"] else None,
                    "estimated": row["estimated"].lower() == "true",
                }
        _MASS_TABLE = table
    return _MASS_TABLE


def get_atomic_mass(A: int, Z: int) -> Decimal:
    """Return neutral-atom mass in u from the bundled AME2020 table."""
    if not isinstance(A, int) or not isinstance(Z, int) or A <= 0 or Z < 0 or Z > A:
        raise ValueError("A must be positive and Z must satisfy 0 <= Z <= A.")
    entry = _load_mass_table().get((A, Z))
    if entry is None:
        raise ValueError(f"No AME2020 atomic mass found for A={A}, Z={Z}.")
    return entry["atomic_mass_u"]


def get_mass_record(A: int, Z: int) -> dict:
    """Return the AME2020 record, including uncertainty and estimated flag."""
    entry = _load_mass_table().get((A, Z))
    if entry is None:
        raise ValueError(f"No AME2020 atomic mass found for A={A}, Z={Z}.")
    return dict(entry)


def atomic_to_nuclear_mass(atomic_mass_u: Decimal, atomic_number: int) -> Decimal:
    """m_nucleus = M_atom - Z*m_e; electron binding is neglected."""
    if atomic_mass_u <= 0:
        raise ValueError("Atomic mass must be positive.")
    if not isinstance(atomic_number, int) or atomic_number < 0:
        raise ValueError("Atomic number Z must be a non-negative integer.")
    nuclear_mass = atomic_mass_u - Decimal(atomic_number) * ELECTRON_MASS_U
    if nuclear_mass <= 0:
        raise ValueError("Calculated nuclear mass must be positive.")
    return nuclear_mass


def get_nuclear_mass(A: int, Z: int) -> Decimal:
    return atomic_to_nuclear_mass(get_atomic_mass(A, Z), Z)
