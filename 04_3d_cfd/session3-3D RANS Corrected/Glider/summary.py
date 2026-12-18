import glob
import os
import numpy as np


def read_polar(filepath):
    alpha, cl, cd, cm = [], [], [], []
    found_table = False

    with open(filepath, "r", errors="ignore") as f:
        for line in f:
            parts = line.replace(",", " ").split()
            lower = [p.lower() for p in parts]

            if "alpha" in lower and "cl" in lower:
                found_table = True
                continue

            if found_table and len(parts) >= 4:
                try:
                    alpha.append(float(parts[0]))
                    cl.append(float(parts[1]))
                    cd.append(float(parts[2]))
                    cm.append(float(parts[4]) if len(parts) > 4 else np.nan)
                except ValueError:
                    continue

    return (
        np.array(alpha),
        np.array(cl),
        np.array(cd),
        np.array(cm),
    )


def at_cl(cl_arr, target_cl, val_arr):
    if len(cl_arr) < 2:
        return float("nan")
    order = np.argsort(cl_arr)
    cl_s = cl_arr[order]
    val_s = val_arr[order]
    if target_cl < cl_s[0] or target_cl > cl_s[-1]:
        return float("nan")
    return float(np.interp(target_cl, cl_s, val_s))


try:
    from sizing import sizing
    res = sizing().compute()
    cl_loiter = res["cl_loiter"]
    cl_cruise = res["cl_cruise"]
    cl_dash = res["cl_dash"]
except ImportError:
    cl_loiter, cl_cruise, cl_dash = 0.76, 0.50, 0.26

glider_dir = "/Users/linsu/Desktop/Projects/Glider"
pattern = os.path.join(glider_dir, "SD7032*_N9.0.txt")
files = sorted(glob.glob(pattern))

if not files:
    print(f"No SD7032 polar files found for pattern: {pattern}")
else:
    for filepath in files:
        alpha, cl, cd, cm = read_polar(filepath)
        if len(cl) == 0 or len(cd) == 0:
            print(f"\n--- {os.path.basename(filepath)} --- (no valid polar rows parsed)")
            continue

        ld = np.where(cd > 0, cl / cd, np.nan)

        print(f"\n--- {os.path.basename(filepath)} ---")
        print(f"Max CL: {np.nanmax(cl):.3f} | Max L/D: {np.nanmax(ld):.1f}")
        print(
            f"Loiter (CL={cl_loiter:.2f}): "
            f"L/D = {at_cl(cl, cl_loiter, ld):.1f}, "
            f"alpha = {at_cl(cl, cl_loiter, alpha):.2f} deg"
        )
        print(
            f"Cruise (CL={cl_cruise:.2f}): "
            f"L/D = {at_cl(cl, cl_cruise, ld):.1f}, "
            f"CD = {at_cl(cl, cl_cruise, cd):.5f}, "
            f"Cm = {at_cl(cl, cl_cruise, cm):.3f}"
        )
        print(
            f"Dash   (CL={cl_dash:.2f}): "
            f"CD = {at_cl(cl, cl_dash, cd):.5f}, "
            f"L/D = {at_cl(cl, cl_dash, ld):.1f}"
        )
