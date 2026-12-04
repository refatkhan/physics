"""PhysiForge desktop GUI (tkinter + matplotlib).  Run:  python desktop.py"""

import base64
import csv
import io
import math
import time
import tkinter as tk
from tkinter import filedialog, ttk
from tkinter import font as tkfont

from thermocalc import CalcError, describe, solve
from thermocalc.constants import CONSTANTS
from thermocalc.formulas import CATEGORIES, FORMULAS, FORMULAS_BY_ID
from thermocalc.solver import FUNCTIONS, equation_latex, fmt, latex_name, parse_number
from thermocalc.units import UNIT_INDEX, UNITS, convert, quantity_of

try:  # plotting is optional; the calculator works without matplotlib
    import matplotlib
    import numpy as np
    from matplotlib import mathtext
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.collections import LineCollection
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.figure import Figure
    from matplotlib.font_manager import FontProperties

    matplotlib.rcParams["mathtext.fontset"] = "cm"  # textbook Computer Modern, like the web UI's KaTeX
    matplotlib.rcParams["savefig.transparent"] = True  # equation images sit on the dark panel
except ImportError:
    Figure = None

CUSTOM = "custom"
AUTO = "(the blank field)"
# PhysiForge cobalt laboratory palette shared with the web UI.
BG, PANEL, PANEL2, LINE = "#101418", "#1B222A", "#27313B", "#425260"
INK, MUTED, HOT, ERROR = "#F4F7FA", "#C0CBD5", "#FFBD80", "#FFB0AE"
IRON = ["#79E5F4", "#87C7F0", "#B5ACF8", "#FFD69D", "#FFBD80"]  # thermal-inspired display gradient


def iron_at(t):
    """Colour at position t (0..1) along the ironbow gradient."""
    t = min(max(t, 0.0), 1.0) * (len(IRON) - 1)
    i = min(int(t), len(IRON) - 2)
    a, b = (tuple(int(c[k:k + 2], 16) for k in (1, 3, 5)) for c in IRON[i:i + 2])
    return "#" + "".join(f"{round(x + (y - x) * (t - i)):02x}" for x, y in zip(a, b))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PhysiForge — Physics Laboratory")
        k = self.winfo_fpixels("1i") / 96  # >1 on scaled (high-DPI) displays
        self.geometry(f"{min(int(1320 * k), self.winfo_screenwidth() - 40)}x{min(int(820 * k), self.winfo_screenheight() - 90)}")
        self.minsize(int(1000 * k), int(620 * k))
        self.configure(bg=BG)
        families = set(tkfont.families(self))
        self.sans = next((f for f in ("IBM Plex Sans", "Segoe UI") if f in families), "TkDefaultFont")
        self.mono = next((f for f in ("IBM Plex Mono", "Cascadia Mono", "Consolas") if f in families), "TkFixedFont")
        self._style()
        self.rows = {}  # name -> (value var, unit var)
        self.history = []
        self.focused_entry = None
        self._math_cache = {}  # Tk images must stay referenced or they vanish
        self.formula_id = CUSTOM
        self.equation = ""

        masthead = ttk.Frame(self, padding=(18, 12))
        masthead.pack(fill="x")
        ttk.Label(masthead, text="PHYSIFORGE", style="Title.TLabel").pack(side="left")
        ttk.Label(masthead, text="PHY 101  /  Physics laboratory", style="Muted.TLabel").pack(side="right")
        paned = ttk.PanedWindow(self, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=8, pady=8)
        left, center, right = ttk.Frame(paned, padding=8), ttk.Frame(paned, padding=(14, 8)), ttk.Notebook(paned)
        paned.add(left, weight=1)
        paned.add(center, weight=3)
        paned.add(right, weight=2)
        self._build_left(left)
        self._build_center(center)
        self._build_right(right)
        self.bind("<Return>", lambda _e: self.calculate())
        self.load_formula("ideal_gas")

    # ------------------------------------------------------------ layout
    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=INK, fieldbackground=PANEL, bordercolor=LINE, lightcolor=PANEL,
                    darkcolor=PANEL, troughcolor=BG, selectbackground=HOT, selectforeground=BG, insertcolor=INK,
                    arrowcolor=MUTED, font=(self.sans, 10))
        s.configure("TEntry", padding=6)
        s.map("TEntry", bordercolor=[("focus", HOT)], lightcolor=[("focus", HOT)])
        s.configure("TCombobox", padding=4, background=PANEL2)
        s.map("TCombobox", fieldbackground=[("readonly", PANEL)], foreground=[("readonly", INK)],
              selectbackground=[("readonly", PANEL)], selectforeground=[("readonly", INK)], bordercolor=[("focus", HOT)])
        self.option_add("*TCombobox*Listbox.background", PANEL2)
        self.option_add("*TCombobox*Listbox.foreground", INK)
        self.option_add("*TCombobox*Listbox.selectBackground", HOT)
        self.option_add("*TCombobox*Listbox.selectForeground", BG)
        s.configure("TButton", background=PANEL2, padding=(12, 6))
        s.map("TButton", background=[("active", LINE)])
        s.configure("Accent.TButton", background=HOT, foreground=BG, bordercolor=HOT, font=(self.sans, 11, "bold"),
                    padding=(18, 7))
        s.map("Accent.TButton", background=[("active", "#FFD3AD")])
        s.configure("Treeview", background=BG, fieldbackground=BG, rowheight=int(26 * self.winfo_fpixels("1i") / 96))
        s.map("Treeview", background=[("selected", "#34466B")], foreground=[("selected", INK)])
        s.configure("Treeview.Heading", background=PANEL2, foreground=MUTED, relief="flat")
        s.configure("TNotebook", background=BG, tabmargins=0)
        s.configure("TNotebook.Tab", background=BG, foreground=MUTED, padding=(14, 6))
        s.map("TNotebook.Tab", background=[("selected", PANEL)], foreground=[("selected", INK)])
        s.configure("TScrollbar", background=PANEL2, bordercolor=BG)
        s.configure("Title.TLabel", font=(self.sans, 19, "bold"))
        s.configure("Eq.TLabel", font=("Cambria", 19), foreground=HOT)
        s.configure("Muted.TLabel", foreground=MUTED)
        s.configure("Head.TLabel", font=(self.sans, 10, "bold"), foreground=MUTED)
        s.configure("Sym.TLabel", font=("Cambria", 14, "bold"))
        s.configure("Result.TLabel", font=(self.mono, 24, "bold"), foreground=INK)
        s.configure("Error.TLabel", font=(self.sans, 11, "bold"), foreground=ERROR)

    def _build_left(self, parent):
        ttk.Label(parent, text="Formulas", style="Head.TLabel").pack(anchor="w")
        self.subject = tk.StringVar(value="All subjects")
        self.subject_choices = {"All subjects": CATEGORIES, "Thermodynamics": CATEGORIES[:5], **{cat:[cat] for cat in CATEGORIES[5:]}}
        chooser = ttk.Combobox(parent, textvariable=self.subject, values=list(self.subject_choices), state="readonly")
        chooser.pack(fill="x", pady=(4, 2))
        chooser.bind("<<ComboboxSelected>>", lambda _e: self._fill_tree())
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self._fill_tree())
        ttk.Entry(parent, textvariable=self.search).pack(fill="x", pady=(4, 6))
        self.tree = ttk.Treeview(parent, show="tree", selectmode="browse")
        self.tree.column("#0", width=int(270 * self.winfo_fpixels("1i") / 96))
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)
        self._fill_tree()

    def _fill_tree(self):
        terms = self.search.get().lower().split()
        self.tree.delete(*self.tree.get_children())
        self.tree.insert("", "end", iid=CUSTOM, text="✎  Custom formula / calculator")
        for cat in self.subject_choices[self.subject.get()]:
            items = [f for f in FORMULAS if f["category"] == cat and all(
                term in (f["name"] + " " + f["equation"] + " " + cat + " " + f["note"] + " " + str(f["variables"])).lower()
                for term in terms)]
            if items:
                self.tree.insert("", "end", iid=cat, text=cat, open=True)
                for f in items:
                    self.tree.insert(cat, "end", iid=f["id"], text=f["name"])

    def _build_center(self, parent):
        self.title_lbl = ttk.Label(parent, style="Title.TLabel")
        self.title_lbl.pack(anchor="w")
        self.eq_lbl = ttk.Label(parent, style="Eq.TLabel")
        self.eq_lbl.pack(anchor="w", pady=(2, 0))
        self.note_lbl = ttk.Label(parent, style="Muted.TLabel", wraplength=640, justify="left")
        self.note_lbl.pack(anchor="w", pady=(2, 8))

        self.anchor = ttk.Frame(parent)  # holds the custom-equation row only in custom mode
        self.anchor.pack(fill="x")
        self.custom_frame = ttk.Frame(self.anchor)
        self.eq_var = tk.StringVar(value="Q = m*c*(T2 - T1)")
        eq_entry = ttk.Entry(self.custom_frame, textvariable=self.eq_var, font=(self.mono, 13))
        eq_entry.pack(side="left", fill="x", expand=True)
        eq_entry.bind("<FocusIn>", lambda _e: setattr(self, "focused_entry", eq_entry))
        eq_entry.bind("<Return>", lambda _e: (self.apply_equation(), "break")[1])
        ttk.Button(self.custom_frame, text="Use equation", command=self.apply_equation).pack(side="left", padx=(6, 0))

        target_row = ttk.Frame(parent)
        target_row.pack(fill="x", pady=(8, 4))
        ttk.Label(target_row, text="Solve for:").pack(side="left")
        self.target = ttk.Combobox(target_row, state="readonly", width=20)
        self.target.pack(side="left", padx=6)
        ttk.Label(target_row, text="Leave one value blank, or pick the unknown here.", style="Muted.TLabel").pack(side="left")

        self.vars_frame = ttk.Frame(parent)
        self.vars_frame.pack(fill="x", pady=4)

        buttons = ttk.Frame(parent)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="Calculate", style="Accent.TButton", command=self.calculate).pack(side="left")
        ttk.Button(buttons, text="Clear values", command=self.clear_values).pack(side="left", padx=6)
        ttk.Button(buttons, text="Copy result", command=self.copy_result).pack(side="left")

        self.result_lbl = ttk.Label(parent, style="Result.TLabel", wraplength=680, justify="left")
        self.result_lbl.pack(anchor="w", pady=(6, 2))
        self.iron_on = False
        self.iron = tk.Canvas(parent, height=4, highlightthickness=0, bg=BG)
        self.iron.pack(fill="x", pady=(0, 10))
        self.iron.bind("<Configure>", lambda _e: self._draw_iron(self.iron_on))
        ttk.Label(parent, text="Working", style="Head.TLabel").pack(anchor="w")
        box = ttk.Frame(parent)
        box.pack(fill="both", expand=True)
        self.steps = tk.Text(box, font=(self.mono, 11), wrap="none", relief="flat", bg=PANEL, fg=INK,
                             insertbackground=INK, selectbackground=HOT, highlightthickness=0,
                             padx=10, pady=8, height=12, state="disabled")
        scroll = ttk.Scrollbar(box, command=self.steps.yview)
        self.steps.configure(yscrollcommand=scroll.set)
        self.steps.tag_configure("label", foreground=HOT, font=(self.sans, 11, "bold"), spacing1=4)
        scroll.pack(side="right", fill="y")
        self.steps.pack(side="left", fill="both", expand=True)

    def _build_right(self, nb):
        # Plot
        plot_tab = ttk.Frame(nb, padding=8)
        nb.add(plot_tab, text="Plot")
        top = ttk.Frame(plot_tab)
        top.pack(fill="x")
        ttk.Label(top, text="x-axis:").pack(side="left")
        self.plot_x = ttk.Combobox(top, state="readonly", width=12)
        self.plot_x.pack(side="left", padx=6)
        self.plot_x.bind("<<ComboboxSelected>>", lambda _e: self.calculate())
        if Figure:
            self.fig = Figure(figsize=(5, 4), dpi=int(100 * self.winfo_fpixels("1i") / 96), facecolor=PANEL)
            self.ax = self.fig.add_subplot(111)
            self.canvas = FigureCanvasTkAgg(self.fig, master=plot_tab)
            self.canvas.get_tk_widget().pack(fill="both", expand=True, pady=(6, 0))
        else:
            ttk.Label(plot_tab, text="Install matplotlib to see plots.").pack(pady=20)

        # Constants
        const_tab = ttk.Frame(nb, padding=8)
        nb.add(const_tab, text="Constants")
        ttk.Label(const_tab, text="Click a field, then double-click a constant to insert it.", style="Muted.TLabel",
                  wraplength=380).pack(anchor="w", pady=(0, 6))
        self.const_tree = ttk.Treeview(const_tab, columns=("value", "unit"), show="tree headings")
        self.const_tree.heading("#0", text="Name")
        self.const_tree.heading("value", text="Value")
        self.const_tree.heading("unit", text="Unit")
        self.const_tree.column("#0", width=110)
        self.const_tree.column("value", width=110)
        self.const_tree.column("unit", width=90)
        for name, (value, unit, label) in CONSTANTS.items():
            self.const_tree.insert("", "end", iid=name, text=name, values=(f"{value:.10g}", unit))
        self.const_tree.pack(fill="both", expand=True)
        self.const_tip = ttk.Label(const_tab, style="Muted.TLabel", wraplength=380)
        self.const_tip.pack(anchor="w", pady=(6, 0))
        self.const_tree.bind("<<TreeviewSelect>>", lambda _e: self.const_tip.configure(
            text=CONSTANTS[self.const_tree.selection()[0]][2] if self.const_tree.selection() else ""))
        self.const_tree.bind("<Double-1>", self._insert_constant)

        # Unit converter
        conv = ttk.Frame(nb, padding=12)
        nb.add(conv, text="Units")
        self.cv_value, self.cv_q = tk.StringVar(value="25"), tk.StringVar(value="temperature")
        self.cv_from, self.cv_to, self.cv_out = tk.StringVar(value="°C"), tk.StringVar(value="°F"), tk.StringVar()
        ttk.Label(conv, text="Quantity").grid(row=0, column=0, sticky="w", pady=4)
        q_box = ttk.Combobox(conv, textvariable=self.cv_q, values=list(UNITS), state="readonly", width=24)
        q_box.grid(row=0, column=1, sticky="w")
        ttk.Label(conv, text="Value").grid(row=1, column=0, sticky="w", pady=4)
        ttk.Entry(conv, textvariable=self.cv_value, width=18).grid(row=1, column=1, sticky="w")
        ttk.Label(conv, text="From").grid(row=2, column=0, sticky="w", pady=4)
        self.cv_from_box = ttk.Combobox(conv, textvariable=self.cv_from, state="readonly", width=16)
        self.cv_from_box.grid(row=2, column=1, sticky="w")
        ttk.Label(conv, text="To").grid(row=3, column=0, sticky="w", pady=4)
        self.cv_to_box = ttk.Combobox(conv, textvariable=self.cv_to, state="readonly", width=16)
        self.cv_to_box.grid(row=3, column=1, sticky="w")
        ttk.Label(conv, textvariable=self.cv_out, style="Result.TLabel").grid(row=4, column=0, columnspan=2, sticky="w", pady=12)
        q_box.bind("<<ComboboxSelected>>", lambda _e: self._converter_quantity())
        for v in (self.cv_value, self.cv_from, self.cv_to):
            v.trace_add("write", lambda *_: self._convert())
        self._converter_quantity(keep=True)

        # History
        hist = ttk.Frame(nb, padding=8)
        nb.add(hist, text="History")
        self.hist_list = tk.Listbox(hist, font=(self.mono, 10), relief="flat", activestyle="none", bg=PANEL, fg=INK,
                                    selectbackground=HOT, selectforeground=BG, highlightthickness=0)
        self.hist_list.pack(fill="both", expand=True)
        self.hist_list.bind("<Double-1>", self._restore_history)
        hb = ttk.Frame(hist)
        hb.pack(fill="x", pady=(6, 0))
        ttk.Label(hb, text="Double-click to reload.", style="Muted.TLabel").pack(side="left")
        ttk.Button(hb, text="Export CSV", command=self.export_history).pack(side="right")
        ttk.Button(hb, text="Clear", command=self.clear_history).pack(side="right", padx=6)

    # ------------------------------------------------------------ formulas & inputs
    def _on_tree_select(self, _e):
        sel = self.tree.selection()
        if sel and (sel[0] == CUSTOM or sel[0] in FORMULAS_BY_ID):
            self.load_formula(sel[0])

    def load_formula(self, fid):
        self.formula_id = fid
        self.focused_entry = None
        if fid == CUSTOM:
            self.title_lbl.configure(text="Custom formula / calculator")
            self._set_equation(None, "")
            self.note_lbl.configure(text="Type an equation with '=' and leave one variable blank to solve it, "
                                         "or type a plain expression (e.g. sqrt(2)*pi) to evaluate it. Use ^ or ** "
                                         f"for powers. Functions: {', '.join(FUNCTIONS)}, pi. Constant names such as "
                                         "R, sigma, k_B are pre-filled.")
            self.custom_frame.pack(fill="x")
            self.equation = ""
            self.apply_equation()
            return
        else:
            f = FORMULAS_BY_ID[fid]
            self.custom_frame.pack_forget()
            self.title_lbl.configure(text=f["name"])
            self._set_equation(equation_latex(f["equation"]), f["equation"].replace("*", "·"))
            self.note_lbl.configure(text=f"{f['category']}.  {f['note']}")
            self.equation = f["equation"]
            self._build_rows([{"name": n, "label": s[0], "unit": s[1], "default": s[2] if len(s) > 2 else None,
                               "units": list(UNITS[quantity_of(s[1])])} for n, s in f["variables"].items()])
        self._show_result("", ok=True)

    def _math(self, latex, size, color):
        """Render LaTeX with matplotlib mathtext to a Tk image (None if unavailable or unsupported)."""
        if not Figure or not latex:
            return None
        key = (latex, size, color)
        if key not in self._math_cache:
            self._math_cache[key] = self._render_math(latex, size, color)
        return self._math_cache[key]

    def _render_math(self, latex, size, color):
        buf = io.BytesIO()
        try:
            mathtext.math_to_image(f"${latex}$", buf, prop=FontProperties(size=size), format="png", color=color,
                                   dpi=int(100 * self.winfo_fpixels("1i") / 96))
        except ValueError:  # LaTeX that mathtext can't parse: caller falls back to plain text
            return None
        return tk.PhotoImage(data=base64.b64encode(buf.getvalue()))

    def _set_equation(self, latex, fallback):
        img = self._math(latex, 22, HOT)
        self.eq_lbl.configure(image=img or "", text="" if img else fallback)

    def apply_equation(self):
        try:
            info = describe(self.eq_var.get())
        except CalcError as e:
            self._show_result(str(e), ok=False)
            return False
        self.equation = self.eq_var.get()
        self._set_equation(info["latex"], self.equation)
        all_units = list(UNIT_INDEX)
        variables = []
        for v in info["variables"]:
            same = list(UNITS[quantity_of(v["unit"])])
            variables.append({**v, "units": same + [u for u in all_units if u not in same]})
        self._build_rows(variables, keep=True)
        self._show_result("" if info["variables"] else "Expression — press Calculate.", ok=True)
        return True

    def _build_rows(self, variables, keep=False):
        old = {n: (v.get(), u.get()) for n, (v, u) in self.rows.items()} if keep else {}
        for w in self.vars_frame.winfo_children():
            w.destroy()
        self.rows = {}
        for col, head in enumerate(["Symbol", "Quantity", "Value", "Unit"]):
            ttk.Label(self.vars_frame, text=head, style="Head.TLabel").grid(row=0, column=col, sticky="w", padx=4)
        for i, var in enumerate(variables, start=1):
            name = var["name"]
            default = "" if var.get("default") is None else f"{var['default']:.10g}"
            value = tk.StringVar(value=old.get(name, (default,))[0])
            unit = tk.StringVar(value=old.get(name, (None, var["unit"]))[1])
            img = self._math(latex_name(name), 15, INK)
            ttk.Label(self.vars_frame, text="" if img else name, image=img or "", style="Sym.TLabel").grid(
                row=i, column=0, sticky="w", padx=4, pady=3)
            ttk.Label(self.vars_frame, text=var["label"], style="Muted.TLabel").grid(row=i, column=1, sticky="w", padx=4)
            entry = ttk.Entry(self.vars_frame, textvariable=value, width=20, font=(self.mono, 11))
            entry.grid(row=i, column=2, padx=4)
            entry.bind("<FocusIn>", lambda _e, en=entry, n=name: setattr(self, "focused_entry", (en, n)))
            ttk.Combobox(self.vars_frame, textvariable=unit, values=var["units"], state="readonly",
                         width=14).grid(row=i, column=3, padx=4)
            self.rows[name] = (value, unit)
        self.vars_frame.columnconfigure(1, weight=1)
        self.target.configure(values=[AUTO] + list(self.rows))
        self.target.set(AUTO)
        self.plot_x.configure(values=[])
        self.plot_x.set("")

    def _insert_constant(self, _e):
        sel = self.const_tree.selection()
        if not sel or not self.focused_entry:
            return
        name = sel[0]
        value, unit, _ = CONSTANTS[name]
        if isinstance(self.focused_entry, tuple):  # a value field: insert the number (and its unit if it fits)
            _, var_name = self.focused_entry
            if var_name not in self.rows:  # rows were rebuilt since that field had focus
                return
            value_var, unit_var = self.rows[var_name]
            value_var.set(f"{value:.10g}")
            if unit in UNIT_INDEX and quantity_of(unit) == quantity_of(unit_var.get()):
                unit_var.set(unit)
        else:  # the custom equation field: insert the constant's name
            self.focused_entry.insert("insert", name)

    def clear_values(self):
        for value, _ in self.rows.values():
            value.set("")
        self._show_result("", ok=True)

    # ------------------------------------------------------------ calculation
    def calculate(self):
        if self.formula_id == CUSTOM and (not self.equation or self.eq_var.get() != self.equation) and not self.apply_equation():
            return
        values = {n: {"value": v.get(), "unit": u.get()} for n, (v, u) in self.rows.items()}
        target = None if self.target.get() == AUTO else self.target.get()
        try:
            r = solve(self.equation, values, target, plot_x=self.plot_x.get() or None)
        except CalcError as e:
            self._show_result(str(e), ok=False)
            return
        except Exception as e:  # keep the GUI alive on unexpected sympy failures
            self._show_result(f"Could not compute this ({type(e).__name__}).", ok=False)
            return
        self._show_result(r["summary"], ok=True, solved=True)
        self._set_steps(r["steps"])
        self._draw_plot(r["plot"])
        title = "Custom" if self.formula_id == CUSTOM else FORMULAS_BY_ID[self.formula_id]["name"]
        self.history.append({"time": time.strftime("%Y-%m-%d %H:%M:%S"), "formula": self.formula_id, "title": title,
                             "equation": self.equation, "values": values, "target": target, "summary": r["summary"]})
        self.hist_list.insert("end", f"{title}:  {r['summary']}")

    def _show_result(self, text, ok, solved=False):
        self.result_lbl.configure(text=text, style="Result.TLabel" if ok else "Error.TLabel")
        self._draw_iron(solved)
        if not solved:
            self._set_steps([])
            self._draw_plot(None)

    def _draw_iron(self, show):
        """The ironbow strip under a fresh answer (same signature as the web UI)."""
        self.iron_on = show
        self.iron.delete("all")
        if show:
            w, n = max(self.iron.winfo_width(), 1), 120
            for i in range(n):
                self.iron.create_rectangle(i * w / n, 0, (i + 1) * w / n + 1, 4, width=0, fill=iron_at(i / (n - 1)))

    def _set_steps(self, steps):
        """Show the working: maths as rendered images, plain steps (unit conversion, result) as text."""
        self.steps.configure(state="normal")
        self.steps.delete("1.0", "end")
        self.step_images = []  # keep references so Tk doesn't drop the images
        for i, s in enumerate(steps or [], start=1):
            self.steps.insert("end", f"{i}  {s['label']}\n", "label")
            img = self._render_math(s["latex"], 15, INK) if s["latex"] else None
            if img:
                self.step_images.append(img)
                self.steps.image_create("end", image=img, padx=18, pady=2)
                self.steps.insert("end", "\n\n")
            else:
                self.steps.insert("end", "\n".join("   " + line for line in s["text"].splitlines()) + "\n\n")
        self.steps.configure(state="disabled")

    def _draw_plot(self, plot):
        if not Figure:
            return
        ax = self.ax
        ax.clear()
        ax.set_facecolor(PANEL)
        for spine in ax.spines.values():
            spine.set_color(LINE)
        ax.tick_params(colors=MUTED, labelsize=8)
        if plot and plot["points"]:
            self.plot_x.configure(values=plot["choices"])
            self.plot_x.set(plot["x"])
            pts = np.array(plot["points"])
            segments = np.stack([pts[:-1], pts[1:]], axis=1)
            curve = LineCollection(segments, cmap=LinearSegmentedColormap.from_list("ironbow", IRON), linewidth=2.6)
            curve.set_array(np.linspace(0, 1, len(segments)))
            ax.add_collection(curve)
            ax.autoscale()
            ax.plot(*plot["marker"], "o", color=HOT, markeredgecolor=PANEL, markeredgewidth=2, markersize=10,
                    label="your answer")
            unit = lambda u: f" [{u}]" if u and u != "—" else ""
            ax.set_xlabel(plot["x"] + unit(plot["x_unit"]), color=MUTED)
            ax.set_ylabel(plot["y"] + unit(plot["y_unit"]), color=MUTED)
            ax.set_title(f"{plot['y']} against {plot['x']}, other inputs fixed", fontsize=10, color=INK)
            ax.grid(color=LINE, linewidth=0.8)
            ax.legend(loc="best", fontsize=8, facecolor=PANEL2, edgecolor=LINE, labelcolor=INK)
        else:
            self.plot_x.configure(values=[])
            self.plot_x.set("")
            ax.set_xticks([])
            ax.set_yticks([])
            ax.text(0.5, 0.5, "Solve something to see how the answer\nchanges with one input.", ha="center",
                    va="center", color=MUTED, transform=ax.transAxes)
        self.fig.tight_layout()
        self.canvas.draw_idle()

    def copy_result(self):
        self.clipboard_clear()
        self.clipboard_append(self.result_lbl.cget("text"))

    # ------------------------------------------------------------ converter
    def _converter_quantity(self, keep=False):
        units = list(UNITS[self.cv_q.get()])
        self.cv_from_box.configure(values=units)
        self.cv_to_box.configure(values=units)
        if not keep:
            self.cv_from.set(units[0])
            self.cv_to.set(units[min(1, len(units) - 1)])
        self._convert()

    def _convert(self):
        try:
            out = convert(parse_number(self.cv_value.get()), self.cv_from.get(), self.cv_to.get())
            if not math.isfinite(out):
                raise ValueError("Conversion is outside the supported numeric range.")
            self.cv_out.set(f"= {fmt(out)} {self.cv_to.get()}")
        except (CalcError, ValueError, KeyError):
            self.cv_out.set("—")

    # ------------------------------------------------------------ history
    def _restore_history(self, _e):
        sel = self.hist_list.curselection()
        if not sel:
            return
        h = self.history[sel[0]]
        if h["formula"] == CUSTOM:
            self.eq_var.set(h["equation"])
        self.load_formula(h["formula"])
        for name, entry in h["values"].items():
            if name in self.rows:
                self.rows[name][0].set(entry["value"])
                self.rows[name][1].set(entry["unit"])
        self.target.set(h["target"] or AUTO)
        self.calculate()

    def clear_history(self):
        self.history.clear()
        self.hist_list.delete(0, "end")

    def export_history(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")],
                                            initialfile="physiforge_history.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["time", "formula", "equation", "inputs", "result"])
            for h in self.history:
                inputs = "; ".join(f"{n}={e['value']} {e['unit']}" for n, e in h["values"].items() if str(e["value"]).strip())
                def csv_safe(value):
                    value = str(value)
                    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")) else value
                w.writerow([csv_safe(v) for v in (h["time"], h["title"], h["equation"], inputs, h["summary"])])


if __name__ == "__main__":
    try:  # crisp text on scaled Windows displays instead of a blurry bitmap-stretched window
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    App().mainloop()
