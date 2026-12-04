"""ThermoCalc — thermodynamics calculator core (shared by the desktop GUI and the web API)."""

from .solver import CalcError, catalog, describe, handle, parse_number, solve  # noqa: F401
