"""Unit tables and conversion to/from SI.

Every unit converts as  SI = value * factor + offset.  Offsets exist only for
absolute temperature scales; temperature *differences* use the separate
"temperature difference" quantity (Δ°C, Δ°F) so no offset is applied to them.
Unit labels are unique across quantities, so a unit alone identifies its quantity.
"""

UNITS = {
    "dimensionless": {"—": 1},
    "ratio": {"fraction": 1, "%": 0.01},
    "temperature": {"K": (1, 0), "°C": (1, 273.15), "°F": (5 / 9, 273.15 - 32 * 5 / 9), "°R": (5 / 9, 0)},
    "temperature difference": {"ΔK": 1, "Δ°C": 1, "Δ°F": 5 / 9},
    "pressure": {"Pa": 1, "kPa": 1e3, "MPa": 1e6, "bar": 1e5, "atm": 101325, "psi": 6894.757293168,
                 "mmHg": 133.322387415, "torr": 101325 / 760},
    "volume": {"m³": 1, "L": 1e-3, "mL": 1e-6, "cm³": 1e-6, "ft³": 0.028316846592, "gal (US)": 3.785411784e-3},
    "energy": {"J": 1, "kJ": 1e3, "MJ": 1e6, "cal": 4.184, "kcal": 4184, "BTU": 1055.05585262, "kWh": 3.6e6,
               "eV": 1.602176634e-19},
    "power": {"W": 1, "kW": 1e3, "MW": 1e6, "hp": 745.69987158227, "BTU/h": 0.29307107017},
    "mass": {"kg": 1, "g": 1e-3, "mg": 1e-6, "t": 1e3, "lb": 0.45359237},
    "amount": {"mol": 1, "mmol": 1e-3, "kmol": 1e3},
    "length": {"m": 1, "cm": 1e-2, "mm": 1e-3, "km": 1e3, "in": 0.0254, "ft": 0.3048, "µm": 1e-6, "nm": 1e-9},
    "area": {"m²": 1, "cm²": 1e-4, "mm²": 1e-6, "ft²": 0.09290304},
    "time": {"s": 1, "min": 60, "h": 3600},
    "speed": {"m/s": 1, "km/h": 1 / 3.6},
    "density": {"kg/m³": 1, "g/cm³": 1e3, "g/L": 1},
    "specific heat": {"J/(kg·K)": 1, "kJ/(kg·K)": 1e3, "cal/(g·°C)": 4184, "BTU/(lb·°F)": 4186.8},
    "molar heat capacity": {"J/(mol·K)": 1, "cal/(mol·K)": 4.184},
    "entropy": {"J/K": 1, "kJ/K": 1e3},
    "latent heat": {"J/kg": 1, "kJ/kg": 1e3, "cal/g": 4184},
    "molar mass": {"kg/mol": 1, "g/mol": 1e-3},
    "molar volume": {"m³/mol": 1, "L/mol": 1e-3, "cm³/mol": 1e-6},
    "van der Waals a": {"Pa·m⁶/mol²": 1, "L²·bar/mol²": 0.1, "L²·atm/mol²": 0.101325},
    "thermal conductivity": {"W/(m·K)": 1},
    "heat transfer coefficient": {"W/(m²·K)": 1},
    "radiation constant": {"W/(m²·K⁴)": 1},
    # New thermodynamics quantities; changes are signed, unlike absolute areas/volumes.
    "area change": {"Δm²": 1, "Δcm²": 1e-4, "Δmm²": 1e-6},
    "volume change": {"Δm³": 1, "ΔL": 1e-3, "ΔmL": 1e-6},
    "wavelength-temperature product": {"m·K": 1, "µm·K": 1e-6, "nm·K": 1e-9},
    "thermal resistance": {"K/W": 1, "K/kW": 1e-3},
    "thermal diffusivity": {"m²/s": 1, "cm²/s": 1e-4, "mm²/s": 1e-6},
    "expansion coefficient": {"1/K": 1, "1/°C": 1, "1/°F": 1.8},
}

# Phase 2: additional quantities (all original entries retained).
UNITS.update({'signed displacement': {'Δm': 1, 'Δcm': 0.01, 'Δmm': 0.001, 'Δkm': 1000},
 'signed length': {'m (signed)': 1, 'cm (signed)': 0.01, 'mm (signed)': 0.001},
 'signed velocity': {'m/s (signed)': 1, 'km/h (signed)': 0.2777777777777778},
 'acceleration': {'m/s²': 1, 'cm/s²': 0.01},
 'force': {'N': 1, 'kN': 1000, 'mN': 0.001},
 'momentum and impulse': {'kg·m/s': 1, 'N·s': 1},
 'angle': {'rad': 1, '°': 0.017453292519943295},
 'spring stiffness': {'N/m': 1, 'N/cm': 100},
 'angular speed': {'rad/s': 1, 'rpm': 0.10471975511965977},
 'torque': {'N·m': 1, 'kN·m': 1000},
 'moment of inertia': {'kg·m²': 1, 'g·cm²': 1e-07},
 'angular momentum': {'kg·m²/s': 1},
 'gravitational constant': {'N·m²/kg²': 1},
 'electric potential': {'V': 1, 'mV': 0.001, 'kV': 1000},
 'electric current': {'A': 1, 'mA': 0.001, 'µA': 1e-06},
 'electrical resistance': {'Ω': 1, 'kΩ': 1000, 'MΩ': 1000000.0},
 'electric charge': {'C': 1, 'mC': 0.001, 'µC': 1e-06, 'nC': 1e-09},
 'coulomb constant': {'N·m²/C²': 1},
 'electric field': {'N/C': 1, 'V/m': 1},
 'capacitance': {'F': 1, 'mF': 0.001, 'µF': 1e-06, 'nF': 1e-09, 'pF': 1e-12},
 'resistivity': {'Ω·m': 1, 'Ω·cm': 0.01},
 'magnetic flux density': {'T': 1, 'mT': 0.001, 'µT': 1e-06},
 'magnetic flux': {'Wb': 1, 'mWb': 0.001},
 'frequency': {'Hz': 1, 'kHz': 1000, 'MHz': 1000000.0, 'GHz': 1000000000.0, 'THz': 1000000000000.0},
 'angular wave number': {'rad/m': 1},
 'linear mass density': {'kg/m': 1, 'g/m': 0.001},
 'intensity': {'W/m²': 1, 'mW/m²': 0.001},
 'logarithmic intensity level': {'dB': 1},
 'optical power': {'D': 1, '1/m': 1},
 'action': {'J·s': 1, 'eV·s': 1.602176634e-19},
 'decay constant': {'1/s': 1, '1/min': 0.016666666666666666, '1/h': 0.0002777777777777778}})

# Quantities that are physically meaningful only when strictly positive.
POSITIVE = {"temperature", "pressure", "volume", "mass", "amount", "area", "time", "speed", "density",
            "specific heat", "molar heat capacity", "latent heat", "molar mass", "thermal conductivity",
            "heat transfer coefficient", "wavelength-temperature product", "thermal resistance", "thermal diffusivity"}

POSITIVE.update({"spring stiffness", "moment of inertia", "gravitational constant", "electrical resistance",
                 "coulomb constant", "capacitance", "resistivity", "frequency", "linear mass density",
                 "intensity", "action", "decay constant"})

# unit -> (quantity, factor, offset)
UNIT_INDEX = {}
for _q, _units in UNITS.items():
    for _u, _f in _units.items():
        assert _u not in UNIT_INDEX, f"duplicate unit label {_u}"
        UNIT_INDEX[_u] = (_q, *(_f if isinstance(_f, tuple) else (_f, 0)))

SI_UNIT = {q: next(iter(units)) for q, units in UNITS.items()}


def quantity_of(unit):
    return UNIT_INDEX.get(unit or "—", UNIT_INDEX["—"])[0]


def to_si(value, unit):
    _, factor, offset = UNIT_INDEX.get(unit or "—", UNIT_INDEX["—"])
    return value * factor + offset


def from_si(value, unit):
    _, factor, offset = UNIT_INDEX.get(unit or "—", UNIT_INDEX["—"])
    return (value - offset) / factor


def convert(value, from_unit, to_unit):
    if quantity_of(from_unit) != quantity_of(to_unit):
        raise ValueError(f"cannot convert {from_unit} to {to_unit}")
    return from_si(to_si(value, from_unit), to_unit)
