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


def _angle_parameters(m_projectile_u: Decimal, m_target_u: Decimal,
                      relativistic: bool, t_lab: Decimal):
    """Return (q, gamma) for projectile angle transformation."""
    import math

    if m_projectile_u <= 0 or m_target_u <= 0:
        raise ValueError("Particle masses must be positive.")
    if not relativistic:
        return float(m_projectile_u / m_target_u), 1.0

    _validate(t_lab, m_projectile_u, m_target_u)
    mp = float(m_projectile_u * U_C2_MEV)
    mt = float(m_target_u * U_C2_MEV)
    kinetic = float(t_lab)
    e_lab = mp + kinetic
    p_lab_sq = kinetic * (kinetic + 2.0 * mp)
    if p_lab_sq <= 0.0:
        raise ValueError("Relativistic angle conversion requires positive beam energy.")
    p_lab = math.sqrt(p_lab_sq)
    beta_cm = p_lab / (e_lab + mt)
    gamma = 1.0 / math.sqrt(1.0 - beta_cm * beta_cm)
    s = mp * mp + mt * mt + 2.0 * mt * e_lab
    sqrt_s = math.sqrt(s)
    e_star = (s + mp * mp - mt * mt) / (2.0 * sqrt_s)
    p_star_sq = e_star * e_star - mp * mp
    if p_star_sq <= 0.0:
        raise ValueError("Unable to determine CM projectile momentum.")
    q = beta_cm * e_star / math.sqrt(p_star_sq)
    return q, gamma


def cm_angle_to_lab(theta_cm_deg: float, m_projectile_u: Decimal,
                    m_target_u: Decimal, relativistic: bool = False,
                    t_lab: Decimal = Decimal(0)) -> float:
    """Convert projectile scattering angle from CM to lab, in degrees.

    The target is initially at rest. In relativistic mode, t_lab is the
    incident projectile kinetic energy in the laboratory frame.
    """
    import math

    if not 0.0 <= theta_cm_deg <= 180.0:
        raise ValueError("CM angle must be between 0 and 180 degrees.")
    q, gamma = _angle_parameters(m_projectile_u, m_target_u, relativistic, t_lab)
    if q >= 1.0:
        raise ValueError("The angle mapping is not one-to-one for this projectile/target combination.")
    theta = math.radians(theta_cm_deg)
    theta_lab = math.atan2(math.sin(theta), gamma * (math.cos(theta) + q))
    if theta_lab < 0.0:
        theta_lab += math.pi
    return math.degrees(theta_lab)


def lab_angle_to_cm(theta_lab_deg: float, m_projectile_u: Decimal,
                    m_target_u: Decimal, relativistic: bool = False,
                    t_lab: Decimal = Decimal(0)) -> float:
    """Convert projectile scattering angle from lab to CM, in degrees."""
    import math

    if not 0.0 <= theta_lab_deg <= 180.0:
        raise ValueError("Lab angle must be between 0 and 180 degrees.")
    q, _ = _angle_parameters(m_projectile_u, m_target_u, relativistic, t_lab)
    if q >= 1.0:
        raise ValueError("The angle mapping is not one-to-one for this projectile/target combination.")

    target = math.radians(theta_lab_deg)
    lo, hi = 0.0, math.pi
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        calc = math.radians(cm_angle_to_lab(
            math.degrees(mid), m_projectile_u, m_target_u,
            relativistic=relativistic, t_lab=t_lab
        ))
        if calc < target:
            lo = mid
        else:
            hi = mid
    return math.degrees(0.5 * (lo + hi))
