"""Equation engine: safe parsing, solving for one unknown, steps, plot data.

Built-in formulas and user-typed formulas go through exactly the same path.
"""

import functools
import keyword
import math
import re
from tokenize import TokenError

import sympy as sp
from sympy.parsing.sympy_parser import (convert_xor, implicit_multiplication, parse_expr,
                                        standard_transformations)

from .constants import CONSTANTS
from .formulas import CATEGORIES, FORMULAS
from .units import POSITIVE, SI_UNIT, UNIT_INDEX, UNITS, convert, from_si, quantity_of, to_si


class CalcError(ValueError):
    """An error whose message is safe and meant to be shown to the user."""


FUNCTIONS = {
    "ln": sp.log, "log": sp.log, "log10": lambda x: sp.log(x, 10), "exp": sp.exp, "sqrt": sp.sqrt,
    "cbrt": lambda x: sp.real_root(x, 3), "abs": sp.Abs, "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan, "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
}
NAMED_NUMBERS = {"pi": sp.pi}
MAX_LEN = 500

_TOKEN = re.compile(r"\s*(?:(\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?)|([^\W\d]\w*)|(\*\*|[-+*/^(),=]))")
_TRANSFORMS = standard_transformations + (implicit_multiplication, convert_xor)
# Only these names reach eval(); together with the token whitelist this blocks code injection.
_PARSER_GLOBALS = {"Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational, "Symbol": sp.Symbol,
                   "Add": sp.Add, "Mul": sp.Mul, "Pow": sp.Pow, "__builtins__": {}}

# (regex on the variable name, default unit, label) used to guess units for custom formulas.
_SUFFIX = r"(\d*|_\w*|[a-z]{1,4}\d*)"
_GUESSES = [(re.compile(p + _SUFFIX + "$"), unit, label) for p, unit, label in [
    (r"(d|Δ|delta_?)T", "ΔK", "Temperature change"),
    (r"(Qdot|Q_dot|H_dot)", "W", "Heat transfer rate"),
    (r"(d|Δ|delta_?)?S", "J/K", "Entropy"),
    (r"(d|Δ|delta_?)?[UQWEH]", "J", "Energy / heat / work"),
    (r"rho", "kg/m³", "Density"),
    (r"eta", "%", "Efficiency"),
    (r"C[pv]", "J/(mol·K)", "Molar heat capacity"),
    (r"T", "K", "Temperature"),
    (r"[Pp]", "kPa", "Pressure"),
    (r"V", "L", "Volume"),
    (r"m", "kg", "Mass"),
    (r"n", "mol", "Amount of substance"),
    (r"c", "J/(kg·K)", "Specific heat"),
    (r"A", "m²", "Area"),
    (r"M", "g/mol", "Molar mass"),
    (r"t", "s", "Time"),
]]


def fmt(v):
    """Short human-readable number."""
    return f"{v:.6g}"


# ---------------------------------------------------------------- parsing

def _tokenize(text):
    tokens, pos = [], 0
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            bad = text[pos:].lstrip()[:1]
            raise CalcError(f"Unexpected character '{bad}'. Allowed: numbers, names, + - * / ^ ( ) , =")
        number, name, op = m.groups()
        tokens.append(("num", number) if number else ("name", name) if name else ("op", op))
        pos = m.end()
    for i, (kind, val) in enumerate(tokens):
        if kind != "name":
            continue
        followed_by_paren = i + 1 < len(tokens) and tokens[i + 1] == ("op", "(")
        if val.startswith("_") or keyword.iskeyword(val):
            raise CalcError(f"'{val}' cannot be used as a name.")
        if followed_by_paren and val not in FUNCTIONS:
            raise CalcError(f"Unknown function '{val}('. Use '*' to multiply, e.g. {val}*(...). "
                            f"Functions: {', '.join(FUNCTIONS)}.")
        if val in FUNCTIONS and not followed_by_paren:
            raise CalcError(f"'{val}' is a function — write {val}(x).")
    return tokens


def _to_expr(text, symbols, evaluate=True):
    local = {**FUNCTIONS, **NAMED_NUMBERS, **symbols}
    try:
        return parse_expr(text, local_dict=local, global_dict=dict(_PARSER_GLOBALS), transformations=_TRANSFORMS,
                          evaluate=evaluate)
    except (SyntaxError, TypeError, ValueError, AttributeError, TokenError) as e:
        raise CalcError(f"Could not read '{text.strip()}' — check brackets and operators.") from e


def parse(text, evaluate=True):
    """Parse 'lhs = rhs' or a bare expression. Returns dict(lhs, rhs|None, names, symbols).
    evaluate=False keeps the user's term order (for display only)."""
    text = (text or "").strip() if isinstance(text, str) else None
    if not text:
        raise CalcError("Enter an equation (e.g. P*V = n*R*T) or an expression (e.g. sqrt(2)*pi).")
    if len(text) > MAX_LEN:
        raise CalcError(f"Equation is too long (max {MAX_LEN} characters).")
    tokens = _tokenize(text)
    n_eq = tokens.count(("op", "="))
    if n_eq > 1:
        raise CalcError("Use a single '=' (e.g. P*V = n*R*T).")
    names = list(dict.fromkeys(v for k, v in tokens if k == "name" and v not in FUNCTIONS and v not in NAMED_NUMBERS))
    symbols = {n: sp.Symbol(n) for n in names}
    if not n_eq:
        return {"lhs": _to_expr(text, symbols, evaluate), "rhs": None, "names": names, "symbols": symbols}
    lhs_text, rhs_text = text.split("=")
    if not lhs_text.strip() or not rhs_text.strip():
        raise CalcError("Both sides of '=' need an expression.")
    return {"lhs": _to_expr(lhs_text, symbols, evaluate), "rhs": _to_expr(rhs_text, symbols, evaluate),
            "names": names, "symbols": symbols}


def _as_real(value):
    """sympy/number -> finite real float, or None if complex/undefined."""
    try:
        v = complex(sp.N(value))
    except (TypeError, ValueError, OverflowError):  # zoo, nan, leftover symbols
        return None
    if not (math.isfinite(v.real) and math.isfinite(v.imag)) or abs(v.imag) > 1e-9 * max(1.0, abs(v.real)):
        return None
    return v.real


def parse_number(text):
    """A value field may hold a number or plain arithmetic like 2*pi or 1.5e5."""
    if isinstance(text, (int, float)) and not isinstance(text, bool):
        if not math.isfinite(text):
            raise CalcError("Values must be finite numbers.")
        return float(text)
    p = parse(str(text))
    if p["rhs"] is not None or p["names"]:
        raise CalcError(f"'{text}' must be a number (arithmetic like 2*pi or 1.5e5 is fine).")
    v = _as_real(p["lhs"])
    if v is None:
        raise CalcError(f"'{text}' is not a real, finite number.")
    return v


def guess_variable(name):
    """Unit/label/default for a variable of a custom formula."""
    if name in CONSTANTS:
        value, unit, label = CONSTANTS[name]
        return {"name": name, "label": label, "unit": unit if unit in UNIT_INDEX else "—", "default": value}
    for pattern, unit, label in _GUESSES:
        if pattern.match(name):
            return {"name": name, "label": label, "unit": unit, "default": None}
    return {"name": name, "label": "Variable", "unit": "—", "default": None}


def latex_name(name):
    return sp.latex(sp.Symbol(name))


def equation_latex(equation):
    """LaTeX of an equation/expression in the user's term order."""
    shown = _as_typed(equation, parse(equation))
    obj = shown["lhs"] if shown["rhs"] is None else sp.Eq(shown["lhs"], shown["rhs"], evaluate=False)
    return sp.latex(obj, order="none")


def describe(equation):
    p = parse(equation)
    return {"is_equation": p["rhs"] is not None, "latex": equation_latex(equation),
            "variables": [{**guess_variable(n), "latex": latex_name(n)} for n in p["names"]]}


# ---------------------------------------------------------------- solving

def _step(label, obj):
    if isinstance(obj, sp.Basic):
        return {"label": label, "text": sp.pretty(obj, use_unicode=True, order="none"), "latex": sp.latex(obj, order="none")}
    return {"label": label, "text": obj, "latex": None}


def _as_typed(equation, parsed):
    """The equation in the user's term order for display; some functions (cbrt) can't stay unevaluated."""
    try:
        return parse(equation, evaluate=False)
    except CalcError:
        return parsed


def _latex_number(v):
    mantissa, _, exponent = fmt(v).partition("e")
    text = rf"{mantissa} \times 10^{{{int(exponent)}}}" if exponent else mantissa
    return text if v >= 0 else rf"\left({text}\right)"


def _with_unit(v, unit):
    return f"{fmt(v)} {unit}" if unit and unit != "—" else fmt(v)


def _numeric_roots(f, t):
    """All real roots of f(t) = 0 found numerically (polynomials exactly, others by multi-start Newton)."""
    num, den = sp.fraction(sp.together(f))
    if num.is_polynomial(t):
        try:
            roots = [complex(r) for r in sp.Poly(num, t).nroots(n=15, maxsteps=200)]
        except (sp.PolynomialError, sp.polys.polyerrors.NoConvergence, ValueError):
            roots = []
        return [r.real for r in roots
                if abs(r.imag) <= 1e-9 * max(1.0, abs(r.real)) and _as_real(den.subs(t, r.real)) not in (None, 0.0)]
    roots = []
    for guess in (1, 0.5, 2, 10, 100, 300, 1e3, 1e4, 1e5, 1e6, 0.1, 0.01, 1e-3, 1e-5, -1, -10, -100, -1e3):
        try:
            r = _as_real(sp.nsolve(f, t, guess))
        except (ValueError, TypeError, ZeroDivisionError, OverflowError):
            continue
        if r is not None and all(abs(r - x) > 1e-9 * max(1.0, abs(x)) for x in roots):
            roots.append(r)
    return roots


def _read_inputs(names, values, target):
    """Validate user values; return ({name: SI value}, [blank names], {name: unit})."""
    if not isinstance(values, dict):
        raise CalcError("Values must be an object of {name: {value, unit}}.")
    known, blanks, units = {}, [], {}
    for n in names:
        entry = values.get(n) or {}
        if not isinstance(entry, dict):
            raise CalcError(f"Bad input for {n}.")
        unit = entry.get("unit") or "—"
        if unit not in UNIT_INDEX:
            raise CalcError(f"Unknown unit '{unit}' for {n}.")
        units[n] = unit
        raw = entry.get("value")
        if n == target or raw is None or str(raw).strip() == "":
            blanks.append(n)
            continue
        value = parse_number(raw)
        si = to_si(value, unit)
        if not math.isfinite(si):
            raise CalcError(f"{n} is outside the supported numeric range after unit conversion.")
        q = quantity_of(unit)
        if q in POSITIVE and si <= 0:
            why = "is at or below absolute zero" if q == "temperature" else f"must be positive ({q})"
            raise CalcError(f"{n} = {_with_unit(value, unit)} {why}.")
        known[n] = si
    return known, blanks, units


def solve(equation, values=None, target=None, plot_x=None):
    """Solve `equation` for its single blank variable (or `target`).

    values: {name: {"value": number|str|None, "unit": unit label}}; units come from units.UNITS.
    Without '=', the expression is simply evaluated (scientific-calculator mode).
    """
    if target is not None and not isinstance(target, str):
        raise CalcError("target must be a variable name.")
    p = parse(equation)
    names, syms = p["names"], p["symbols"]
    target = target or None
    if target and target not in names:
        raise CalcError(f"'{target}' is not a variable in this equation.")
    known, blanks, units = _read_inputs(names, values or {}, target)
    subs = {syms[n]: v for n, v in known.items()}
    si_lines = [f"{n} = {_with_unit(from_si(v, units[n]), units[n])} → {_with_unit(v, SI_UNIT[quantity_of(units[n])])}"
                for n, v in known.items() if units[n] != SI_UNIT[quantity_of(units[n])]]

    if p["rhs"] is None:  # plain expression
        if blanks:
            raise CalcError(f"Give a value for every variable to evaluate the expression (missing: {', '.join(blanks)}).")
        value = _as_real(p["lhs"].subs(subs))
        if value is None:
            raise CalcError("Result is undefined or complex (division by zero, log or root of a negative number?).")
        steps = [_step("Expression", _as_typed(equation, p)["lhs"])]
        if si_lines:
            steps.append(_step("Convert inputs to SI", "\n".join(si_lines)))
        steps.append(_step("Result", f"= {fmt(value)}"))
        return {"mode": "evaluate", "target": None, "value": value, "unit": "", "si_value": value, "si_unit": "",
                "other_roots": [], "steps": steps, "plot": None, "summary": f"= {fmt(value)}"}

    if len(blanks) != 1:
        if not blanks:
            raise CalcError("Every variable has a value — clear the one you want to solve for (or choose it in 'Solve for').")
        raise CalcError(f"Leave exactly one variable blank. Blank now: {', '.join(blanks)}.")
    t = blanks[0]
    tsym, t_unit = syms[t], units[t]
    t_q = quantity_of(t_unit)
    expr = p["lhs"] - p["rhs"]
    if not expr.has(tsym):
        raise CalcError(f"{t} cancels out of the equation, so it cannot be solved for.")

    num, _ = sp.fraction(sp.together(expr))
    degree = sp.Poly(num, tsym).degree() if num.is_polynomial(tsym) else None
    general = []
    if degree is None or degree <= 2:  # cubic+ closed forms are unreadable; solve those numerically
        try:
            general = sp.solve(expr, tsym)
        except Exception:  # any symbolic failure just means we fall back to numeric solving
            general = []
    if general:
        candidates = [(v, sol) for sol in general if (v := _as_real(sol.subs(subs))) is not None]
    else:
        candidates = [(v, None) for v in _numeric_roots(expr.subs(subs), tsym)]

    valid = [(v, s) for v, s in candidates if not (t_q in POSITIVE and v <= 0)]
    if not valid:
        if candidates:
            v = candidates[0][0]
            why = "below absolute zero" if t_q == "temperature" else f"not positive, but {t_q} must be"
            raise CalcError(f"No physically valid solution: {t} would be {_with_unit(from_si(v, t_unit), t_unit)} ({why}).")
        raise CalcError(f"No real solution for {t} with these inputs (division by zero, or log/root of a negative number?).")
    unique = {}
    for v, s in sorted(valid, key=lambda c: -c[0]):
        unique.setdefault(float(f"{v:.12g}"), (v, s))
    (si, sol), *rest = unique.values()
    value = from_si(si, t_unit)
    if not math.isfinite(value) or any(not math.isfinite(from_si(v, t_unit)) for v, _ in rest):
        raise CalcError("The solution is outside the supported numeric range in the selected unit.")

    shown_eq = _as_typed(equation, p)
    steps = [_step("Equation", sp.Eq(shown_eq["lhs"], shown_eq["rhs"], evaluate=False))]
    if si_lines:
        steps.append(_step("Convert inputs to SI", "\n".join(si_lines)))
    if sol is not None:
        steps.append(_step(f"Rearrange for {t}", sp.Eq(tsym, sol, evaluate=False)))
        # numbers become display-only symbols so the fraction layout of the formula is kept
        shown = sol.xreplace({syms[n]: sp.Symbol(fmt(v) if v >= 0 else f"({fmt(v)})") for n, v in known.items()})
        step = _step("Substitute (SI units)", sp.Eq(tsym, shown, evaluate=False))
        # LaTeX gets letter-only placeholders (digits in names would become subscripts), then real number markup
        marks = {n: "XQX" + "".join(chr(97 + int(d)) for d in str(i)) for i, n in enumerate(known)}
        latex = sp.latex(sp.Eq(tsym, sol.xreplace({syms[n]: sp.Symbol(m) for n, m in marks.items()}), evaluate=False),
                         order="none", mul_symbol="dot")
        for n in sorted(marks, key=lambda k: -len(marks[k])):  # longest first so XQXba isn't hit by XQXb
            latex = latex.replace(marks[n], _latex_number(known[n]))
        steps.append({**step, "latex": latex})
    else:
        how = f"polynomial of degree {degree} — all roots found" if degree else "Newton's method from several starting points"
        steps.append(_step(f"Solve numerically for {t}", how))
    result = f"{t} = {_with_unit(si, SI_UNIT[t_q])}"
    if t_unit != SI_UNIT[t_q]:
        result += f" = {_with_unit(value, t_unit)}"
    if rest:
        result += "\nOther valid roots: " + ", ".join(_with_unit(from_si(v, t_unit), t_unit) for v, _ in rest)
    steps.append(_step("Result", result))

    return {"mode": "solve", "target": t, "value": value, "unit": t_unit, "si_value": si, "si_unit": SI_UNIT[t_q],
            "other_roots": [from_si(v, t_unit) for v, _ in rest], "steps": steps,
            "plot": _plot(expr, tsym, sol, si, known, syms, units, plot_x),
            "summary": f"{t} = {_with_unit(value, t_unit)}"}


def _plot(expr, tsym, sol, si, known, syms, units, plot_x):
    """Curve of the solved variable versus one input (others held fixed), in the user's units."""
    plottable = [n for n in known if n not in CONSTANTS]
    if not plottable:
        return None
    t_q = quantity_of(units[tsym.name])
    preferred = ["volume", "temperature"] if t_q != "volume" else ["temperature", "pressure"]
    state = re.sub(r"^\D+", "", tsym.name)  # "2" for P2: plot against V2, the same state, by default
    x = plot_x if plot_x in plottable else min(plottable, key=lambda n: (
        preferred.index(quantity_of(units[n])) if quantity_of(units[n]) in preferred else 9,
        re.sub(r"^\D+", "", n) != state))
    x0 = known[x]
    lo, hi = (0.5 * x0, 2 * x0) if x0 > 0 else (2 * x0, 0.5 * x0) if x0 < 0 else (-1.0, 1.0)
    if not all(map(math.isfinite, (lo, hi, hi-lo))):
        return None
    xs = [lo + (hi - lo) * i / 59 for i in range(60)]
    others = {syms[n]: v for n, v in known.items() if n != x}
    ys = []
    if sol is not None:
        f = sp.lambdify(syms[x], sol.subs(others), "math")
        for xv in xs:
            try:
                ys.append(f(xv))
            except (ValueError, ZeroDivisionError, OverflowError, TypeError):
                ys.append(None)
    else:
        g, guess = expr.subs(others), si
        for xv in xs:
            try:
                guess = float(sp.nsolve(g.subs(syms[x], xv), tsym, guess))
                ys.append(guess)
            except (ValueError, TypeError, ZeroDivisionError, OverflowError):
                ys.append(None)
    points = [[from_si(xv, units[x]), from_si(yv, units[tsym.name])] for xv, yv in zip(xs, ys)
              if isinstance(yv, (int, float)) and math.isfinite(yv) and not (t_q in POSITIVE and yv <= 0)]
    points = [p for p in points if all(map(math.isfinite, p))]
    marker = [from_si(x0, units[x]), from_si(si, units[tsym.name])]
    if not all(map(math.isfinite, marker)):
        return None
    return {"x": x, "y": tsym.name, "x_unit": units[x], "y_unit": units[tsym.name], "points": points,
            "marker": marker, "choices": plottable}


# ---------------------------------------------------------------- JSON entry point (web API + tests)

@functools.lru_cache(maxsize=1)
def catalog():
    return {
        "categories": CATEGORIES,
        "formulas": [{**f, "latex": equation_latex(f["equation"]),
                      "variables": [{"name": n, "label": s[0], "unit": s[1], "default": s[2] if len(s) > 2 else None,
                                     "latex": latex_name(n)} for n, s in f["variables"].items()]} for f in FORMULAS],
        "units": {q: list(u) for q, u in UNITS.items()},
        "constants": [{"name": k, "value": v, "unit": u, "label": d} for k, (v, u, d) in CONSTANTS.items()],
        "functions": list(FUNCTIONS) + list(NAMED_NUMBERS),
    }


def handle(payload):
    """Dispatch one JSON request: {"action": "catalog"|"describe"|"solve"|"convert", ...}."""
    try:
        if not isinstance(payload, dict):
            raise CalcError("Request body must be a JSON object.")
        action = payload.get("action")
        if action == "catalog":
            return {"ok": True, **catalog()}
        if action == "describe":
            return {"ok": True, **describe(payload.get("equation"))}
        if action == "solve":
            return {"ok": True, **solve(payload.get("equation"), payload.get("values") or {},
                                        payload.get("target"), payload.get("plot_x"))}
        if action == "convert":
            src, dst = payload.get("from"), payload.get("to")
            if src not in UNIT_INDEX or dst not in UNIT_INDEX:
                raise CalcError("Unknown unit.")
            if quantity_of(src) != quantity_of(dst):
                raise CalcError(f"Cannot convert {quantity_of(src)} to {quantity_of(dst)}.")
            value = convert(parse_number(payload.get("value", "")), src, dst)
            if not math.isfinite(value):
                raise CalcError("Conversion is outside the supported numeric range.")
            return {"ok": True, "value": value}
        raise CalcError("Unknown action.")
    except CalcError as e:
        return {"ok": False, "error": str(e)}
    except Exception as e:  # never leak a stack trace to the client; sympy can raise many exotic types
        return {"ok": False, "error": f"Could not compute this ({type(e).__name__}). Try simplifying the equation."}
