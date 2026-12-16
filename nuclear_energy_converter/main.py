"""Application entry point."""
import tkinter as tk
from gui.main_window import NuclearEnergyConverterApp


def main():
    root = tk.Tk()
    NuclearEnergyConverterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
