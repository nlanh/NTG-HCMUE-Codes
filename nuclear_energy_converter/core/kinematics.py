"""Non-relativistic and relativistic two-body kinematics."""
from decimal import Decimal
from .constants import U_C2_MEV


def lab_to_cm(t_lab: Decimal, m_projectile_u: Decimal,
              m_target_u: Decimal, relativistic: bool = False) -> Decimal:
    """Convert projectile laboratory kinetic energy to CM kinetic energy."""
    _validate(t_lab, m_projectile_u, m_target_u)

    if not relativistic:
        return t_lab * m_target_u / (m_projectile_u + m_target_u)

    mp = m_projectile_u * U_C2_MEV
    mt = m_target_u * U_C2_MEV
    s = (mp + mt) ** 2 + Decimal(2) * mt * t_lab
    return s.sqrt() - mp - mt


def cm_to_lab(t_cm: Decimal, m_projectile_u: Decimal,
              m_target_u: Decimal, relativistic: bool = False) -> Decimal:
    """Convert CM kinetic energy to projectile laboratory kinetic energy."""
    _validate(t_cm, m_projectile_u, m_target_u)

    if not relativistic:
        return t_cm * (m_projectile_u + m_target_u) / m_target_u

    mp = m_projectile_u * U_C2_MEV
    mt = m_target_u * U_C2_MEV
    sqrt_s = mp + mt + t_cm
    s = sqrt_s ** 2
    total_projectile_energy = (s - mp ** 2 - mt ** 2) / (Decimal(2) * mt)
    return total_projectile_energy - mp


def _validate(energy: Decimal, projectile_mass: Decimal, target_mass: Decimal):
    if energy < 0:
        raise ValueError("Kinetic energy must be non-negative.")
    if projectile_mass <= 0 or target_mass <= 0:
        raise ValueError("Particle masses must be positive.")
