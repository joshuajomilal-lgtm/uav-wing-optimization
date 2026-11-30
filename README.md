# Aerodynamic Design & Wing Planform Optimization of a 4.0 kg Reconnaissance UAV

## 1. Project Objective & Overview
The primary objective is to design a wing that maximises **endurance during loiter** and **aerodynamic efficiency during cruise** for a small 4kg UAV, while retaining safe stall characteristics and manageable structural loads across the full flight envelope, in effort to ensure comfortable flight. 

This project documents the end-to-end preliminary airfoil analysis and comparison, airfoil selection and tradeoffs, aerodynamic sizing, 3D wing planform optimization, and computational fluid dynamics (CFD) validation of a **4.0 kg fixed-wing reconnaissance UAV** (comprising a 2.0 kg fixed fuselage/payload allowance and 2.0 kg allocated to wing structure, propulsion, and avionics).

(The primary focus has been devoted to wing optimisation as opposed to design of whole UAV, therefore the weight split is purely arbitrary)

---

## 2. Mission Profile & Flight Envelope
To size the wing realistically for low-Reynolds-number reconnaissance operations, three steady flight regimes were established:

| Flight Regime | Airspeed ($V$) | Primary Design Goal |
| :--- | :--- | :--- |
| **Loiter** | **13 m/s** | Maximum endurance ($\max C_L^{3/2}/C_D$) for station-keeping |
| **Cruise** | **16 m/s** | Maximum range / glide efficiency ($\max L/D$) |
| **Dash** | **22 m/s** | Low parasitic drag ($C_{D,0}$) for rapid transit |

---

## 3. Baseline Wing Geometry & Planform Rationale
Using initial constraint and sizing calculations (`05_postprocessing_python/sizing.ipynb`), the baseline wing planform was locked to the following parameters:

* **Total Aircraft Mass ($m$):** 4.0 kg ($W \approx 39.24\text{ N}$)
* **Wingspan ($b$):** 2.00 m
* **Reference Wing Area ($S$):** 0.50 m² (Wing Loading $W/S \approx 78.5\text{ N/m}^2$)
* **Aspect Ratio ($AR$):** 8.0 — balances induced drag reduction ($C_{D,i} \propto 1/AR$) against wing root bending moment and transportability.
* **Taper Ratio ($\lambda = c_{\text{tip}}/c_{\text{root}}$):** 0.5 — shifts lift distribution closer to the ideal elliptical spanwise loading while keeping tip chords large enough to avoid severe low-$Re$ laminar separation.
* **Geometric Twist (Washout):** 1.5° linear washout from root to tip — ensures the inboard wing reaches stall angle before the wingtips, preserving roll control and aileron authority near $C_{L,\max}$.

---

## 4. 2D Airfoil Trade Study & Selection (`SD7032`)
Four candidate low-Reynolds-number airfoils—**SD7032**, **SD7037**, **SD7062**, and **NACA 4412**—were evaluated in XFLR5 using Type 1 batch polars at $N_{\text{crit}} = 9.0$ across the operating Reynolds number range ($Re \approx 1.2 \times 10^5$ to $5.2 \times 10^5$)[span_1](start_span)[span_1](end_span)[span_2](start_span)[span_2](end_span).

### Why `SD7032` Was Selected
1. **Superior Glide & Endurance Peaks:** At $Re = 2.5 \times 10^5$, `SD7032` achieves the highest peak lift-to-drag ratio ($C_l/C_d \approx 85\text{–}86$ around $\alpha \approx 4^\circ\text{–}6^\circ$) and the highest endurance parameter ($\sqrt{C_l^3/C_d^2} \approx 88\text{–}89$), outperforming `SD7037`, `SD7062`, and `NACA 4412`[span_3](start_span)[span_3](end_span)[span_4](start_span)[span_4](end_span).
2. **Benign Stall Progression:** The $C_l\text{–}\alpha$ curve shows a smooth, rounded lift peak near $C_{l,\max} \approx 1.41$ ($\alpha \approx 11^\circ\text{–}12^\circ$) rather than an abrupt leading-edge drop-off[span_5](start_span)[span_5](end_span).
3. **Predictable Pitching Moment:** While `SD7032` exhibits a more negative zero-lift pitching moment ($C_m \approx -0.08$ to $-0.10$) than `NACA 4412` due to its aft camber[span_6](start_span)[span_6](end_span), the behavior remains smooth across the operating angle-of-attack range and is accounted for in horizontal tail sizing and CG placement.

*(Visual comparisons and Reynolds-number sweeps are stored in `02_conceptual_sizing_xflr5/Plots/`[span_7](start_span)[span_7](end_span).)*

---

## 5. Repository Structure
```text
uav-wing-optimization/
├── 01_cfd_validation_2d/
│   └── airfoils/                  # Selig-format .dat coordinates (SD7032, SD7037, SD7062, NACA 4412)
├── 02_conceptual_sizing_xflr5/
│   ├── Plots/                     # Comparative polar, endurance, glide ratio, and pitching moment plots
│   ├── glider airfoil prelim analysis.xfl
│   └── *.txt                      # XFLR5 Type 1 batch polar exports (N_crit = 9.0)
├── 03_cad_solidworks/             # 3D wing and airframe CAD models
├── 04_3d_cfd_fluent/              # 3D CFD case setups, boundary conditions, and results_summary/
├── 05_postprocessing_python/
│   ├── sizing.ipynb               # Initial weight, wing loading, and flight envelope sizing
│   └── summary.py                 # Automated polar parsing and performance comparison script
└── README.md
```[span_8](start_span)[span_8](end_span)

---

## 6. Engineering Workflow & Roadmap
- [x] **Phase 1 — Preliminary airfoil analysis and comparison, Conceptual Sizing:** Compare popular airfoils at expected Re range and NCrit to identify best fit, defined mission speeds (13, 16, 22 m/s), wing area ($0.50\text{ m}^2$), and aspect ratio ($8.0$) in `sizing.ipynb`[span_9](start_span)[span_9](end_span).
- [x] **Phase 2 — 2D Airfoil Selection:** Executed multi-$Re$ XFLR5 polar sweeps, automated data extraction via `summary.py`, and selected `SD7032`[span_10](start_span)[span_10](end_span)[span_11](start_span)[span_11](end_span).
- [x] **Phase 3 — 3D Planform Definition:** Established taper ratio ($\lambda = 0.5$) and $1.5^\circ$ linear washout to balance induced drag and tip-stall margin.
- [ ] **Phase 4 — 3D CFD Validation (OpenFOAM):** Run steady-state RANS ($k\text{-}\omega\text{ SST}$) simulations at 13, 16, and 22 m/s with verified boundary-layer resolution ($y^+$ checks) to capture 3D tip-vortex and washout effects.
- [ ] **Phase 5 — Stability & Structural Verification:** Evaluate static margin sensitivity across CG shifts and compute wing root bending moment (RBM) under critical load cases (Target completion: **December 14, 2026**).
