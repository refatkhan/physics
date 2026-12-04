/* Curated introductory physics study material. */
(function(root){const data = {
  "lessons": {
    "ideal_gas": {
      "theory": "Pressure, volume and absolute temperature describe an equilibrium ideal gas. At fixed amount and temperature, pressure is inversely proportional to volume.",
      "steps": [
        "The empirical gas laws give P ∝ T/V for fixed n.",
        "Avogadro’s law gives V ∝ n at fixed P and T.",
        "Combining yields PV ∝ nT. Define the molar constant R, giving PV = nRT."
      ]
    },
    "first_law": {
      "theory": "Energy is conserved. Heat entering the system increases internal energy; work done by the system decreases it.",
      "steps": [
        "Choose the convention Q positive into the system and W positive out as work.",
        "Energy stored = energy entering − energy leaving.",
        "For a closed system with negligible macroscopic kinetic and potential energy changes, ΔU = Q − W."
      ]
    },
    "sensible_heat": {
      "theory": "Sensible heat changes temperature without changing phase. The constant-specific-heat approximation is used.",
      "steps": [
        "Specific heat is defined by c = (1/m) dQ/dT along the specified process.",
        "For constant c, dQ = mc dT.",
        "Integrating between T₁ and T₂ gives Q = mc(T₂ − T₁)."
      ]
    },
    "newton_second": {
      "theory": "Net force equals the rate of change of momentum in an inertial frame. The catalogue equation uses constant mass and one signed axis.",
      "steps": [
        "Start from Newton’s second law, F = dp/dt.",
        "For constant mass, p = mv and dp/dt = m dv/dt.",
        "Using a = dv/dt gives F = ma."
      ]
    },
    "displacement_time": {
      "theory": "Constant acceleration makes velocity linear in time and position quadratic in time. Use a signed coordinate axis.",
      "steps": [
        "Start with v(t) = vᵢ + at.",
        "Displacement is the integral of velocity from 0 to t.",
        "Integrate the constant and linear terms: Δx = vᵢt + at²/2."
      ]
    },
    "kinetic_energy": {
      "theory": "Translational kinetic energy describes energy of motion for a nonrelativistic point mass.",
      "steps": [
        "Use the work–energy theorem and F = ma.",
        "For constant mass in one dimension, dW = m(dv/dt)dx = mv dv.",
        "Integrate from rest to speed v: K = mv²/2."
      ]
    },
    "ohm": {
      "theory": "An ohmic conductor has a linear voltage–current relation when its physical conditions remain fixed.",
      "steps": [
        "Ohm’s law is empirical, not a universal identity for all materials.",
        "For an ohmic element, V/I is constant and is defined as resistance R.",
        "Rearranging the definition gives V = IR."
      ]
    },
    "resistors_parallel": {
      "theory": "Parallel branches share the same voltage and their currents add.",
      "steps": [
        "For two ohmic branches, I₁ = V/R₁ and I₂ = V/R₂.",
        "Kirchhoff’s junction rule gives I = V(1/R₁ + 1/R₂).",
        "Set I = V/R_eq and invert: R_eq = R₁R₂/(R₁+R₂)."
      ]
    },
    "capacitor_energy": {
      "theory": "Charging an ideal linear capacitor stores electric field energy.",
      "steps": [
        "At intermediate charge q, V = q/C.",
        "The incremental work is dW = V dq = (q/C)dq.",
        "Integrate from 0 to Q: E = Q²/(2C) = CV²/2."
      ]
    },
    "wave_speed": {
      "theory": "A traveling periodic wave moves one wavelength in one period. This is the phase speed.",
      "steps": [
        "A crest travels λ in time T.",
        "Phase speed v = λ/T.",
        "Since f = 1/T, v = fλ."
      ]
    },
    "spring_period": {
      "theory": "An ideal mass–spring oscillator obeys simple harmonic motion when friction is negligible.",
      "steps": [
        "Hooke’s law and Newton’s law give m x″ = −kx.",
        "Compare x″ + (k/m)x = 0 with x″ + ω²x = 0.",
        "Thus ω = √(k/m), and T = 2π/ω = 2π√(m/k)."
      ]
    },
    "pendulum_period": {
      "theory": "A simple pendulum at small angular amplitude approximates harmonic motion.",
      "steps": [
        "Tangential restoring acceleration is −g sin θ.",
        "For small θ in radians, sin θ ≈ θ; with arc displacement x = Lθ, x″ = −(g/L)x.",
        "Therefore ω = √(g/L), and T = 2π√(L/g)."
      ]
    },
    "thin_lens": {
      "theory": "The paraxial thin-lens equation relates object and image distance to focal length, with signed distances.",
      "steps": [
        "Use a thin converging lens, real object and real image for this geometric construction.",
        "Similar triangles from the central ray give |hᵢ|/hₒ = dᵢ/dₒ; the ray parallel to the axis gives |hᵢ|/hₒ = (dᵢ−f)/f.",
        "Equating and rearranging gives 1/f = 1/dₒ + 1/dᵢ. The signed convention extends the equation to virtual images."
      ]
    },
    "snell": {
      "theory": "Refraction changes the propagation direction at a stationary interface. Angles are measured from the normal.",
      "steps": [
        "The frequency is unchanged at the boundary.",
        "Continuity of phase along the interface gives sin θ₁/v₁ = sin θ₂/v₂.",
        "With n = c/v, n₁ sin θ₁ = n₂ sin θ₂. Take the principal arcsine for the transmitted angle when a propagating solution exists."
      ]
    },
    "double_slit": {
      "theory": "Coherent light creates alternating bright and dark fringes. The formula is a small-angle approximation.",
      "steps": [
        "For adjacent bright fringes, the path difference changes by λ: d sin θ = mλ.",
        "At small θ, sin θ ≈ tan θ ≈ y/L.",
        "Hence yₘ ≈ mλL/d and adjacent spacing Δy ≈ λL/d."
      ]
    },
    "photon_wavelength": {
      "theory": "A vacuum photon carries energy proportional to frequency and inversely proportional to wavelength.",
      "steps": [
        "The Planck–Einstein relation is E = hf.",
        "In vacuum c = fλ, so f = c/λ.",
        "Substitute to obtain E = hc/λ."
      ]
    },
    "radioactive_decay": {
      "theory": "A population with a constant decay probability per unit time follows an exponential expected-value model.",
      "steps": [
        "Assume independent decays with constant rate λ: dN/dt = −λN.",
        "Separate variables and integrate: ln(N/N₀) = −λt.",
        "Exponentiate to obtain N = N₀e^(−λt)."
      ]
    },
    "half_life": {
      "theory": "Half-life is the time for the expected undecayed population to fall to one half.",
      "steps": [
        "Start from N/N₀ = exp(−λt).",
        "At half-life, set N/N₀ = 1/2 and take natural logs.",
        "Solve −ln 2 = −λt₁/₂, giving t₁/₂ = ln 2/λ."
      ]
    }
  },
  "practice": [
    {
      "id": "ideal_gas",
      "prompt": "A 2 mol ideal gas occupies 20 L at 300 K. Find pressure in kPa.",
      "target": "P",
      "unit": "kPa",
      "values": {
        "V": {
          "value": 20,
          "unit": "L"
        },
        "n": {
          "value": 2,
          "unit": "mol"
        },
        "R": {
          "value": 8.314462618,
          "unit": "J/(mol·K)"
        },
        "T": {
          "value": 300,
          "unit": "K"
        },
        "P": {
          "value": "",
          "unit": "kPa"
        }
      },
      "expected": 249.43387854
    },
    {
      "id": "first_law",
      "prompt": "A system absorbs 800 J of heat and does 250 J of work. Find ΔU in J.",
      "target": "dU",
      "unit": "J",
      "values": {
        "Q": {
          "value": 800,
          "unit": "J"
        },
        "W": {
          "value": 250,
          "unit": "J"
        },
        "dU": {
          "value": "",
          "unit": "J"
        }
      },
      "expected": 550
    },
    {
      "id": "sensible_heat",
      "prompt": "Heat 0.5 kg water from 20 °C to 40 °C, c = 4186 J/(kg·K). Find Q in J.",
      "target": "Q",
      "unit": "J",
      "values": {
        "m": {
          "value": 0.5,
          "unit": "kg"
        },
        "c": {
          "value": 4186,
          "unit": "J/(kg·K)"
        },
        "T1": {
          "value": 20,
          "unit": "°C"
        },
        "T2": {
          "value": 40,
          "unit": "°C"
        },
        "Q": {
          "value": "",
          "unit": "J"
        }
      },
      "expected": 41860
    },
    {
      "id": "newton_second",
      "prompt": "A 4 kg object accelerates at −3 m/s². Find the signed net force in N.",
      "target": "F",
      "unit": "N",
      "values": {
        "m": {
          "value": 4,
          "unit": "kg"
        },
        "a": {
          "value": -3,
          "unit": "m/s²"
        },
        "F": {
          "value": "",
          "unit": "N"
        }
      },
      "expected": -12
    },
    {
      "id": "displacement_time",
      "prompt": "Initial velocity is 3 m/s, acceleration 2 m/s² and time 4 s. Find displacement in Δm.",
      "target": "dx",
      "unit": "Δm",
      "values": {
        "vi": {
          "value": 3,
          "unit": "m/s (signed)"
        },
        "a": {
          "value": 2,
          "unit": "m/s²"
        },
        "t": {
          "value": 4,
          "unit": "s"
        },
        "dx": {
          "value": "",
          "unit": "Δm"
        }
      },
      "expected": 28
    },
    {
      "id": "kinetic_energy",
      "prompt": "A 3 kg object moves at 4 m/s. Find kinetic energy in J.",
      "target": "KE",
      "unit": "J",
      "values": {
        "m": {
          "value": 3,
          "unit": "kg"
        },
        "vel": {
          "value": 4,
          "unit": "m/s"
        },
        "KE": {
          "value": "",
          "unit": "J"
        }
      },
      "expected": 24
    },
    {
      "id": "ohm",
      "prompt": "Find voltage in V for 0.5 A through an 18 Ω resistor.",
      "target": "V",
      "unit": "V",
      "values": {
        "I": {
          "value": 0.5,
          "unit": "A"
        },
        "R_e": {
          "value": 18,
          "unit": "Ω"
        },
        "V": {
          "value": "",
          "unit": "V"
        }
      },
      "expected": 9
    },
    {
      "id": "resistors_parallel",
      "prompt": "Find the equivalent resistance in Ω of 6 Ω and 3 Ω in parallel.",
      "target": "Req",
      "unit": "Ω",
      "values": {
        "R1": {
          "value": 6,
          "unit": "Ω"
        },
        "R2": {
          "value": 3,
          "unit": "Ω"
        },
        "Req": {
          "value": "",
          "unit": "Ω"
        }
      },
      "expected": 2
    },
    {
      "id": "capacitor_energy",
      "prompt": "A 10 µF capacitor is charged to 20 V. Find stored energy in J.",
      "target": "E",
      "unit": "J",
      "values": {
        "Ccap": {
          "value": 10,
          "unit": "µF"
        },
        "V": {
          "value": 20,
          "unit": "V"
        },
        "E": {
          "value": "",
          "unit": "J"
        }
      },
      "expected": 0.002
    },
    {
      "id": "wave_speed",
      "prompt": "A wave of frequency 25 Hz has wavelength 3 m. Find speed in m/s.",
      "target": "vel",
      "unit": "m/s",
      "values": {
        "f": {
          "value": 25,
          "unit": "Hz"
        },
        "lambda_w": {
          "value": 3,
          "unit": "m"
        },
        "vel": {
          "value": "",
          "unit": "m/s"
        }
      },
      "expected": 75
    },
    {
      "id": "spring_period",
      "prompt": "A 1 kg mass oscillates on a 100 N/m spring. Find period in s.",
      "target": "period",
      "unit": "s",
      "values": {
        "m": {
          "value": 1,
          "unit": "kg"
        },
        "ks": {
          "value": 100,
          "unit": "N/m"
        },
        "period": {
          "value": "",
          "unit": "s"
        }
      },
      "expected": 0.6283185307179586
    },
    {
      "id": "pendulum_period",
      "prompt": "A 1 m small-angle pendulum has g = 9.80665 m/s². Find period in s.",
      "target": "period",
      "unit": "s",
      "values": {
        "L": {
          "value": 1,
          "unit": "m"
        },
        "g0": {
          "value": 9.80665,
          "unit": "m/s²"
        },
        "period": {
          "value": "",
          "unit": "s"
        }
      },
      "expected": 2.0064092925890407
    },
    {
      "id": "thin_lens",
      "prompt": "A converging lens has f=0.2 m and a real object 0.6 m away. Find image distance in m.",
      "target": "di",
      "unit": "m (signed)",
      "values": {
        "focal": {
          "value": 0.2,
          "unit": "m (signed)"
        },
        "do": {
          "value": 0.6,
          "unit": "m (signed)"
        },
        "di": {
          "value": "",
          "unit": "m (signed)"
        }
      },
      "expected": 0.3
    },
    {
      "id": "snell",
      "prompt": "Light travels from n=1 into n=1.5 at 30°. Find refraction angle in degrees.",
      "target": "theta2",
      "unit": "°",
      "values": {
        "n1": {
          "value": 1,
          "unit": "—"
        },
        "theta1": {
          "value": 30,
          "unit": "°"
        },
        "n2": {
          "value": 1.5,
          "unit": "—"
        },
        "theta2": {
          "value": "",
          "unit": "°"
        }
      },
      "expected": 19.47122063449069
    },
    {
      "id": "double_slit",
      "prompt": "Light of 600 nm passes through slits separated by 0.5 mm onto a screen 2 m away. Find fringe spacing in mm.",
      "target": "dy",
      "unit": "mm",
      "values": {
        "lambda_w": {
          "value": 600,
          "unit": "nm"
        },
        "L": {
          "value": 2,
          "unit": "m"
        },
        "d": {
          "value": 0.5,
          "unit": "mm"
        },
        "dy": {
          "value": "",
          "unit": "mm"
        }
      },
      "expected": 2.4
    },
    {
      "id": "photon_wavelength",
      "prompt": "Find the energy of a 620 nm photon in eV. Use h=6.62607015×10⁻³⁴ J·s and c=299792458 m/s.",
      "target": "E",
      "unit": "eV",
      "values": {
        "h_P": {
          "value": 6.62607015e-34,
          "unit": "J·s"
        },
        "c_light": {
          "value": 299792458,
          "unit": "m/s"
        },
        "lambda_w": {
          "value": 620,
          "unit": "nm"
        },
        "E": {
          "value": "",
          "unit": "eV"
        }
      },
      "expected": 1.999745136019358
    },
    {
      "id": "radioactive_decay",
      "prompt": "An initial population of 1000 nuclei decays with λ=0.01 s⁻¹ for 100 s. Find expected remaining nuclei.",
      "target": "Nleft",
      "unit": "—",
      "values": {
        "N0": {
          "value": 1000,
          "unit": "—"
        },
        "decay": {
          "value": 0.01,
          "unit": "1/s"
        },
        "t": {
          "value": 100,
          "unit": "s"
        },
        "Nleft": {
          "value": "",
          "unit": "—"
        }
      },
      "expected": 367.8794411714423
    },
    {
      "id": "half_life",
      "prompt": "A decay constant is 0.002 s⁻¹. Find the half-life in s.",
      "target": "half",
      "unit": "s",
      "values": {
        "decay": {
          "value": 0.002,
          "unit": "1/s"
        },
        "half": {
          "value": "",
          "unit": "s"
        }
      },
      "expected": 346.5735902799726
    }
  ],
  "comparisons": [
    [
      "ideal_gas",
      "boyle",
      "Boyle’s law is the fixed-temperature, fixed-amount special case of the ideal gas equation."
    ],
    [
      "sensible_heat",
      "latent_heat",
      "Sensible heating changes temperature; latent heat changes phase at the transition temperature under the stated conditions."
    ],
    [
      "velocity_time",
      "displacement_time",
      "Both assume constant acceleration; one predicts velocity and the other displacement."
    ],
    [
      "kinetic_energy",
      "momentum",
      "Momentum depends linearly on signed velocity; kinetic energy depends on speed squared."
    ],
    [
      "resistors_series",
      "resistors_parallel",
      "Series branches carry the same current; parallel branches have the same voltage. The catalogue models three series and two parallel resistors."
    ],
    [
      "spring_period",
      "pendulum_period",
      "Both are harmonic-oscillator periods; the spring depends on mass and stiffness, the small-angle pendulum on length and gravity."
    ],
    [
      "snell",
      "critical_angle",
      "Snell’s law gives a transmitted angle; the critical angle marks the onset of total internal reflection for n₁ > n₂."
    ],
    [
      "photon_frequency",
      "photon_wavelength",
      "Equivalent for vacuum light using c=fλ."
    ],
    [
      "radioactive_decay",
      "half_life",
      "The decay law gives the remaining expected population; half-life is derived by setting N/N₀=1/2."
    ]
  ],
  "dictionary": [
    [
      "Absolute temperature",
      "Temperature measured from absolute zero, usually in kelvin."
    ],
    [
      "Adiabatic process",
      "A process with no heat transfer across the system boundary."
    ],
    [
      "Entropy",
      "A thermodynamic state function; for reversible heat transfer dS = δQ_rev/T."
    ],
    [
      "Enthalpy",
      "H = U + PV, useful for constant-pressure processes."
    ],
    [
      "Heat capacity",
      "Heat required per unit temperature increase under specified conditions."
    ],
    [
      "Specific heat",
      "Heat capacity per unit mass."
    ],
    [
      "Latent heat",
      "Energy per mass associated with a phase transition."
    ],
    [
      "Thermal conductivity",
      "Material coefficient relating heat flux to temperature gradient."
    ],
    [
      "Isothermal",
      "At constant temperature."
    ],
    [
      "Isochoric",
      "At constant volume."
    ],
    [
      "Isobaric",
      "At constant pressure."
    ],
    [
      "Acceleration",
      "Rate of change of velocity."
    ],
    [
      "Displacement",
      "Signed change in position along a chosen axis."
    ],
    [
      "Momentum",
      "Mass times velocity in nonrelativistic mechanics."
    ],
    [
      "Impulse",
      "Time integral of force; equals change in momentum."
    ],
    [
      "Torque",
      "Moment of a force about a chosen point or axis."
    ],
    [
      "Inertial frame",
      "A frame in which a force-free body has constant velocity."
    ],
    [
      "Electric current",
      "Rate of charge flow."
    ],
    [
      "Resistance",
      "Voltage-to-current ratio; constant for an ideal ohmic element."
    ],
    [
      "Capacitance",
      "Charge stored per potential difference for a linear capacitor."
    ],
    [
      "Magnetic flux",
      "Surface integral of magnetic field through an oriented surface."
    ],
    [
      "Electromotive force",
      "Energy transferred per unit charge by a source or induced field."
    ],
    [
      "Wavelength",
      "Spatial separation of equal-phase points in adjacent cycles."
    ],
    [
      "Frequency",
      "Number of oscillation cycles per unit time."
    ],
    [
      "Phase velocity",
      "Speed of a constant-phase point of a wave."
    ],
    [
      "Simple harmonic motion",
      "Oscillation with acceleration proportional and opposite to displacement."
    ],
    [
      "Refractive index",
      "Vacuum light speed divided by phase speed in a medium."
    ],
    [
      "Refraction",
      "Change of propagation direction at an interface."
    ],
    [
      "Focal length",
      "Distance from the optical center or principal plane to a focal point, with a sign convention."
    ],
    [
      "Diffraction",
      "Wave spreading and interference due to finite apertures or obstacles."
    ],
    [
      "Photon",
      "Quantum of electromagnetic radiation."
    ],
    [
      "Work function",
      "Minimum energy required to remove an electron from a material surface."
    ],
    [
      "Half-life",
      "Time for the expected undecayed population to halve."
    ],
    [
      "de Broglie wavelength",
      "Matter-wave wavelength h/p."
    ],
    [
      "SI units",
      "International System of Units; consistent units used for internal calculations."
    ],
    [
      "Dimensional analysis",
      "Checking consistency of physical dimensions in equations."
    ]
  ]
}; if(typeof module!=="undefined" && module.exports)module.exports=data; else root.PhysicsLearning=data;})(globalThis);
