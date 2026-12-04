"""Independent textbook benchmarks for the fifteen added thermodynamics models."""
import math

import pytest

from thermocalc import handle
from thermocalc.formulas import FORMULAS_BY_ID
from thermocalc.units import convert


@pytest.mark.parametrize('fid, values, expected, unit', [
    ('boyle', {'P1': (100, 'kPa'), 'V1': (2, 'L'), 'P2': ('', 'kPa'), 'V2': (1, 'L')}, 200, 'kPa'),
    ('charles', {'V1': (2, 'L'), 'T1': (27, '°C'), 'V2': ('', 'L'), 'T2': (127, '°C')}, 2 * 400.15 / 300.15, 'L'),
    ('gay_lussac', {'P1': (100, 'kPa'), 'T1': (300, 'K'), 'P2': ('', 'kPa'), 'T2': (450, 'K')}, 150, 'kPa'),
    ('avogadro', {'V1': (2, 'L'), 'n1': (1, 'mol'), 'V2': ('', 'L'), 'n2': (3, 'mol')}, 6, 'L'),
    ('dalton', {'P': ('', 'kPa'), 'P1': (20, 'kPa'), 'P2': (30, 'kPa'), 'P3': (50, 'kPa')}, 100, 'kPa'),
    ('mean_kinetic_energy', {'E': ('', 'eV'), 'k_B': (1.380649e-23, 'J/K'), 'T': (300, 'K')}, 0.03877799968, 'eV'),
    ('monatomic_energy', {'U': ('', 'J'), 'n': (2, 'mol'), 'R': (8.314462618, 'J/(mol·K)'), 'T': (300, 'K')}, 7483.0163562, 'J'),
    ('area_expansion', {'dA': ('', 'Δcm²'), 'beta': (2.4e-5, '1/K'), 'A0': (1, 'm²'), 'dT': (50, 'ΔK')}, 12, 'Δcm²'),
    ('volume_expansion', {'dV': ('', 'ΔmL'), 'gamma': (3.6e-5, '1/K'), 'V0': (1, 'L'), 'dT': (50, 'ΔK')}, 1.8, 'ΔmL'),
    ('boltzmann_entropy', {'S': ('', 'J/K'), 'k_B': (1.380649e-23, 'J/K'), 'Omega': (1000, '—')}, 1.380649e-23 * math.log(1000), 'J/K'),
    ('otto_efficiency', {'eta': ('', '%'), 'r': (8, '—'), 'gamma': (1.4, '—')}, 56.4724718352, '%'),
    ('diesel_efficiency', {'eta': ('', '%'), 'r': (18, '—'), 'rc': (2, '—'), 'gamma': (1.4, '—')}, 100 * (1 - (2**1.4 - 1)/(18**0.4 * 1.4)), '%'),
    ('wien_displacement', {'lambda_max': ('', 'µm'), 'T': (5800, 'K'), 'b_Wien': (2.897771955e-3, 'm·K')}, 0.49961585431, 'µm'),
    ('thermal_resistance', {'R_th': ('', 'K/W'), 'L': (0.1, 'm'), 'k': (0.5, 'W/(m·K)'), 'A': (2, 'm²')}, 0.1, 'K/W'),
    ('thermal_diffusivity', {'alpha': ('', 'mm²/s'), 'k': (0.6, 'W/(m·K)'), 'rho': (1000, 'kg/m³'), 'cp': (4186, 'J/(kg·K)')}, 0.6 / (1000 * 4186) * 1e6, 'mm²/s'),
])
def test_added_formula(fid, values, expected, unit):
    result = handle({'action': 'solve', 'equation': FORMULAS_BY_ID[fid]['equation'],
                     'values': {n: {'value': v, 'unit': u} for n, (v, u) in values.items()}})
    assert result['ok'], result
    assert result['unit'] == unit
    assert result['value'] == pytest.approx(expected, rel=1e-8, abs=0)


@pytest.mark.parametrize('fid, target, values, expected', [
    ('area_expansion', 'dA', {'dA': ('', 'Δcm²'), 'beta': (2.4e-5, '1/K'), 'A0': (1, 'm²'), 'dT': (-50, 'ΔK')}, -12),
    ('volume_expansion', 'dV', {'dV': ('', 'ΔmL'), 'gamma': (3.6e-5, '1/K'), 'V0': (1, 'L'), 'dT': (0, 'ΔK')}, 0),
])
def test_signed_expansion(fid, target, values, expected):
    result = handle({'action': 'solve', 'equation': FORMULAS_BY_ID[fid]['equation'], 'target': target,
                     'values': {n: {'value': v, 'unit': u} for n, (v, u) in values.items()}})
    assert result['ok'] and result['value'] == pytest.approx(expected)


@pytest.mark.parametrize('value, src, dst, expected', [
    (500, 'nm', 'µm', 0.5),
    (-12, 'Δcm²', 'Δm²', -0.0012),
    (2, 'ΔL', 'ΔmL', 2000),
    (1, 'm·K', 'µm·K', 1e6),
    (1000, 'K/kW', 'K/W', 1),
    (1, 'mm²/s', 'm²/s', 1e-6),
])
def test_new_unit_conversions(value, src, dst, expected):
    assert convert(value, src, dst) == pytest.approx(expected)


def test_expanded_catalog():
    cat = handle({'action': 'catalog'})
    assert cat['ok']
    assert len(cat['formulas'][:48]) == len({f['id'] for f in cat['formulas'][:48]}) == 48
    assert len(cat['constants']) >= 28
    assert len(cat['categories']) >= 5
