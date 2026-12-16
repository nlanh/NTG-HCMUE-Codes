"""Formatting helpers for numerical output."""


def format_mev(value, decimal_places=10):
    return f"{value:.{decimal_places}f} MeV"
