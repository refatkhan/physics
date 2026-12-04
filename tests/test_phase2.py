"""Physics benchmark cases with physically meaningful inputs and explicit unit conversions."""
import math
from collections import Counter
import pytest
from thermocalc import handle
from thermocalc.formulas import FORMULAS, FORMULAS_BY_ID
from thermocalc.units import convert, UNIT_INDEX
from thermocalc.solver import parse

CASES = [('velocity_time',
  {'vf': ('', 'm/s (signed)'), 'vi': (-2, 'm/s (signed)'), 'a': (3, 'm/s²'), 't': (4, 's')},
  10,
  'm/s (signed)'),
 ('displacement_time',
  {'dx': ('', 'Δm'), 'vi': (2, 'm/s (signed)'), 'a': (3, 'm/s²'), 't': (4, 's')},
  32,
  'Δm'),
 ('velocity_displacement',
  {'vf': ('', 'm/s (signed)'), 'vi': (3, 'm/s (signed)'), 'a': (2, 'm/s²'), 'dx': (4, 'Δm')},
  5,
  'm/s (signed)'),
 ('average_velocity',
  {'vavg': ('', 'm/s (signed)'), 'vi': (-3, 'm/s (signed)'), 'vf': (7, 'm/s (signed)')},
  2,
  'm/s (signed)'),
 ('newton_second', {'F': ('', 'N'), 'm': (5, 'kg'), 'a': (-2, 'm/s²')}, -10, 'N'),
 ('weight', {'Fg': ('', 'N'), 'm': (2, 'kg'), 'g0': (9.80665, 'm/s²')}, 19.6133, 'N'),
 ('momentum', {'p': ('', 'kg·m/s'), 'm': (2, 'kg'), 'vel': (-3, 'm/s (signed)')}, -6, 'kg·m/s'),
 ('impulse', {'Jimp': ('', 'N·s'), 'Favg': (-12, 'N'), 't': (0.5, 's')}, -6, 'N·s'),
 ('kinetic_energy', {'KE': ('', 'J'), 'm': (4, 'kg'), 'vel': (3, 'm/s')}, 18, 'J'),
 ('gravitational_pe',
  {'dU': ('', 'J'), 'm': (2, 'kg'), 'g0': (9.80665, 'm/s²'), 'dh': (-3, 'Δm')},
  -58.8399,
  'J'),
 ('mechanical_work', {'Work': ('', 'J'), 'F': (10, 'N'), 'dx': (4, 'm'), 'theta': (60, '°')}, 20, 'J'),
 ('mechanical_power', {'Power': ('', 'W'), 'Work': (450, 'J'), 't': (3, 's')}, 150, 'W'),
 ('hooke', {'F': ('', 'N'), 'ks': (200, 'N/m'), 'dx': (0.05, 'Δm')}, -10, 'N'),
 ('spring_energy', {'U': ('', 'J'), 'ks': (200, 'N/m'), 'dx': (0.1, 'Δm')}, 1, 'J'),
 ('centripetal_force', {'Fc': ('', 'N'), 'm': (2, 'kg'), 'vel': (3, 'm/s'), 'r': (0.5, 'm')}, 36, 'N'),
 ('angular_velocity', {'vel': ('', 'm/s'), 'omega': (4, 'rad/s'), 'r': (0.5, 'm')}, 2, 'm/s'),
 ('torque', {'tau': ('', 'N·m'), 'F': (15, 'N'), 'r': (0.2, 'm')}, 3, 'N·m'),
 ('angular_momentum',
  {'Lz': ('', 'kg·m²/s'), 'Irot': (2, 'kg·m²'), 'omega': (3, 'rad/s')},
  6,
  'kg·m²/s'),
 ('rotational_energy', {'KE': ('', 'J'), 'Irot': (2, 'kg·m²'), 'omega': (4, 'rad/s')}, 16, 'J'),
 ('gravitation',
  {'Fg': ('', 'N'),
   'G_grav': (6.6743e-11, 'N·m²/kg²'),
   'm1': (1000, 'kg'),
   'm2': (1000, 'kg'),
   'r': (2, 'm')},
  1.668575e-05,
  'N'),
 ('ohm', {'V': ('', 'V'), 'I': (2, 'A'), 'R_e': (6, 'Ω')}, 12, 'V'),
 ('electric_power', {'Power': ('', 'W'), 'V': (12, 'V'), 'I': (2, 'A')}, 24, 'W'),
 ('electric_energy', {'E': ('', 'kWh'), 'Power': (2, 'kW'), 't': (3, 'h')}, 6, 'kWh'),
 ('resistors_series', {'Req': ('', 'Ω'), 'R1': (2, 'Ω'), 'R2': (3, 'Ω'), 'R3': (5, 'Ω')}, 10, 'Ω'),
 ('resistors_parallel', {'Req': ('', 'Ω'), 'R1': (6, 'Ω'), 'R2': (3, 'Ω')}, 2, 'Ω'),
 ('current_charge', {'q': ('', 'C'), 'I': (0.5, 'A'), 't': (4, 's')}, 2, 'C'),
 ('coulomb_force',
  {'F': ('', 'N'), 'k_e': (8987551792.3, 'N·m²/C²'), 'q1': (2, 'µC'), 'q2': (3, 'µC'), 'r': (0.1, 'm')},
  5.39253107538,
  'N'),
 ('electric_field',
  {'Efield': ('', 'N/C'), 'k_e': (8987551792.3, 'N·m²/C²'), 'q': (-2, 'µC'), 'r': (0.2, 'm')},
  -449377.58961499995,
  'N/C'),
 ('electric_potential',
  {'V': ('', 'V'), 'k_e': (8987551792.3, 'N·m²/C²'), 'q': (2, 'µC'), 'r': (0.1, 'm')},
  179751.035846,
  'V'),
 ('capacitance', {'q': ('', 'µC'), 'Ccap': (10, 'µF'), 'V': (12, 'V')}, 120, 'µC'),
 ('capacitor_energy', {'E': ('', 'J'), 'Ccap': (100, 'µF'), 'V': (20, 'V')}, 0.02, 'J'),
 ('wire_resistance',
  {'R_e': ('', 'Ω'), 'rho_e': (1.68e-08, 'Ω·m'), 'L': (2, 'm'), 'A': (1, 'mm²')},
  0.0336,
  'Ω'),
 ('magnetic_force', {'F': ('', 'N'), 'q': (2, 'µC'), 'vel': (1000, 'm/s'), 'B': (0.5, 'T')}, 0.001, 'N'),
 ('magnetic_flux',
  {'Phi': ('', 'Wb'), 'B': (0.5, 'T'), 'A': (0.2, 'm²'), 'theta': (60, '°')},
  0.05,
  'Wb'),
 ('faraday', {'emf': ('', 'V'), 'Nturn': (100, '—'), 'dPhi': (0.02, 'Wb'), 't': (0.5, 's')}, -4, 'V'),
 ('wave_speed', {'vel': ('', 'm/s'), 'f': (50, 'Hz'), 'lambda_w': (2, 'm')}, 100, 'm/s'),
 ('period_frequency', {'period': ('', 's'), 'f': (5, 'Hz')}, 0.2, 's'),
 ('angular_frequency', {'omega': ('', 'rad/s'), 'f': (2, 'Hz')}, 12.566370614359172, 'rad/s'),
 ('wave_number', {'kw': ('', 'rad/m'), 'lambda_w': (0.5, 'm')}, 12.566370614359172, 'rad/m'),
 ('phase_velocity', {'vel': ('', 'm/s'), 'omega': (20, 'rad/s'), 'kw': (4, 'rad/m')}, 5, 'm/s'),
 ('spring_period', {'period': ('', 's'), 'm': (1, 'kg'), 'ks': (100, 'N/m')}, 0.6283185307179586, 's'),
 ('pendulum_period',
  {'period': ('', 's'), 'L': (1, 'm'), 'g0': (9.80665, 'm/s²')},
  2.0064092925890407,
  's'),
 ('string_fundamental',
  {'f': ('', 'Hz'), 'F': (100, 'N'), 'mu_l': (0.01, 'kg/m'), 'L': (1, 'm')},
  50,
  'Hz'),
 ('string_harmonic',
  {'f': ('', 'Hz'), 'nmode': (3, '—'), 'vel': (100, 'm/s'), 'L': (1, 'm')},
  150,
  'Hz'),
 ('sound_intensity', {'Intensity': ('', 'W/m²'), 'Power': (2, 'W'), 'A': (4, 'm²')}, 0.5, 'W/m²'),
 ('sound_level',
  {'level': ('', 'dB'), 'Intensity': (1e-06, 'W/m²'), 'I_ref': (1e-12, 'W/m²')},
  60,
  'dB'),
 ('closed_pipe', {'f': ('', 'Hz'), 'vel': (340, 'm/s'), 'L': (0.5, 'm')}, 170, 'Hz'),
 ('refractive_index',
  {'nindex': ('', '—'), 'c_light': (299792458.0, 'm/s'), 'vel': (200000000.0, 'm/s')},
  1.49896229,
  '—'),
 ('snell',
  {'theta2': ('', '°'), 'n1': (1, '—'), 'theta1': (30, '°'), 'n2': (1.5, '—')},
  19.47122063449069,
  '°'),
 ('critical_angle', {'theta_c': ('', '°'), 'n1': (1.5, '—'), 'n2': (1, '—')}, 41.810314895778596, '°'),
 ('thin_lens',
  {'di': ('', 'm (signed)'), 'focal': (0.1, 'm (signed)'), 'do': (0.3, 'm (signed)')},
  0.15,
  'm (signed)'),
 ('magnification', {'mag': ('', '—'), 'di': (0.15, 'm (signed)'), 'do': (0.3, 'm (signed)')}, -0.5, '—'),
 ('lens_power', {'Dopt': ('', 'D'), 'focal': (-0.25, 'm (signed)')}, -4, 'D'),
 ('mirror_focal', {'focal': ('', 'm (signed)'), 'Rcurv': (0.4, 'm (signed)')}, 0.2, 'm (signed)'),
 ('double_slit',
  {'dy': ('', 'mm'), 'lambda_w': (600, 'nm'), 'L': (2, 'm'), 'd': (0.5, 'mm')},
  2.4,
  'mm'),
 ('diffraction_grating',
  {'theta': ('', '°'), 'order': (1, '—'), 'lambda_w': (500, 'nm'), 'd': (2, 'µm')},
  14.477512185929925,
  '°'),
 ('single_slit', {'theta': ('', '°'), 'lambda_w': (600, 'nm'), 'a': (20, 'µm')}, 1.719131320877811, '°'),
 ('photon_frequency',
  {'E': ('', 'eV'), 'h_P': (6.62607015e-34, 'J·s'), 'f': (500000000000000.0, 'Hz')},
  2.0678338484619294,
  'eV'),
 ('photon_wavelength',
  {'E': ('', 'eV'),
   'h_P': (6.62607015e-34, 'J·s'),
   'c_light': (299792458.0, 'm/s'),
   'lambda_w': (500, 'nm')},
  2.479683968664005,
  'eV'),
 ('photon_momentum',
  {'p': ('', 'kg·m/s'), 'h_P': (6.62607015e-34, 'J·s'), 'lambda_w': (500, 'nm')},
  1.32521403e-27,
  'kg·m/s'),
 ('photoelectric',
  {'KE': ('', 'eV'),
   'h_P': (6.62607015e-34, 'J·s'),
   'f': (1000000000000000.0, 'Hz'),
   'phi_work': (2, 'eV')},
  2.135667696923859,
  'eV'),
 ('stopping_potential',
  {'Vstop': ('', 'V'), 'KE': (3, 'eV'), 'e_charge': (1.602176634e-19, 'C')},
  3,
  'V'),
 ('de_broglie',
  {'lambda_w': ('', 'nm'), 'h_P': (6.62607015e-34, 'J·s'), 'p': (6.62607015e-25, 'kg·m/s')},
  1,
  'nm'),
 ('mass_energy',
  {'E': ('', 'MJ'), 'm': (0.001, 'kg'), 'c_light': (299792458.0, 'm/s')},
  89875517.87368177,
  'MJ'),
 ('radioactive_decay',
  {'Nleft': ('', '—'), 'N0': (800, '—'), 'decay': (0.06931471805599453, '1/s'), 't': (20, 's')},
  200,
  '—'),
 ('half_life', {'half': ('', 's'), 'decay': (0.023104906018664842, '1/s')}, 30, 's'),
 ('bohr_energy', {'E': ('', 'eV'), 'E_Ry': (13.6, 'eV'), 'nlevel': (2, '—')}, -3.4, 'eV')]

@pytest.mark.parametrize('fid,values,expected,unit', CASES, ids=[x[0] for x in CASES])
def test_physics_benchmark(fid, values, expected, unit):
    f = FORMULAS_BY_ID[fid]
    assert set(parse(f['equation'])['names']) == set(f['variables']) == set(values)
    r = handle({'action':'solve','equation':f['equation'], 'values':{n:{'value':v,'unit':u} for n,(v,u) in values.items()}})
    assert r['ok'], r
    assert r['unit'] == unit
    assert r['value'] == pytest.approx(expected, rel=1e-7, abs=0)

@pytest.mark.parametrize('value,src,dst,expected', [
    (180,'°','rad',math.pi), (60,'rpm','rad/s',2*math.pi), (1,'µC','C',1e-6),
    (2,'kΩ','Ω',2000), (3,'µF','F',3e-6), (1,'THz','Hz',1e12),
    (-36,'km/h (signed)','m/s (signed)',-10), (-2,'cm (signed)','m (signed)',-.02),
    (1,'N·s','kg·m/s',1), (1,'mT','T',.001), (1,'eV·s','J·s',1.602176634e-19),
    (60,'1/min','1/s',1), (1,'g·cm²','kg·m²',1e-7), (1,'Ω·cm','Ω·m',.01),
])
def test_physics_units(value,src,dst,expected):
    assert convert(value,src,dst) == pytest.approx(expected,rel=1e-10,abs=0)

def test_full_catalog():
    cat=handle({'action':'catalog'})
    assert cat['ok']
    assert len(FORMULAS)==len({f['id'] for f in FORMULAS})==115
    assert len(cat['categories'])==10 and len(cat['constants'])==36
    assert Counter(f['category'] for f in FORMULAS[48:]) == {'Mechanics':20,'Electricity & Magnetism':15,'Waves & Oscillations':12,'Optics':10,'Modern Physics':10}
    assert all(v['unit'] in UNIT_INDEX for f in cat['formulas'] for v in f['variables'])

@pytest.mark.parametrize('fid,unknown', [('newton_second','m'),('ohm','R_e'),('wave_speed','lambda_w'),('thin_lens','focal'),('photon_frequency','f'),('half_life','decay'),('velocity_time','a'),('spring_period','ks'),('capacitor_energy','Ccap'),('double_slit','d')])
def test_inverse_sample(fid,unknown):
    _,values,expected,unit=next(x for x in CASES if x[0]==fid)
    vals={n:{'value':v if v!='' else expected,'unit':u} for n,(v,u) in values.items()}
    want=vals[unknown]['value']; vals[unknown]['value']=''
    r=handle({'action':'solve','equation':FORMULAS_BY_ID[fid]['equation'],'values':vals})
    assert r['ok'],r
    assert any(x==pytest.approx(want,rel=1e-7,abs=0) for x in [r['value'],*r['other_roots']])
