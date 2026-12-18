import numpy as np
import matplotlib.pyplot as plt

target_cl = 0.501  # Lift needed for 2 kg UAV at 16 m/s

# 1. Load XFLR5 exported files (skips text headers automatically)
# Check your file columns: usually col 0 = alpha, col 1 = CL, col 3 = CD, col 5 = Cm
rect = np.loadtxt("caseA_rectangular.txt", skiprows=8)
case_d = np.loadtxt("caseD_highAR_washout.txt", skiprows=8)

# Split columns into simple lists
alpha_A, cl_A, cd_A, cm_A = rect[:, 0], rect[:, 1], rect[:, 3], rect[:, 5]
alpha_D, cl_D, cd_D, cm_D = case_d[:, 0], case_d[:, 1], case_d[:, 3], case_d[:, 5]

# 2. Find alpha where CL hits 0.501, then find CD, L/D, and Cm at that alpha
a_05_A = np.interp(target_cl, cl_A, alpha_A)
cd_05_A = np.interp(a_05_A, alpha_A, cd_A)
cm_05_A = np.interp(a_05_A, alpha_A, cm_A)
ld_05_A = target_cl / cd_05_A
a_05_D = np.interp(target_cl, cl_D, alpha_D)
cd_05_D = np.interp(a_05_D, alpha_D, cd_D)
cm_05_D = np.interp(a_05_D, alpha_D, cm_D)
ld_05_D = target_cl / cd_05_D

# 3. Print the comparison table in the terminal
print("--- Results at CL = 0.501 ---")
print(f"Case A (Rect):   alpha = {a_05_A:.2f} deg | CD = {cd_05_A:.4f} | L/D = {ld_05_A:.1f} | Cm = {cm_05_A:.3f}")
print(f"Case D (Opt):    alpha = {a_05_D:.2f} deg | CD = {cd_05_D:.4f} | L/D = {ld_05_D:.1f} | Cm = {cm_05_D:.3f}")

# 4. (Optional) Add your OpenFOAM t=500 baseline point
foam = np.loadtxt("forceCoeffs.dat", comments="#")
foam_cd = foam[-1, 1]   # Last row, column 1 = Cd
foam_cl = foam[-1, 2]   # Last row, column 2 = Cl
foam_alpha = 4.0        # Angle you ran in OpenFOAM

# 5. Plot CL vs alpha and L/D vs alpha
plt.figure(figsize=(10, 4))

# Left plot: CL vs alpha
plt.subplot(1, 2, 1)
plt.plot(alpha_A, cl_A, label="Case A (XFLR5)")
plt.plot(alpha_D, cl_D, label="Case D (XFLR5)")
plt.scatter([a_05_A, a_05_D], [target_cl, target_cl], color="red", zorder=5, label="CL = 0.501")
plt.scatter([foam_alpha], [foam_cl], marker="D", color="black", label="OpenFOAM (t=500)")
plt.axhline(target_cl, linestyle="--", color="gray")
plt.xlabel("Angle of Attack (deg)")
plt.ylabel("CL")
plt.title("Lift Curve")
plt.legend()
plt.grid(True)

# Right plot: L/D vs alpha
plt.subplot(1, 2, 2)
plt.plot(alpha_A, cl_A / cd_A, label="Case A (XFLR5)")
plt.plot(alpha_D, cl_D / cd_D, label="Case D (XFLR5)")
plt.scatter([a_05_A, a_05_D], [ld_05_A, ld_05_D], color="red", zorder=5, label="At CL = 0.501")
plt.scatter([foam_alpha], [foam_cl / foam_cd], marker="D", color="black", label="OpenFOAM (t=500)")
plt.xlabel("Angle of Attack (deg)")
plt.ylabel("L/D (CL / CD)")
plt.title("Aerodynamic Efficiency")
plt.legend()
plt.grid(True)

plt.tight_layout()
plt.savefig("comparison.png", dpi=200)
plt.show()