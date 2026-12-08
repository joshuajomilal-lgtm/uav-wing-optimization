import math, shutil, subprocess
from pathlib import Path

U = 16.0
angles = [-2, 0, 2, 4, 6, 8]

for a in angles:
    rad = math.radians(a)
    ux, uy = U * math.cos(rad), U * math.sin(rad)
    lx, ly = -math.sin(rad), math.cos(rad)
    dx, dy = math.cos(rad), math.sin(rad)

    case = Path(f"sd7032_aoa_{a}")
    if case.exists():
        shutil.rmtree(case)
    shutil.copytree("sd7032clean", case, ignore=shutil.ignore_patterns("postProcessing", "*.foam", "*.cgns"))

    # 1. Update 0/U
    u_file = case / "0/U"
    u_text = u_file.read_text().replace("(16.000000 0.000000 0)", f"({ux:.6f} {uy:.6f} 0)")
    u_file.write_text(u_text)

    # 2. Update system/controlDict
    cd_file = case / "system/controlDict"
    cd_text = cd_file.read_text()
    cd_text = cd_text.replace("liftDir         (0 1 0);", f"liftDir         ({lx:.6f} {ly:.6f} 0);")
    cd_text = cd_text.replace("dragDir         (1 0 0);", f"dragDir         ({dx:.6f} {dy:.6f} 0);")
    cd_file.write_text(cd_text)

    # 3. Run simpleFoam
    print(f"Running AoA {a} deg...")
    with open(case / "log.simpleFoam", "w") as log:
        subprocess.run(["simpleFoam"], cwd=case, stdout=log, stderr=subprocess.STDOUT, check=True)

    # 4. Print final forceCoeffs line
    dat = next((case / "postProcessing/airfoilForceCoeffs/0").glob("*.dat"))
    last_line = dat.read_text().strip().splitlines()[-1]
    print(f"AoA {a:+d}: {last_line}\n")