"""Validation tests: textbook values, unit conversion, custom solver, error handling, API."""

import math

import pytest

from thermocalc import CalcError, catalog, describe, handle, solve
from thermocalc.formulas import FORMULAS, FORMULAS_BY_ID
from thermocalc.solver import parse
from thermocalc.units import UNIT_INDEX, convert, to_si

R = 8.314462618
SIGMA = 5.670374419e-8


def run(fid, **vals):
    """Solve built-in `fid`; vals are name=(value, unit) with value '' for the unknown."""
    return solve(FORMULAS_BY_ID[fid]["equation"], {k: {"value": v, "unit": u} for k, (v, u) in vals.items()})


# ------------------------------------------------------------------ textbook values

@pytest.mark.parametrize("fid, vals, expected, unit", [
    ("ideal_gas", dict(P=(1, "atm"), V=("", "L"), n=(1, "mol"), R=(R, "J/(mol·K)"), T=(0, "°C")), 22.41397, "L"),
    ("combined_gas", dict(P1=(100, "kPa"), V1=(2, "L"), T1=(300, "K"), P2=(200, "kPa"), V2=("", "L"), T2=(600, "K")), 2.0, "L"),
    ("isothermal_work", dict(W=("", "J"), n=(1, "mol"), R=(R, "J/(mol·K)"), T=(300, "K"), V1=(1, "L"), V2=(2, "L")),
     R * 300 * math.log(2), "J"),
    ("isobaric_work", dict(W=("", "J"), P=(200, "kPa"), V1=(1, "L"), V2=(3, "L")), 400.0, "J"),
    ("adiabatic_pv", dict(P1=(100, "kPa"), V1=(1, "L"), P2=("", "kPa"), V2=(0.5, "L"), gamma=(1.4, "—")),
     100 * 2 ** 1.4, "kPa"),
    ("adiabatic_tv", dict(T1=(300, "K"), V1=(1, "L"), T2=("", "K"), V2=(0.5, "L"), gamma=(1.4, "—")), 300 * 2 ** 0.4, "K"),
    ("adiabatic_work", dict(W=("", "J"), P1=(200, "kPa"), V1=(1, "L"), P2=(100, "kPa"), V2=(1.6, "L"), gamma=(1.4, "—")),
     (200 - 160) / 0.4, "J"),
    ("sensible_heat", dict(Q=("", "J"), m=(2, "kg"), c=(4186, "J/(kg·K)"), T1=(20, "°C"), T2=(80, "°C")), 502320.0, "J"),
    ("calorimetry_mix", dict(m1=(1, "kg"), c1=(4186, "J/(kg·K)"), T1=(80, "°C"), m2=(1, "kg"), c2=(4186, "J/(kg·K)"),
                             T2=(20, "°C"), Tf=("", "°C")), 50.0, "°C"),
    ("latent_heat", dict(Q=("", "kJ"), m=(0.5, "kg"), L=(3.34e5, "J/kg")), 167.0, "kJ"),
    ("carnot_efficiency", dict(eta=("", "%"), Tc=(300, "K"), Th=(500, "K")), 40.0, "%"),
    ("cop_carnot_ref", dict(COP=("", "—"), Tc=(-5, "°C"), Th=(25, "°C")), 268.15 / 30, "—"),
    ("entropy_reversible", dict(dS=("", "J/K"), Q=(334000, "J"), T=(0, "°C")), 334000 / 273.15, "J/K"),
    ("entropy_heating", dict(dS=("", "J/K"), m=(1, "kg"), c=(4186, "J/(kg·K)"), T1=(273.15, "K"), T2=(373.15, "K")),
     4186 * math.log(373.15 / 273.15), "J/K"),
    ("conduction", dict(Qdot=("", "W"), k=(0.8, "W/(m·K)"), A=(2, "m²"), Th=(20, "°C"), Tc=(-5, "°C"), L=(5, "mm")),
     8000.0, "W"),
    ("convection", dict(Qdot=("", "W"), h=(25, "W/(m²·K)"), A=(1.5, "m²"), Ts=(60, "°C"), Tf=(20, "°C")), 1500.0, "W"),
    ("radiation", dict(Qdot=("", "W"), e=(1, "—"), sigma=(SIGMA, "W/(m²·K⁴)"), A=(1, "m²"), Ts=(373.15, "K"),
                       Tsur=(293.15, "K")), SIGMA * (373.15 ** 4 - 293.15 ** 4), "W"),
    ("linear_expansion", dict(dL=("", "mm"), alpha=(1.2e-5, "1/K"), L0=(10, "m"), dT=(50, "ΔK")), 6.0, "mm"),
    ("first_law", dict(dU=("", "J"), Q=(500, "J"), W=(200, "J")), 300.0, "J"),
    ("v_rms", dict(v_rms=("", "m/s"), R=(R, "J/(mol·K)"), T=(300, "K"), M=(28, "g/mol")), math.sqrt(3 * R * 300 / 0.028), "m/s"),
])
def test_textbook_values(fid, vals, expected, unit):
    r = run(fid, **vals)
    assert r["unit"] == unit
    assert r["value"] == pytest.approx(expected, rel=1e-5)


def test_transcendental_solve_uses_numeric_fallback():
    # Final temperature from radiation is a quartic; gamma from the adiabatic law needs logs.
    r = run("radiation", Qdot=(1000, "W"), e=(0.9, "—"), sigma=(SIGMA, "W/(m²·K⁴)"), A=(1, "m²"), Ts=("", "K"),
            Tsur=(300, "K"))
    assert 0.9 * SIGMA * (r["value"] ** 4 - 300 ** 4) == pytest.approx(1000, rel=1e-6)
    r = run("adiabatic_pv", P1=(100, "kPa"), V1=(1, "L"), P2=(100 * 2 ** 1.4, "kPa"), V2=(0.5, "L"), gamma=("", "—"))
    assert r["value"] == pytest.approx(1.4, rel=1e-6)


def test_van_der_waals_round_trip():
    a, b, n, T, V = 0.364, 4.267e-5, 1.0, 300.0, 0.5e-3
    P_expected = n * R * T / (V - n * b) - a * n ** 2 / V ** 2
    common = dict(n=(n, "mol"), a=(a, "Pa·m⁶/mol²"), b=(b, "m³/mol"), R=(R, "J/(mol·K)"), T=(T, "K"))
    r = run("van_der_waals", P=("", "Pa"), V=(0.5, "L"), **common)
    assert r["value"] == pytest.approx(P_expected, rel=1e-9)
    r = run("van_der_waals", P=(P_expected, "Pa"), V=("", "L"), **common)
    assert any(v == pytest.approx(0.5, rel=1e-6) for v in [r["value"], *r["other_roots"]])


# ------------------------------------------------------------------ every built-in, round trip

def _sample_value(i, spec):
    _, unit, *default = spec
    if default:
        return default[0]
    if UNIT_INDEX[unit][0] in ("temperature",):
        return 300 + 40 * i  # distinct absolute temperatures
    return 1.5 + 0.7 * i


@pytest.mark.parametrize("formula", FORMULAS[:48], ids=[f["id"] for f in FORMULAS[:48]])
def test_every_formula_round_trips(formula):
    """Solve each variable in turn from the others and recover the value we started from."""
    names = list(formula["variables"])
    assert set(names) == set(parse(formula["equation"])["names"]), "catalogue variables must match the equation"
    sample = {n: _sample_value(i, formula["variables"][n]) for i, n in enumerate(names)}
    units = {n: formula["variables"][n][1] for n in names}
    # make the sample consistent by solving the first variable that yields a valid value
    for first in names:
        try:
            r = solve(formula["equation"], {n: {"value": "" if n == first else sample[n], "unit": units[n]} for n in names})
            sample[first] = r["value"]
            break
        except CalcError:
            continue
    else:
        pytest.fail("no variable could be solved from the sample values")
    for n in names:
        r = solve(formula["equation"], {m: {"value": "" if m == n else sample[m], "unit": units[m]} for m in names})
        assert any(v == pytest.approx(sample[n], rel=1e-6, abs=1e-9) for v in [r["value"], *r["other_roots"]]), n


# ------------------------------------------------------------------ units

@pytest.mark.parametrize("value, src, dst, expected", [
    (100, "°C", "K", 373.15), (212, "°F", "K", 373.15), (0, "°F", "°C", -160 / 9), (300, "K", "°F", 80.33),
    (491.67, "°R", "K", 273.15), (9, "Δ°F", "ΔK", 5), (1, "atm", "Pa", 101325), (1, "bar", "kPa", 100),
    (760, "mmHg", "atm", 1.0), (1, "L", "m³", 1e-3), (1, "kcal", "J", 4184), (1, "kWh", "MJ", 3.6),
    (1, "lb", "kg", 0.45359237), (1, "cal/(g·°C)", "J/(kg·K)", 4184), (28, "g/mol", "kg/mol", 0.028),
])
def test_unit_conversions(value, src, dst, expected):
    assert convert(value, src, dst) == pytest.approx(expected, rel=1e-4)


def test_cannot_convert_between_quantities():
    with pytest.raises(ValueError):
        convert(1, "K", "Pa")
    assert handle({"action": "convert", "value": "1", "from": "K", "to": "Pa"})["ok"] is False


def test_temperature_difference_has_no_offset():
    assert to_si(10, "Δ°C") == 10 and to_si(10, "°C") == pytest.approx(283.15)


# ------------------------------------------------------------------ custom formulas & calculator mode

def test_custom_formula_solves_for_blank():
    r = solve("Q = m*c*(T2 - T1)", {"Q": {"value": 41860, "unit": "J"}, "m": {"value": 1, "unit": "kg"},
                                     "c": {"value": 4186, "unit": "J/(kg·K)"}, "T1": {"value": 20, "unit": "°C"},
                                     "T2": {"value": "", "unit": "°C"}})
    assert r["target"] == "T2" and r["value"] == pytest.approx(30.0)
    assert any(s["label"].startswith("Rearrange") for s in r["steps"])


def test_target_overrides_filled_value():
    r = solve("P*V = n*R*T", {"P": {"value": 1}, "V": {"value": 2}, "n": {"value": 1}, "R": {"value": 1},
                              "T": {"value": 999}}, target="T")
    assert r["value"] == pytest.approx(2.0)


def test_quadratic_reports_all_real_roots():
    r = solve("y = x^2 - 4", {"y": {"value": 0}, "x": {"value": ""}})
    assert r["value"] == pytest.approx(2.0) and r["other_roots"] == [pytest.approx(-2.0)]


def test_transcendental_custom_equation():
    r = solve("x = cos(x)", {"x": {"value": ""}})
    assert r["value"] == pytest.approx(0.7390851332, rel=1e-8)


@pytest.mark.parametrize("expr, values, expected", [
    ("sqrt(16) + 2^3", {}, 12.0), ("2x + 1", {"x": {"value": 3}}, 7.0), ("ln(exp(2))", {}, 2.0),
    ("log10(1000)", {}, 3.0), ("2**10", {}, 1024.0), ("sin(pi/2)", {}, 1.0), ("cbrt(-27)", {}, -3.0),
])
def test_calculator_mode(expr, values, expected):
    r = solve(expr, values)
    assert r["mode"] == "evaluate" and r["value"] == pytest.approx(expected)


def test_value_fields_accept_arithmetic():
    r = solve("P*V = n*R*T", {"P": {"value": "1/2"}, "V": {"value": "2*2"}, "n": {"value": "1"}, "R": {"value": "1"},
                              "T": {"value": ""}})
    assert r["value"] == pytest.approx(2.0)


def test_unit_guessing_and_constants_for_custom_formulas():
    info = {v["name"]: v for v in describe("Q = m*c*(T2 - T1) + Qdot*t + R*0")["variables"]}
    assert info["T2"]["unit"] == "K" and info["m"]["unit"] == "kg" and info["Q"]["unit"] == "J"
    assert info["Qdot"]["unit"] == "W" and info["t"]["unit"] == "s"
    assert info["R"]["default"] == pytest.approx(R)


def test_plot_data_is_isotherm():
    r = run("ideal_gas", P=("", "kPa"), V=(22.414, "L"), n=(1, "mol"), R=(R, "J/(mol·K)"), T=(273.15, "K"))
    plot = r["plot"]
    assert plot["x"] == "V" and len(plot["points"]) == 60
    assert all(p * v == pytest.approx(R * 273.15, rel=1e-9) for v, p in plot["points"])  # kPa·L = J


# ------------------------------------------------------------------ validation & errors

@pytest.mark.parametrize("equation, values, message", [
    ("P*V = n*R*T", {"P": {"value": 1}, "V": {"value": ""}, "n": {"value": 1}, "R": {"value": 1},
                     "T": {"value": -5, "unit": "K"}}, "absolute zero"),
    ("P*V = n*R*T", {"P": {"value": 1}, "V": {"value": ""}, "n": {"value": 1}, "R": {"value": 1},
                     "T": {"value": -300, "unit": "°C"}}, "absolute zero"),
    ("P*V = n*R*T", {"P": {"value": 0, "unit": "Pa"}, "V": {"value": ""}, "n": {"value": 1}, "R": {"value": 1},
                     "T": {"value": 1}}, "positive"),
    ("P*V = n*R*T", {"P": {"value": 1}, "n": {"value": 1}, "R": {"value": 1}}, "exactly one"),
    ("a + b = c", {"a": {"value": 1}, "b": {"value": 1}, "c": {"value": 2}}, "clear the one"),
    ("y = 1/x", {"y": {"value": ""}, "x": {"value": 0}}, "No real solution"),
    ("y = ln(x)", {"y": {"value": ""}, "x": {"value": -1}}, "No real solution"),
    ("1/0", {}, "undefined"),
    ("Q = m*c*(T2 - T1)", {"Q": {"value": -2e6}, "m": {"value": 1}, "c": {"value": 4186},
                           "T1": {"value": 20, "unit": "°C"}, "T2": {"value": "", "unit": "K"}}, "absolute zero"),
    ("x = x + y", {"x": {"value": ""}, "y": {"value": 1}}, "cancels out"),
    ("P*V = n*R*T", {"P": {"value": "abc"}}, "must be a number"),
    ("P*V = n*R*T", {"P": {"value": 1, "unit": "furlong"}}, "Unknown unit"),
    ("a = b = c", {}, "single '='"),
    ("(P + 1", {}, "Could not read"),
    ("x = ", {}, "Both sides"),
    ("", {}, "Enter an equation"),
])
def test_errors_are_clear(equation, values, message):
    with pytest.raises(CalcError, match=message):
        solve(equation, values)


@pytest.mark.parametrize("evil", [
    "__import__('os').system('echo hi')", "x.__class__", "lambda: 1", "exec(1)", "Symbol('x')", "_x + 1",
    "import os", "x if y else z", "[1, 2]", "{'a': 1}", "a; b", "x" * 600,
])
def test_parser_rejects_code_injection(evil):
    with pytest.raises(CalcError):
        parse(evil)


# ------------------------------------------------------------------ JSON API

def test_api_catalog_and_solve():
    cat = handle({"action": "catalog"})
    assert cat["ok"] and len(cat["formulas"]) == len(FORMULAS) >= 30
    assert all(v["unit"] in UNIT_INDEX for f in cat["formulas"] for v in f["variables"])
    assert catalog()["constants"][0]["name"] == "R"
    r = handle({"action": "solve", "equation": "eta = 1 - Tc/Th",
                "values": {"eta": {"unit": "%"}, "Tc": {"value": "300", "unit": "K"}, "Th": {"value": "600", "unit": "K"}}})
    assert r["ok"] and r["value"] == pytest.approx(50.0) and r["summary"] == "eta = 50 %"


@pytest.mark.parametrize("payload", [None, [], {"action": "nope"}, {"action": "solve", "values": []},
                                     {"action": "solve", "equation": 5}, {"action": "solve", "equation": "x=1",
                                                                          "values": {"x": "oops"}}])
def test_api_rejects_bad_payloads(payload):
    r = handle(payload)
    assert r["ok"] is False and r["error"]
