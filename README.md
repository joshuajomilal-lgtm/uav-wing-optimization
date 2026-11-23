# Multi-Fidelity Aerodynamic Design & 3D CFD Validation of a Fixed-Wing UAV

**Author:** Joshua Eldo Jomilal | B.Tech Mechanical Engineering, NIT Calicut  
**Tools:** XFLR5, SolidWorks, ANSYS Fluent, Python (NumPy, SciPy, Matplotlib)

## Project Overview
End-to-end aerodynamic design, planform optimization, and viscous 3D CFD validation of a wing-body configuration for a 2.8 kg surveillance UAV ($V_{\text{cruise}} = 18\text{ m/s}$, $b \le 1.8\text{ m}$, $\text{Re} \approx 2.5 \times 10^5$).

## Repository Structure
- `01_cfd_validation_2d/` — Low-Reynolds-number airfoil validation (XFLR5 & ANSYS Fluent vs. UIUC/NASA wind-tunnel data)
- `02_conceptual_sizing_xflr5/` — 15-iteration airfoil, taper ratio, and geometric washout trade study
- `03_cad_solidworks/` — Fixed fuselage, baseline rectangular wing, and optimized tapered/twisted wing with root fairing
- `04_3d_cfd_fluent/` — Grid-independence study and 3D RANS wing-body simulation summaries
- `05_postprocessing_python/` — Automated validation and polar comparison plotting scripts
