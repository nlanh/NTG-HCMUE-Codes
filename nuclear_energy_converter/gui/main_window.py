"""Main Tkinter window."""
import tkinter as tk
from tkinter import ttk, messagebox
from decimal import Decimal, InvalidOperation

from core.mass import atomic_to_nuclear_mass, get_atomic_mass
from core.kinematics import (lab_to_cm, cm_to_lab,
                              lab_angle_to_cm, cm_angle_to_lab)
from gui.styles import (APP_TITLE, WINDOW_GEOMETRY, PADDING, AUTHOR, AFFILIATION, APP_VERSION, APP_YEAR, AUTHOR_EMAIL)
from gui.qvalue_tab import QValueTab


def to_decimal(value, field):
    try:
        result = Decimal(value.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError(f"{field}: please enter a valid number.")
    if not result.is_finite():
        raise ValueError(f"{field}: value must be finite.")
    return result


class EnergyConverterTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=PADDING)
        self.root = parent.winfo_toplevel()

        self.v = {
            "A1": tk.StringVar(value="1"),
            "Z1": tk.StringVar(value="1"),
            "M1": tk.StringVar(value="1.00782503223"),
            "A2": tk.StringVar(value="12"),
            "Z2": tk.StringVar(value="6"),
            "M2": tk.StringVar(value="12.0000000000"),
            "energy": tk.StringVar(value="1.0"),
            "mode": tk.StringVar(value="Non-relativistic"),
            "projectile": tk.StringVar(value="A1"),
            "direction": tk.StringVar(value="E_lab → E_cm"),
            "precision": tk.StringVar(value="10"),
            "angle": tk.StringVar(value="165.0"),
            "angle_direction": tk.StringVar(value="θ_cm → θ_lab"),
        }
        self.mass1_text = tk.StringVar(value="—")
        self.mass2_text = tk.StringVar(value="—")
        self.result_text = tk.StringVar(value="Enter the data and click Convert.")
        self.details_text = tk.StringVar(value="")
        self.angle_result_text = tk.StringVar(value="Enter an angle and click Convert angle.")
        self._build()
        for key in ("A1", "Z1", "A2", "Z2"):
            self.v[key].trace_add("write", lambda *_: self.update_masses())
        self.update_masses()

    def _build(self):
        frame = self

        ttk.Label(frame, text=APP_TITLE, font=("TkDefaultFont", 16, "bold")).pack(anchor="w")
        ttk.Label(
            frame, text="Atomic masses are converted to nuclear masses automatically."
        ).pack(anchor="w", pady=(2, 12))

        particles = ttk.LabelFrame(frame, text="Particle data (neutral-atom atomic masses)", padding=10)
        particles.pack(fill="x", pady=(0, 10))
        for col, title in enumerate(("Parameter", "Particle A1", "Particle A2")):
            ttk.Label(particles, text=title, font=("TkDefaultFont", 9, "bold")).grid(
                row=0, column=col, sticky="w", padx=5, pady=4
            )

        for r, (label, k1, k2) in enumerate((
            ("Mass number A", "A1", "A2"),
            ("Atomic number Z", "Z1", "Z2"),
            ("Atomic mass (u)", "M1", "M2"),
        ), start=1):
            ttk.Label(particles, text=label).grid(row=r, column=0, sticky="w", padx=5, pady=4)
            ttk.Entry(particles, textvariable=self.v[k1], width=24, state=("readonly" if k1.startswith("M") else "normal")).grid(
                row=r, column=1, sticky="ew", padx=5, pady=4
            )
            ttk.Entry(particles, textvariable=self.v[k2], width=24).grid(
                row=r, column=2, sticky="ew", padx=5, pady=4
            )
        particles.columnconfigure(1, weight=1)
        particles.columnconfigure(2, weight=1)

        masses = ttk.LabelFrame(frame, text="Calculated nuclear masses", padding=10)
        masses.pack(fill="x", pady=(0, 10))
        ttk.Label(masses, text="m1 (u):").grid(row=0, column=0, sticky="w")
        ttk.Label(masses, textvariable=self.mass1_text, font=("TkDefaultFont", 10, "bold")).grid(
            row=0, column=1, sticky="w", padx=(5, 20)
        )
        ttk.Label(masses, text="m2 (u):").grid(row=0, column=2, sticky="w")
        ttk.Label(masses, textvariable=self.mass2_text, font=("TkDefaultFont", 10, "bold")).grid(
            row=0, column=3, sticky="w", padx=5
        )
        ttk.Label(
            masses, text="m_nucleus = M_atomic − Z × m_e (electron binding energy neglected)",
            foreground="#555555"
        ).grid(row=1, column=0, columnspan=4, sticky="w", pady=(7, 0))

        settings = ttk.LabelFrame(frame, text="Conversion settings", padding=10)
        settings.pack(fill="x", pady=(0, 10))

        ttk.Label(settings, text="Kinematics:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        ttk.Combobox(
            settings, textvariable=self.v["mode"], state="readonly",
            values=("Non-relativistic", "Relativistic"), width=19
        ).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        ttk.Label(settings, text="Projectile:").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        ttk.Combobox(
            settings, textvariable=self.v["projectile"], state="readonly",
            values=("A1", "A2"), width=8
        ).grid(row=0, column=3, sticky="w", padx=5, pady=5)

        ttk.Label(settings, text="Conversion:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        ttk.Combobox(
            settings, textvariable=self.v["direction"], state="readonly",
            values=("E_lab → E_cm", "E_cm → E_lab",
                    "E_lab(A1) → E_lab(A2)", "E_lab(A2) → E_lab(A1)"),
            width=27
        ).grid(row=1, column=1, columnspan=2, sticky="w", padx=5, pady=5)

        ttk.Label(settings, text="Input energy (MeV):").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        ttk.Entry(settings, textvariable=self.v["energy"], width=22).grid(
            row=2, column=1, sticky="w", padx=5, pady=5
        )
        ttk.Label(settings, text="Decimal places:").grid(row=2, column=2, sticky="w", padx=5, pady=5)
        ttk.Spinbox(settings, from_=1, to=16, textvariable=self.v["precision"], width=7).grid(
            row=2, column=3, sticky="w", padx=5, pady=5
        )

        angles = ttk.LabelFrame(frame, text="Scattering-angle conversion", padding=10)
        angles.pack(fill="x", pady=(0, 10))
        ttk.Label(angles, text="Conversion:").grid(row=0, column=0, sticky="w", padx=5, pady=4)
        ttk.Combobox(
            angles, textvariable=self.v["angle_direction"], state="readonly",
            values=("θ_cm → θ_lab", "θ_lab → θ_cm"), width=18
        ).grid(row=0, column=1, sticky="w", padx=5, pady=4)
        ttk.Label(angles, text="Input angle (degrees):").grid(
            row=0, column=2, sticky="w", padx=5, pady=4
        )
        ttk.Entry(angles, textvariable=self.v["angle"], width=14).grid(
            row=0, column=3, sticky="w", padx=5, pady=4
        )
        ttk.Button(angles, text="Convert angle", command=self.convert_angle).grid(
            row=0, column=4, sticky="w", padx=5, pady=4
        )
        ttk.Label(angles, textvariable=self.angle_result_text,
                  font=("TkDefaultFont", 11, "bold")).grid(
            row=1, column=0, columnspan=5, sticky="w", padx=5, pady=(5, 2)
        )
        ttk.Label(
            angles, text=("Uses the selected projectile and particle masses above. "
                          "In relativistic mode, the incident beam energy is taken "
                          "from Input energy (MeV)."),
            foreground="#555555", wraplength=700
        ).grid(row=2, column=0, columnspan=5, sticky="w", padx=5, pady=(3, 0))

        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(0, 10))
        ttk.Button(buttons, text="Convert", command=self.convert).pack(side="left")
        ttk.Button(buttons, text="Update masses", command=self.update_masses).pack(side="left", padx=7)
        ttk.Button(buttons, text="Swap particles", command=self.swap_particles).pack(side="left")
        ttk.Button(buttons, text="Copy result", command=self.copy_result).pack(side="left", padx=7)

        result = ttk.LabelFrame(frame, text="Result", padding=12)
        result.pack(fill="both", expand=True)
        ttk.Label(
            result, textvariable=self.result_text,
            font=("TkDefaultFont", 13, "bold"), wraplength=700
        ).pack(anchor="w", pady=(4, 10))
        ttk.Label(
            result, textvariable=self.details_text, wraplength=700,
            foreground="#555555", justify="left"
        ).pack(anchor="w")

        ttk.Label(
            frame,
            text=("Target is at rest in the laboratory frame. Relativistic mode uses "
                  "exact two-body kinematics; input energy is projectile kinetic energy."),
            wraplength=740, foreground="#555555"
        ).pack(anchor="w", pady=(10, 0))

    def _read_particle_data(self):
        data = []
        for suffix in ("1", "2"):
            A = to_decimal(self.v["A" + suffix].get(), "A" + suffix)
            Z_decimal = to_decimal(self.v["Z" + suffix].get(), "Z" + suffix)
            if A <= 0 or A != A.to_integral_value():
                raise ValueError(f"A{suffix} must be a positive integer.")
            if Z_decimal < 0 or Z_decimal != Z_decimal.to_integral_value() or Z_decimal > A:
                raise ValueError(f"Z{suffix} must be an integer between 0 and A.")
            Z = int(Z_decimal)
            atomic_mass = get_atomic_mass(int(A), Z)
            nuclear_mass = atomic_to_nuclear_mass(atomic_mass, Z)
            data.append((int(A), Z, atomic_mass, nuclear_mass))
        return data[0], data[1]

    def update_masses(self):
        try:
            p1, p2 = self._read_particle_data()
            self.v["M1"].set(f"{p1[2]:.12f}")
            self.v["M2"].set(f"{p2[2]:.12f}")
            self.mass1_text.set(f"{p1[3]:.15f}")
            self.mass2_text.set(f"{p2[3]:.15f}")
        except (ValueError, ArithmeticError):
            self.mass1_text.set("Invalid input")
            self.mass2_text.set("Invalid input")

    def convert(self):
        try:
            p1, p2 = self._read_particle_data()
            m1, m2 = p1[3], p2[3]
            energy = to_decimal(self.v["energy"].get(), "Input energy")
            if energy < 0:
                raise ValueError("Input kinetic energy must be non-negative.")
            precision = int(self.v["precision"].get())
            if not 1 <= precision <= 16:
                raise ValueError("Decimal places must be between 1 and 16.")

            relativistic = self.v["mode"].get() == "Relativistic"
            mode = self.v["mode"].get()
            projectile = self.v["projectile"].get()
            direction = self.v["direction"].get()

            if direction == "E_lab → E_cm":
                mp, mt = (m1, m2) if projectile == "A1" else (m2, m1)
                result = lab_to_cm(energy, mp, mt, relativistic)
                result_name = "E_cm"
                note = f"Projectile = {projectile}; target = {'A2' if projectile == 'A1' else 'A1'}."
            elif direction == "E_cm → E_lab":
                mp, mt = (m1, m2) if projectile == "A1" else (m2, m1)
                result = cm_to_lab(energy, mp, mt, relativistic)
                result_name = f"E_lab({projectile})"
                note = f"Projectile = {projectile}; target = {'A2' if projectile == 'A1' else 'A1'}."
            elif direction == "E_lab(A1) → E_lab(A2)":
                ecm = lab_to_cm(energy, m1, m2, relativistic)
                result = cm_to_lab(ecm, m2, m1, relativistic)
                result_name = "E_lab(A2)"
                note = "A1 projectile on A2 target → A2 projectile on A1 target."
            else:
                ecm = lab_to_cm(energy, m2, m1, relativistic)
                result = cm_to_lab(ecm, m1, m2, relativistic)
                result_name = "E_lab(A1)"
                note = "A2 projectile on A1 target → A1 projectile on A2 target."

            self.result_text.set(f"{result_name} = {result:.{precision}f} MeV")
            self.details_text.set(
                f"Kinematics: {mode}\n{note}\n"
                f"m1 = {m1} u\nm2 = {m2} u"
            )
            self.update_masses()
        except (ValueError, ArithmeticError) as exc:
            messagebox.showerror("Input error", str(exc))

    def convert_angle(self):
        try:
            p1, p2 = self._read_particle_data()
            projectile = self.v["projectile"].get()
            mp, mt = (p1[3], p2[3]) if projectile == "A1" else (p2[3], p1[3])
            angle = float(to_decimal(self.v["angle"].get(), "Input angle"))
            if not 0.0 <= angle <= 180.0:
                raise ValueError("Input angle must be between 0 and 180 degrees.")

            relativistic = self.v["mode"].get() == "Relativistic"
            beam_energy = to_decimal(self.v["energy"].get(), "Input energy")
            if beam_energy <= 0 and relativistic:
                raise ValueError("Relativistic angle conversion requires positive Input energy.")

            direction = self.v["angle_direction"].get()
            if direction == "θ_cm → θ_lab":
                result = cm_angle_to_lab(
                    angle, mp, mt, relativistic=relativistic, t_lab=beam_energy
                )
                result_name = "θ_lab"
            else:
                result = lab_angle_to_cm(
                    angle, mp, mt, relativistic=relativistic, t_lab=beam_energy
                )
                result_name = "θ_cm"

            self.angle_result_text.set(
                f"{result_name} = {result:.8f}°   "
                f"(Projectile: {projectile}; target: {'A2' if projectile == 'A1' else 'A1'})"
            )
            self.update_masses()
        except (ValueError, ArithmeticError) as exc:
            messagebox.showerror("Angle conversion error", str(exc))

    def swap_particles(self):
        for first, second in (("A1", "A2"), ("Z1", "Z2"), ("M1", "M2")):
            x, y = self.v[first].get(), self.v[second].get()
            self.v[first].set(y)
            self.v[second].set(x)

        self.v["projectile"].set("A2" if self.v["projectile"].get() == "A1" else "A1")
        direction = self.v["direction"].get()
        if direction == "E_lab(A1) → E_lab(A2)":
            self.v["direction"].set("E_lab(A2) → E_lab(A1)")
        elif direction == "E_lab(A2) → E_lab(A1)":
            self.v["direction"].set("E_lab(A1) → E_lab(A2)")
        self.update_masses()

    def copy_result(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.result_text.get())
        self.root.update()
        messagebox.showinfo("Copied", "Result copied to clipboard.")


class NuclearEnergyConverterApp:
    """Main application window containing independent feature tabs."""

    def __init__(self, root):
        self.root = root
        self.root.title(f"{APP_TITLE} - v{APP_VERSION}")
        self.root.geometry(WINDOW_GEOMETRY)
        self.root.minsize(760, 760)

        menubar = tk.Menu(root)
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)
        self.root.config(menu=menubar)

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True)
        footer = ttk.Label(
            root,
            text=f"Version {APP_VERSION} ({APP_YEAR})  |  "
                 f"{AUTHOR}  |  {AFFILIATION}  |  {AUTHOR_EMAIL}",
            anchor="center",
            justify="center",
            padding=(8, 5),
        )
        footer.pack(side="bottom", fill="x")

        energy_frame = ttk.Frame(notebook)
        qvalue_frame = ttk.Frame(notebook)

        notebook.add(energy_frame, text="Energy Converter")
        notebook.add(qvalue_frame, text="Q-value Calculator")

        EnergyConverterTab(energy_frame).pack(fill="both", expand=True)
        QValueTab(qvalue_frame).pack(fill="both", expand=True)


    def show_about(self):
        messagebox.showinfo(
            f"About {APP_TITLE}",
            f"{APP_TITLE}\n"
            f"Version {APP_VERSION} ({APP_YEAR})\n\n"
            f"Author: {AUTHOR}\n"
            f"{AFFILIATION}\n"
            f"Email: {AUTHOR_EMAIL}"
        )
