"""Physical constants and common material properties (SI values, CODATA 2018 where exact)."""

# name -> (value, unit, description). A variable with the same name in any formula is pre-filled with it.
CONSTANTS = {
    "R": (8.314462618, "J/(mol·K)", "Universal gas constant"),
    "k_B": (1.380649e-23, "J/K", "Boltzmann constant"),
    "N_A": (6.02214076e23, "—", "Avogadro constant (1/mol)"),
    "sigma": (5.670374419e-8, "W/(m²·K⁴)", "Stefan–Boltzmann constant"),
    "g": (9.80665, "—", "Standard gravity (m/s²)"),
    "P_atm": (101325.0, "Pa", "Standard atmosphere"),
    "T_0": (273.15, "K", "Ice point (0 °C)"),
    "R_air": (287.05, "J/(kg·K)", "Specific gas constant of dry air"),
    "M_air": (0.0289647, "kg/mol", "Molar mass of dry air"),
    "gamma_air": (1.4, "—", "Heat-capacity ratio of air (diatomic)"),
    "gamma_mono": (5 / 3, "—", "Heat-capacity ratio, monatomic ideal gas"),
    "Cv_mono": (1.5 * 8.314462618, "J/(mol·K)", "Molar Cv, monatomic ideal gas (3/2 R)"),
    "Cv_di": (2.5 * 8.314462618, "J/(mol·K)", "Molar Cv, diatomic ideal gas (5/2 R)"),
    "c_water": (4186.0, "J/(kg·K)", "Specific heat of liquid water"),
    "c_ice": (2090.0, "J/(kg·K)", "Specific heat of ice"),
    "c_steam": (2010.0, "J/(kg·K)", "Specific heat of steam"),
    "c_aluminium": (900.0, "J/(kg·K)", "Specific heat of aluminium"),
    "c_copper": (385.0, "J/(kg·K)", "Specific heat of copper"),
    "c_iron": (449.0, "J/(kg·K)", "Specific heat of iron"),
    "L_f_water": (3.34e5, "J/kg", "Latent heat of fusion of water"),
    "L_v_water": (2.256e6, "J/kg", "Latent heat of vaporisation of water"),
    "rho_water": (1000.0, "kg/m³", "Density of water"),
    "k_copper": (401.0, "W/(m·K)", "Thermal conductivity of copper"),
    "k_aluminium": (237.0, "W/(m·K)", "Thermal conductivity of aluminium"),
    "k_glass": (0.8, "W/(m·K)", "Thermal conductivity of window glass"),
    "alpha_steel": (1.2e-5, "1/K", "Linear expansion coefficient of steel"),
    "alpha_aluminium": (2.3e-5, "1/K", "Linear expansion coefficient of aluminium"),
    "b_Wien": (2.897771955e-3, "m·K", "Wien wavelength displacement constant"),
}

# Phase 2: additional constants; original entries preserved.
CONSTANTS.update({'g0': (9.80665, 'm/s²', 'Standard gravitational acceleration'),
 'G_grav': (6.6743e-11, 'N·m²/kg²', 'Newtonian gravitational constant'),
 'k_e': (8987551792.3, 'N·m²/C²', 'Coulomb constant (approximate)'),
 'c_light': (299792458.0, 'm/s', 'Speed of light in vacuum'),
 'h_P': (6.62607015e-34, 'J·s', 'Planck constant'),
 'e_charge': (1.602176634e-19, 'C', 'Elementary charge magnitude'),
 'I_ref': (1e-12, 'W/m²', 'Reference sound intensity'),
 'E_Ry': (13.6, 'eV', 'Approximate hydrogen Bohr energy scale')})
