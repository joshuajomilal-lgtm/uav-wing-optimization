import glob
import pandas as pd
import matplotlib.pyplot as plt

# 1. Automatically find coefficient_0 (even with hidden .dat extension)
files = glob.glob(r"forceCoeffs1\0\coefficient_0*")
if not files:
    raise FileNotFoundError("Could not find coefficient_0 inside forceCoeffs1\\0")

cols = [
    "Time", "Cd", "Cd(f)", "Cd(r)", "Cl", "Cl(f)", "Cl(r)",
    "CmPitch", "CmRoll", "CmYaw", "Cs", "Cs(f)", "Cs(r)"
]
data = pd.read_csv(files[0], sep=r"\s+", comment="#", names=cols)

# 2. Average the last 100 iterations (Time 400 to 500)
last_100 = data[data["Time"] >= 400]
of_cl = last_100["Cl"].mean()
of_cd = last_100["Cd"].mean()
of_cm = last_100["CmPitch"].mean()
of_ld = of_cl / of_cd

# 3. XFLR5 3D baseline at 4 deg AoA
xf_cl = 0.509
xf_cd = 0.029
xf_cm = -0.089
xf_ld = xf_cl / xf_cd

# 4. Print comparison report
print("--- OPENFOAM VS XFLR5 (4 DEG AOA) ---")
print(f"Cl  -> OpenFOAM: {of_cl:.4f} | XFLR5: {xf_cl:.4f} | Diff: {((of_cl - xf_cl) / abs(xf_cl)) * 100:.1f}%")
print(f"Cd  -> OpenFOAM: {of_cd:.4f} | XFLR5: {xf_cd:.4f} | Diff: {((of_cd - xf_cd) / abs(xf_cd)) * 100:.1f}%")
print(f"L/D -> OpenFOAM: {of_ld:.2f}   | XFLR5: {xf_ld:.2f}   | Diff: {((of_ld - xf_ld) / abs(xf_ld)) * 100:.1f}%")
print(f"Cm  -> OpenFOAM: {of_cm:.4f} | XFLR5: {xf_cm:.4f} | Diff: {((of_cm - xf_cm) / abs(xf_cm)) * 100:.1f}%")

# 5. Save convergence plots
plt.figure(figsize=(8, 4))
plt.plot(data["Time"], data["Cl"], label="OpenFOAM Cl", color="blue")
plt.axhline(xf_cl, label="XFLR5 Cl (0.509)", color="red", linestyle="--")
plt.xlabel("Iteration (Time)")
plt.ylabel("Lift Coefficient (Cl)")
plt.title("Lift Convergence vs XFLR5")
plt.legend()
plt.grid(True)
plt.savefig("cl_plot.png", dpi=300)
plt.close()

plt.figure(figsize=(8, 4))
plt.plot(data["Time"], data["Cd"], label="OpenFOAM Cd", color="green")
plt.axhline(xf_cd, label="XFLR5 Cd (0.029)", color="red", linestyle="--")
plt.xlabel("Iteration (Time)")
plt.ylabel("Drag Coefficient (Cd)")
plt.title("Drag Convergence vs XFLR5")
plt.legend()
plt.grid(True)
plt.savefig("cd_plot.png", dpi=300)
plt.close()

print("\nDone! Saved 'cl_plot.png' and 'cd_plot.png'.")