"""Optional real Tk GUI smoke test. Run from root: python tests/smoke_desktop.py
Alternatively: python -m pytest is the headless calculation/API suite.
On Linux without a display: xvfb-run -a python tests/smoke_desktop.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from desktop import App

app = App()
try:
    app.update()
    assert 'PhysiForge' in app.title()
    for name, value in [('V', 10), ('n', 1), ('T', 300)]:
        app.rows[name][0].set(str(value))
    app.calculate(); app.update()
    assert '249.434' in app.result_lbl.cget('text')
    assert 'Rearrange' in app.steps.get('1.0', 'end')
    if hasattr(app, 'fig'):
        assert app.plot_x.get()
    app.clear_values(); app.update()
    assert not app.result_lbl.cget('text') and not app.steps.get('1.0', 'end').strip() and not app.plot_x.get()
    app.calculate(); app.update()
    assert 'exactly one' in app.result_lbl.cget('text') and not app.steps.get('1.0', 'end').strip()
    app.hist_list.selection_set(0); app._restore_history(None); app.update()
    assert '249.434' in app.result_lbl.cget('text')
    app.eq_var.set('bad('); app.load_formula('custom'); app.update()
    assert 'Unknown function' in app.result_lbl.cget('text')
    app.eq_var.set('2+2'); app.calculate(); app.update()
    assert '= 4' in app.result_lbl.cget('text')
    app.cv_q.set('temperature'); app._converter_quantity(); app.cv_from.set('°C'); app.cv_to.set('°F'); app.cv_value.set('100')
    assert '212' in app.cv_out.get()
    app.subject.set('Electricity & Magnetism'); app.search.set('ohm'); app.update()
    assert app.tree.exists('ohm') and not app.tree.exists('ideal_gas')
    print('Desktop smoke passed: startup, solve, steps/plot, clear, error, history restore, custom equation, converter, search.')
finally:
    app.destroy()
