# Nuclear Energy Converter

A small Tkinter application for converting projectile laboratory kinetic energy
and center-of-mass kinetic energy in a two-body system.

## Features

- Input mass number `A`, atomic number `Z`, and neutral-atom atomic mass (u)
  for particles A1 and A2.
- Automatically calculate nuclear masses using

  `m_nucleus = M_atomic - Z * m_e`

  Electron binding-energy corrections are neglected.
- Convert `E_lab(A1) <-> E_cm`.
- Convert `E_lab(A2) <-> E_cm`.
- Convert between the two laboratory projectile energies.
- Non-relativistic and exact relativistic two-body kinematics.
- Copy result to clipboard.
- Q-value tab: enter A, Z, and atomic mass for all four particles in A + a -> B + b.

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
