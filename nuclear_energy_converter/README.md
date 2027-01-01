# Nuclear Energy Converter

## Author and version

**Author:** Nguyen Le Anh  
**Affiliation:** Ho Chi Minh City University of Education (HCMUE)  
**Email:** anhnl@hcmue.edu.vn  
**Version:** 1.0  
**Year:** 2026

A small Tkinter application for converting projectile laboratory kinetic energy
and center-of-mass kinetic energy in a two-body system.

## Features

- Input only mass number `A` and atomic number `Z` for particles A1 and A2.
- Automatically retrieve neutral-atom atomic masses from the bundled AME2020 database (3,558 nuclides, A=1–295) and display them in u.
- Automatically calculate nuclear masses using

  `m_nucleus = M_atomic - Z * m_e`

  Electron binding-energy corrections are neglected.
- Convert `E_lab(A1) <-> E_cm`.
- Convert `E_lab(A2) <-> E_cm`.
- Convert between the two laboratory projectile energies.
- Non-relativistic and exact relativistic two-body kinematics.
- Convert scattering angles between the laboratory and center-of-mass frames.
- In relativistic mode, the angle conversion uses the incident projectile energy
  entered in the energy field.
- Copy result to clipboard.
- Q-value tab: enter only A and Z for all massive particles in A + a -> B + b; masses are retrieved automatically. For gamma, enter A=0, Z=0.

## Requirements

- Python 3.9 or later (uses only the Python standard library).
- Tkinter.

Fedora:

```bash
sudo dnf install python3 python3-tkinter
```

## Run

From the project root:

```bash
python3 main.py
```

## Run tests

From the project root:

```bash
python3 -m unittest discover -s tests -v
```

## Scattering-angle convention

Angles refer to the outgoing projectile, with the target initially at rest.
For non-relativistic kinematics,

`tan(theta_lab) = sin(theta_cm) / (cos(theta_cm) + m_projectile/m_target)`.

For relativistic kinematics, the Lorentz transformation of the projectile
momentum from the CM frame to the laboratory frame is used. The inverse
conversion is solved numerically. If the projectile is heavier than the target
and the angle mapping is not one-to-one, the converter reports that ambiguity.

## Physics conventions

The target is at rest in the laboratory frame. `E_lab` always means the
projectile kinetic energy, not the total energy.

For non-relativistic kinematics:

`E_cm = E_lab * m_target / (m_projectile + m_target)`

For relativistic kinematics, the invariant-mass relation is used exactly:

`s = (m_projectile + m_target)^2 + 2*m_target*T_lab`

when masses are expressed in MeV/c^2 and kinetic energy in MeV.

Atomic masses must refer to neutral atoms. The electron binding-energy
correction is not included in this version.


## Massless ejectiles (photons)

For a photon in a reaction such as `12C(p,gamma)13N`, enter the ejectile as:

- `A = 0`
- `Z = 0`
- `Atomic mass = 0 u`

The Q-value module treats this special combination as a zero-rest-mass particle.


## Atomic-mass database

The bundled `data/ame2020_atomic_masses.csv` is generated from the supplied
AME2020 `mass.mas20` file. The source atomic-mass field is expressed in
micro-u; the conversion to u is performed during database preparation
(1 micro-u = 1e-6 u). The CSV stores A, Z, element symbol, atomic mass in u,
uncertainty in u, and whether the AME value is estimated (`#` marker).
The original AME2020 text file is also retained in `data/` for reference.
The application looks up masses by the exact `(A, Z)` pair. If a nuclide is
not present, it reports that no AME2020 mass is available instead of
silently estimating one.
