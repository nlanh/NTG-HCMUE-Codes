"""Q-value calculator tab."""
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from core.reaction import calculate_q_value
from core.mass import get_atomic_mass


class QValueTab(ttk.Frame):
    """GUI for Q-value of A + a -> B + b."""

    def __init__(self, parent):
        super().__init__(parent, padding=14)
        self.entries = {}
        self.result_text = tk.StringVar(value="Enter the four particles and click Calculate Q.")
        self.details_text = tk.StringVar(value="")
        self._build()
        for particle in ("A", "a", "B", "b"):
            for field in ("A", "Z"):
                self.entries[(particle, field)].trace_add(
                    "write", lambda *_: self._refresh_masses()
                )
        self._refresh_masses()

    def _refresh_masses(self):
        for particle in ("A", "a", "B", "b"):
            try:
                A = int(self.entries[(particle, "A")].get())
                Z = int(self.entries[(particle, "Z")].get())
                mass = Decimal(0) if A == 0 and Z == 0 else get_atomic_mass(A, Z)
                self.entries[(particle, "mass")].set(f"{mass:.12f}")
            except (ValueError, ArithmeticError):
                self.entries[(particle, "mass")].set("—")

    def _build(self):
        ttk.Label(
            self, text="Reaction Q-value Calculator",
            font=("TkDefaultFont", 15, "bold")
        ).pack(anchor="w")
        ttk.Label(
            self,
            text="Enter A and Z; atomic masses are retrieved automatically from AME2020. For gamma, enter A = 0, Z = 0.",
        ).pack(anchor="w", pady=(2, 12))

        reaction = ttk.LabelFrame(self, text="Reaction: A + a → B + b", padding=10)
        reaction.pack(fill="x", pady=(0, 10))

        for col, heading in enumerate(("Parameter", "Target A", "Projectile a",
                                       "Residual B", "Ejectile b")):
            ttk.Label(
                reaction, text=heading, font=("TkDefaultFont", 9, "bold")
            ).grid(row=0, column=col, padx=5, pady=5, sticky="w")

        particles = [
            ("A", "A", "a", "B", "b"),
            ("Z", "Z", "z", "Z", "z"),
            ("Atomic mass (u)", "mass", "mass", "mass", "mass"),
        ]
        keys = ["A", "a", "B", "b"]
        defaults = {
            "A": {"A": "12", "Z": "6", "mass": "12.00000000000"},
            "a": {"A": "1", "Z": "1", "mass": "1.00782503223"},
            "B": {"A": "13", "Z": "7", "mass": "13.005738609"},
            "b": {"A": "0", "Z": "0", "mass": "0"},
        }
        row_labels = [("Mass number A", "A"), ("Atomic number Z", "Z"),
                      ("Atomic mass (u)", "mass")]

        for row, (label, field) in enumerate(row_labels, start=1):
            ttk.Label(reaction, text=label).grid(
                row=row, column=0, padx=5, pady=5, sticky="w"
            )
            for col, particle in enumerate(keys, start=1):
                var = tk.StringVar(value=defaults[particle][field])
                self.entries[(particle, field)] = var
                ttk.Entry(reaction, textvariable=var, width=17, state=("readonly" if field == "mass" else "normal")).grid(
                    row=row, column=col, padx=5, pady=5, sticky="ew"
                )

        for col in range(1, 5):
            reaction.columnconfigure(col, weight=1)

        ttk.Label(
            self,
            text="Mass convention: M_nucleus = M_atomic − Z·m_e. "
                 "Electron binding-energy corrections are neglected.",
            foreground="#555555", wraplength=720
        ).pack(anchor="w", pady=(0, 10))

        buttons = ttk.Frame(self)
        buttons.pack(fill="x", pady=(0, 10))
        ttk.Button(buttons, text="Calculate Q-value", command=self.calculate).pack(side="left")
        ttk.Button(buttons, text="Clear result", command=self.clear_result).pack(
            side="left", padx=8
        )
        ttk.Button(buttons, text="Copy result", command=self.copy_result).pack(side="left")

        result = ttk.LabelFrame(self, text="Result", padding=12)
        result.pack(fill="both", expand=True)
        ttk.Label(
            result, textvariable=self.result_text,
            font=("TkDefaultFont", 14, "bold"), wraplength=700
        ).pack(anchor="w", pady=(3, 10))
        ttk.Label(
            result, textvariable=self.details_text,
            foreground="#555555", wraplength=700, justify="left"
        ).pack(anchor="w")

        ttk.Label(
            self,
            text="Q > 0: exothermic reaction     Q < 0: endothermic reaction",
            foreground="#555555"
        ).pack(anchor="w", pady=(10, 0))

    @staticmethod
    def _number(value, name):
        try:
            number = Decimal(value.strip())
        except (InvalidOperation, AttributeError):
            raise ValueError(f"{name}: please enter a valid number.")
        if not number.is_finite():
            raise ValueError(f"{name}: value must be finite.")
        return number

    def _read_particle(self, particle):
        A = self._number(self.entries[(particle, "A")].get(), f"A of {particle}")
        Z_value = self._number(self.entries[(particle, "Z")].get(), f"Z of {particle}")
        if A != A.to_integral_value() or A < 0:
            raise ValueError(f"Mass number A of {particle} must be a non-negative integer.")
        if Z_value != Z_value.to_integral_value() or Z_value < 0 or Z_value > A:
            raise ValueError(f"Atomic number Z of {particle} must be an integer from 0 to A.")

        # Photon convention: A=0, Z=0, rest mass=0.
        if A == 0:
            if Z_value != 0:
                raise ValueError(f"{particle}: for gamma, enter A = 0 and Z = 0.")
            mass = Decimal(0)
        else:
            mass = get_atomic_mass(int(A), int(Z_value))
            self.entries[(particle, "mass")].set(f"{mass:.12f}")

        return int(A), int(Z_value), mass

    def calculate(self):
        try:
            A, a, B, b = [self._read_particle(p) for p in ("A", "a", "B", "b")]
            result = calculate_q_value(
                A[2], A[1], a[2], a[1], B[2], B[1], b[2], b[1]
            )

            q = result["q_mev"]
            if q > 0:
                classification = "Exothermic (Q > 0)"
            elif q < 0:
                classification = "Endothermic (Q < 0)"
            else:
                classification = "Q = 0"

            delta_A = (A[0] + a[0]) - (B[0] + b[0])
            delta_Z = (A[1] + a[1]) - (B[1] + b[1])
            self.result_text.set(f"Q = {q:.12f} MeV   |   {classification}")
            self.details_text.set(
                "Nuclear masses used (u):\n"
                f"mA = {result['mA_nuclear']:.12f}\n"
                f"ma = {result['ma_nuclear']:.12f}\n"
                f"mB = {result['mB_nuclear']:.12f}\n"
                f"mb = {result['mb_nuclear']:.12f}\n\n"
                f"Δm = {result['delta_m_u']:.15f} u\n"
                f"Mass-number balance: ΔA = {delta_A} "
                f"({'conserved' if delta_A == 0 else 'NOT conserved'})\n"
                f"Charge balance: ΔZ = {delta_Z} "
                f"({'conserved' if delta_Z == 0 else 'NOT conserved'})\n"
                "Photon rest mass is zero. Electron binding-energy corrections are neglected."
            )
        except (ValueError, ArithmeticError) as exc:
            messagebox.showerror("Input error", str(exc))

    def clear_result(self):
        self.result_text.set("Enter the four particles and click Calculate Q.")
        self.details_text.set("")

    def copy_result(self):
        text = self.result_text.get() + "\n" + self.details_text.get()
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        messagebox.showinfo("Copied", "Q-value result copied to clipboard.")
